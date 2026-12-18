"""Build a component snapshot from Figma readback and sourced notes, without network access."""
import argparse
import datetime
import itertools
import json
import math
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def size(pair, *, line=False):
    require(isinstance(pair, list) and len(pair) == 2 and all(
        type(n) in (int, float) and math.isfinite(n) and n >= 0 for n in pair), 'invalid size')
    rounded = [round(n, 4) for n in pair]
    require(rounded.count(0) == int(line), 'invalid size')
    return rounded


def references(raw, batches, ids):
    keys = {v['key']: v['id'] for v in raw['variants'] if v.get('key')}
    if any('key' in v for v in raw['variants']):
        require(len(keys) == len(ids), 'duplicate or missing variant key')
    refs = {}
    for batch in batches:
        require(batch['fileKey'] == raw['fileKey'] and batch['setId'] == raw['id']
                and batch['page'], 'wrong reference batch')
        for root in batch['refs']:
            require(root.get('unresolved') == [] and type(root.get('scanned')) is int
                    and root['scanned'] >= len(root['matches'])
                    and all(m.get('setId') for m in root['matches']), 'incomplete batch')
    for root in itertools.chain(raw['refs'], *(b['refs'] for b in batches)):
        rid, matches = root['id'], root['matches']
        require(rid and rid not in refs and not root.get('unresolved'),
                'duplicate or unresolved root: ' + rid)
        require(len({m['id'] for m in matches}) == len(matches), 'duplicate instance')
        refs[rid] = []
        for m in matches:
            path = [a[0] for a in m['chain']]
            require(path and path[0] == m['id'] and m['chain'][0][2] == 'INSTANCE'
                    and rid in path and len(set(path)) == len(path), 'invalid instance chain')
            if 'hidden' in m:
                require(isinstance(m['hidden'], list) and all(i in path for i in m['hidden']),
                        'invalid hidden nodes')
            # Legacy sources may include unrelated matches. Check their main IDs
            # only when selected. New readbacks always include the set identity.
            require('local_variant' not in m, 'unverified mapping')
            if 'setId' in m:
                require(raw.get('key') and m['setKey'] == raw['key']
                        and m['mainKey'] in keys, 'unverified component key')
                local = keys[m['mainKey']]
                if m['setId'] == raw['id']:
                    require(m['remote'] is False and local == m['main'], 'local ID mismatch')
                else:
                    require(m['remote'] is True and m['main'] and m['main'] not in ids,
                            'ambiguous remote reference')
                    m = dict(m, local_variant=local)
            refs[rid].append(m)
    return refs


def compare(before, after):
    """Compare generated files by component and variant ID, ignoring the read date."""
    require(before['schema_version'] == after['schema_version'] == 1, 'version mismatch')
    for field in ('file_key', 'component_set'):
        require(before['source'][field] == after['source'][field], 'different component')
    def index(snapshot):
        dims = {v['id']: v for v in snapshot['dimensions']}
        require(len(dims) == len(snapshot['dimensions']), 'duplicate variant ID')
        src = {k: v for k, v in snapshot['source'].items() if k != 'read_date'}
        return dict(snapshot, dimensions=dims, source=src)

    changes = []
    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                child = path + [key]
                if key not in a or key not in b:
                    changes.append(dict(field='/'.join(child), kind='added' if key in b else 'removed',
                                        before=a.get(key), after=b.get(key)))
                else:
                    walk(a[key], b[key], child)
        elif a != b or type(a) != type(b):
            changes.append(dict(field='/'.join(path), kind='changed', before=a, after=b))
    walk(index(before), index(after), [])
    return changes


def rule(item):
    """Check a single rule without treating a source as approval."""
    status = item.get('status', 'pending')
    require(status in ('pending', 'observed', 'confirmed', 'conflict'), 'invalid rule status')
    require(item['text'].strip(), 'empty rule')
    if status == 'confirmed':
        proof = item.get('confirmation')
        require(isinstance(proof, dict) and all(isinstance(proof.get(k), str) and proof[k].strip()
                for k in ('actor', 'date', 'scope', 'locator')), 'missing confirmation details')
        datetime.date.fromisoformat(proof['date'])
    else:
        require('confirmation' not in item, 'unexpected confirmation')
    return dict(item, status=status)


