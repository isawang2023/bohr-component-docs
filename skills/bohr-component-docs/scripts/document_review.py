"""Read-only review of explicitly located document sections and snapshot fields."""
import argparse
import json
import math
from pathlib import Path

if __package__:
    from .component_options import select
else:
    from component_options import select

ROLES = ('rules', 'examples', 'components', 'source')
TOPICS = ('selection', 'combinations', 'properties', 'dimensions', 'constraints', 'cases')


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError('Expected finite geometry')
    return value


def unique(rows):
    result = {}
    for row in rows:
        key = row[0]
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError('Missing or repeated ID: %r' % key)
        result[key] = row[1:]
    return result


def compare_asset(snapshot, live):
    """Compare observed rows, never generate absent combinations or edit JSON."""
    src = snapshot['source']
    for old, new in [('file_key', 'file_key'), ('page', 'sourcePage'),
                     ('component_set', 'id'), ('key', 'key')]:
        if not src.get(old) or live.get(new) != src[old]:
            raise ValueError('Check identity: ' + old)
    before = unique([[r['id'], r['axes'], *r['row_px']] for r in snapshot['dimensions']])
    after = unique(live['rows'])
    # A declared but absent combination is different from a truncated export.
    select(snapshot, {})
    if not after:
        raise ValueError('No live rows')
    kind = src.get('kind', 'COMPONENT_SET')
    if kind == 'COMPONENT':
        if set(before) != {live['id']} or set(after) != set(before):
            raise ValueError('Invalid standalone component')
    elif kind != 'COMPONENT_SET':
        raise ValueError('Invalid component kind')
    for rows in (before, after):
        for axes, w, h in rows.values():
            if (kind == 'COMPONENT_SET' and not isinstance(axes, dict)
                    or kind == 'COMPONENT' and axes not in (None, {})
                    or number(w) < 0 or number(h) < 0):
                raise ValueError('Invalid state row')
    changes = [] if src['name'] == live['name'] else ['name']
    old = {k: [v['type'], v.get('defaultValue'), v.get('variantOptions')]
           for k, v in snapshot['properties'].items()}
    new = unique(live['props'])
    if any(len(values) != 3 for values in new.values()):
        raise ValueError('Incomplete live property')
    seen_choices = set()
    axes = {k for k, values in new.items() if values[0] == 'VARIANT'}
    for choice, _, _ in after.values():
        if set(choice or {}) != axes:
            raise ValueError('Incomplete live axes')
        signature = json.dumps(choice or {}, sort_keys=True)
        if signature in seen_choices:
            raise ValueError('Repeated live combination')
        seen_choices.add(signature)
    for k in sorted(set(old) | set(new)):
        if json.dumps(old.get(k), sort_keys=True) != json.dumps(new.get(k), sort_keys=True):
            changes.append('property:' + k)
    for key in sorted(set(before) | set(after)):
        if key not in before:
            changes.append('added:' + key)
        elif key not in after:
            changes.append('removed:' + key)
        else:
            a, b = before[key], after[key]
            if (a[0] or {}) != (b[0] or {}):
                changes.append('axes:' + key)
            # Snapshots serialize component sizes to four decimal places.
            if any(round(i, 4) != round(j, 4) for i, j in zip(a[1:], b[1:])):
                changes.append('size:' + key)
    return changes


def review(pages):
    seen, results = set(), []
    for p in pages:
        key = (p['file_key'], p['page'])
        if not all(key) or key in seen or not p['read_date']:
            raise ValueError('Expected one dated row per file and page')
        seen.add(key)
        roots, unresolved = [], []
        for role in ROLES:
            node = p['roots'].get(role)
            if not node or not node.get('id') or node.get('visible') is not True or node.get('status') != 'located':
                unresolved.append(role)
                continue
            if number(node['width']) <= 0:
                raise ValueError('Invalid width')
            number(node['x'])
            roots.append(node)
        if len({r['id'] for r in roots}) != len(roots):
            layout = 'shared-root'
        elif unresolved:
            layout = 'unverified'
        elif any(a['x'] + a['width'] > b['x'] for a, b in zip(roots, roots[1:])):
            layout = 'order-or-overlap'
        else:
            layout = 'ordered'
        first = {}
        sections = unique([[s['id'], number(s['y']), s['topics']] for s in p['sections']])
        if "rules" in unresolved:
            sections = {}
        for node_id, (y, topics) in sorted(sections.items(), key=lambda x: x[1][0]):
            for topic in topics:
                if topic not in TOPICS:
                    raise ValueError('Unknown topic: ' + str(topic))
                first.setdefault(topic, (y, node_id))
        order = [[a,b] for i,a in enumerate(TOPICS) for b in TOPICS[i+1:]
                 if a in first and b in first and first[a][0] > first[b][0]]
        results.append(dict(file_key=key[0], page=key[1], read_date=p['read_date'],
                            layout=layout, unresolved=unresolved,
                            first_sections={t: v[1] for t,v in first.items()},
                            unlocated_topics=[t for t in TOPICS if t not in first],
                            review_order=order))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', type=Path)
    args = parser.parse_args()
    print(json.dumps(review(json.loads(args.pages.read_text(encoding='utf-8'))),
                     indent=2, ensure_ascii=False))
