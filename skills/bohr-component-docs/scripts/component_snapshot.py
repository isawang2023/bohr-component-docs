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


def size(pair):
    require(isinstance(pair, list) and len(pair) == 2 and all(
        type(n) in (int, float) and math.isfinite(n) and n > 0 for n in pair), 'invalid size')
    return [round(n, 4) for n in pair]


def build(raw, notes):
    require(raw['id'] == notes['component_set'] and raw['fileKey'] == notes['file_key'],
            'source mismatch')
    datetime.date.fromisoformat(notes['read_date'])
    props = raw['def']
    axes, targets = {}, {}
    for name, p in props.items():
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
    require(axes and raw['variants'], 'missing variants')
    seen, ids, sizes = set(), set(), []
    for v in raw['variants']:
        a = v['axes']
        require(set(a) == set(axes) and all(a[k] in axes[k] for k in axes), v['id'])
        pair = tuple(a[k] for k in axes)
        require(v['id'] and v['id'] not in ids and pair not in seen, 'duplicate variant')
        seen.add(pair)
        ids.add(v['id'])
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
    for k in ('selection', 'constraints'):
        require(notes[k] and all(t['text'].strip() and t['source'].strip() for t in notes[k]), k)
    refs = {r['id']: r['matches'] for r in raw['refs']}
    combinations = []
    for item in notes['combinations']:
        matches = refs[item['node']]
        require(matches and item['text'].strip(), 'missing composition evidence')
        for m in matches:
            chain = m['chain']
            require(m['main'] in ids and len(chain) > 1 and chain[0][0] == m['id']
                    and item['node'] in [r[0] for r in chain], 'wrong ancestor or main')
        combinations.append(dict(item, instances=matches))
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
            require(m['main'] in ids and path[0] == m['id'] and case['root'] in path
                    and path.index(case['node']) <= path.index(case['root']), 'case reference mismatch')
            found.append(dict(instance=m['id'], main=m['main']))
        require(found, 'case not located')
        cases.append(dict(case, instances=found))
    result = dict(schema_version=1, source=dict(file_key=raw['fileKey'], page=raw['page'],
                component_set=raw['id'], name=raw['name'], read_date=notes['read_date']),
                selection=notes['selection'], combinations=combinations, properties=props,
                dimensions=sizes, constraints=notes['constraints'], cases=cases,
                coverage=dict(expected=total, actual=len(ids), missing=missing,
                              gap_reason=notes.get('gap_reason')))
    if targets:
        result['swap_targets'] = targets
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'notes', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    try:
        result = build(*(json.loads(p.read_text(encoding='utf-8')) for p in (args.source, args.notes)))
        with args.output.open('x', encoding='utf-8') as out:
            json.dump(result, out, ensure_ascii=False, indent=2, allow_nan=False)
            out.write('\n')
    except (KeyError, ValueError, TypeError, IndexError, OSError) as exc:
        parser.error(str(exc))