def build(raw, notes, batches=()):
    require(raw['id'] == notes['component_set'] and raw['fileKey'] == notes['file_key'],
            'source mismatch')
    datetime.date.fromisoformat(notes['read_date'])
    props = raw['def']
    axes, targets = {}, {}
    for name, p in props.items():
        if p['type'] == 'SLOT':
            choices = p.get('preferredValues', [])
            require(isinstance(choices, list) and all(isinstance(x, dict) and x.get('key')
                    and x.get('type') in ('COMPONENT', 'COMPONENT_SET') for x in choices), name)
            continue
        default = p['defaultValue']
        if p['type'] == 'VARIANT':
            values = p['variantOptions']
            require(default in values and len(set(values)) == len(values), name)
            axes[name] = values
        elif p['type'] == 'INSTANCE_SWAP':
            target = raw.get('targets', {}).get(name)
            require(isinstance(target, dict) and isinstance(default, str) and default
                    and target.get('id') == default and target.get('type') == 'COMPONENT'
                    and target.get('name') and target.get('key')
                    and type(target.get('remote')) is bool, 'unresolved swap: ' + name)
            targets[name] = target
        elif p['type'] == 'BOOLEAN':
            require(type(default) is bool, name)
        elif p['type'] == 'TEXT':
            require(isinstance(default, str), name)
        else:
            raise ValueError('unsupported property: ' + name)
    kind = raw.get('kind', 'COMPONENT_SET')
    require(kind in ('COMPONENT', 'COMPONENT_SET'), 'unknown source kind')
    if kind == 'COMPONENT':
        require(not axes and len(raw['variants']) == 1
                and raw['variants'][0]['id'] == raw['id'], 'standalone identity mismatch')
    else:
        require(axes and raw['variants'], 'missing variants')
    seen, ids, sizes = set(), set(), []
    for v in raw['variants']:
        a = v['axes']
        require(set(a) == set(axes) and all(a[k] in axes[k] for k in axes), v['id'])
        pair = tuple(a[k] for k in axes)
        require(v['id'] and v['id'] not in ids and pair not in seen, 'duplicate variant')
        seen.add(pair)
        ids.add(v['id'])
        if v.get('measurement') == 'whole':
            require('control' not in v and not v.get('binding'), 'ambiguous measurement')
            row = dict(id=v['id'], axes=a, row_px=size(v['outer'], line='line' in v),
                       control_id=None, control_px=None, measurement='whole')
            if 'line' in v:
                line = v['line']
                require(line.get('type') == 'LINE' and line.get('visible') is True
                        and line.get('id') and line['id'] != v['id'], 'invalid line evidence')
                stroke = line.get('stroke_px')
                require(type(stroke) in (int, float) and math.isfinite(stroke) and stroke > 0,
                        'invalid line stroke')
                row['line'] = dict(line, render_px=size(line['render_px']))
            sizes.append(row)
            continue
        c = v['control']
        require(c['id'] and c['id'] != v['id'] and c['name'] != 'Checkbox Line Align',
                'measure the actual control, not the row or wrapper')
        binding = (v.get('binding') or {}).get('mainComponent')
        if binding is not None:
            require(binding in targets and c.get('main') == targets[binding]['id'],
                    'swap control mismatch: ' + v['id'])
        sizes.append(dict(id=v['id'], axes=a, row_px=size(v['outer']),
                          control_id=c['id'], control_px=size(c['size'])))
    total = math.prod(map(len, axes.values()))
    require(total <= 100000, 'axis product too large for exhaustive comparison')
    missing = [dict(zip(axes, x)) for x in itertools.product(*axes.values()) if x not in seen]
    if missing:
        require(notes.get('gap_reason', '').strip(), 'unexplained variant gap')
    gaps = notes.get('gaps', {})
    require(isinstance(gaps, dict) and all(k in ('selection', 'constraints', 'combinations', 'cases')
            and isinstance(v, str) and v.strip() for k, v in gaps.items()), 'invalid gaps')
    for k in ('selection', 'constraints'):
        require(isinstance(notes[k], list) and (notes[k] or k in gaps)
                and all(t['source'].strip() for t in notes[k]), k)
    refs = references(raw, batches, ids)
    combinations = []
    for item in notes['combinations']:
        matches = refs[item['node']]
        require(matches and item['text'].strip(), 'missing composition evidence')
        for m in matches:
            chain = m['chain']
            require(m.get('local_variant', m['main']) in ids and len(chain) > 1 and chain[0][0] == m['id']
                    and item['node'] in [r[0] for r in chain], 'wrong ancestor or main')
        combinations.append(dict(rule(item), instances=matches))
    cases = []
    for case in notes['cases']:
        require(case['platform'] in ('Web', 'Desktop') and case['node'] and case['source']
                and case['status'] in ('observed', 'pending', 'conflict'), 'case metadata')
        datetime.date.fromisoformat(case['date'])
        found = []
        for m in refs[case['root']]:
            path = [r[0] for r in m['chain']]
            if case['node'] not in path:
                continue
            require(m.get('local_variant', m['main']) in ids and path[0] == m['id'] and case['root'] in path
                    and path.index(case['node']) <= path.index(case['root']), 'case reference mismatch')
            link = dict(instance=m['id'], main=m['main'])
            if 'hidden' in m:
                link['hidden'] = m['hidden']
            if 'local_variant' in m:
                link.update(local_variant=m['local_variant'], main_key=m['mainKey'],
                            remote_set=m['setId'], set_key=m['setKey'])
            found.append(link)
        require(found, 'case not located')
        if case['status'] == 'observed':
            require(any(i.get('hidden') == [] for i in found), 'no visible case evidence')
            require(all(isinstance(case.get(k), str) and case[k].strip()
                        for k in ('entry', 'action', 'outcome')), 'missing operation record')
        cases.append(dict(case, instances=found))
    result = dict(schema_version=1, source=dict(file_key=raw['fileKey'], page=raw['page'],
                component_set=raw['id'], name=raw['name'], read_date=notes['read_date']),
                selection=[rule(x) for x in notes['selection']], combinations=combinations, properties=props,
                dimensions=sizes, constraints=[rule(x) for x in notes['constraints']], cases=cases,
                coverage=dict(expected=total, actual=len(ids), missing=missing,
                              gap_reason=notes.get('gap_reason')))
    if kind == 'COMPONENT':
        result['source']['kind'] = kind
    if gaps:
        result['gaps'] = gaps
    if raw.get('key'):
        result['source']['key'] = raw['key']
    if targets:
        result['swap_targets'] = targets
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'notes', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--refs', type=Path, action='append', default=[])
    parser.add_argument('--compare', type=Path, help='Compare with an earlier snapshot')
    args = parser.parse_args()
    try:
        def read(path):
            return json.loads(path.read_text(encoding='utf-8'))
        result = build(read(args.source), read(args.notes), [read(p) for p in args.refs])
        if args.compare:
            changes = compare(read(args.compare), result)
        payload = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        with args.output.open('x', encoding='utf-8') as out:
            out.write(payload + '\n')
        if args.compare:
            print(json.dumps(changes, ensure_ascii=False, indent=2))
    except (KeyError, ValueError, TypeError, AttributeError, IndexError, OSError) as exc:
        parser.error(str(exc))
