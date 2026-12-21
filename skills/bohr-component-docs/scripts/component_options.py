"""Resolve explicit variant choices against one saved component snapshot."""
import argparse
import json
import math
from pathlib import Path


def select(snapshot, filters):
    if snapshot['schema_version'] != 1 or not isinstance(filters, dict):
        raise ValueError('Expected a v1 snapshot and an object of variant filters')
    source = snapshot['source']
    rows, coverage = snapshot['dimensions'], snapshot['coverage']
    axes = {k: v['variantOptions'] for k, v in snapshot['properties'].items()
            if v['type'] == 'VARIANT'}
    kind = source.get('kind', 'COMPONENT_SET')
    if kind == 'COMPONENT':
        if axes or len(rows) != 1 or rows[0]['id'] != source['component_set']:
            raise ValueError('Invalid standalone component')
    elif kind != 'COMPONENT_SET' or not axes:
        raise ValueError('Missing variant axes')
    for key, values in axes.items():
        if not isinstance(values, list) or not values or len(set(values)) != len(values):
            raise ValueError('Invalid options: ' + key)
    total = math.prod(map(len, axes.values()))
    if (not rows or coverage['actual'] != len(rows) or total != coverage['expected']
            or total != len(rows) + len(coverage['missing'])
            or len({r['id'] for r in rows if r['id']}) != len(rows)):
        raise ValueError('Incomplete coverage or duplicate ID')
    seen = set()
    for choice in [r['axes'] for r in rows] + coverage['missing']:
        if set(choice) != set(axes) or any(choice[k] not in axes[k] for k in axes):
            raise ValueError('Invalid variant row')
        key = tuple(choice[k] for k in axes)
        if key in seen:
            raise ValueError('Overlapping coverage')
        seen.add(key)
    for key, value in filters.items():
        if key not in axes or value not in axes[key]:
            raise ValueError(f'Unknown axis or option: {key}={value}. Declared axes: {axes}')
    matches = []
    alternatives = {k: [] for k in filters}
    for row in rows:
        diff = [k for k in filters if row['axes'][k] != filters[k]]
        if not diff:
            matches.append(row)
        elif len(diff) == 1:
            key = diff[0]
            value = row['axes'][key]
            if value not in alternatives[key]:
                alternatives[key].append(value)
    result = 'absent' if not matches else ('exact' if set(filters) == set(axes) else 'partial')
    return dict(source=source, result=result, matches=matches,
                alternatives={} if matches else alternatives,
                constraints=snapshot.get('constraints', []), gaps=snapshot.get('gaps', {}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('filters', help='JSON object of axis names and exact values')
    args = parser.parse_args()
    try:
        output = select(json.loads(args.snapshot.read_text(encoding='utf-8')), json.loads(args.filters))
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        parser.error(str(exc))
