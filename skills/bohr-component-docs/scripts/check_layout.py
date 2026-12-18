"""Validate vertical layout readbacks. Run with a JSON path.

expected: unique row IDs requiring first-line alignment
rows: [{id, control_top, control_height, first_top, line_height}]
probes: unique IDs scheduled for text expansion in a vertical stack
tests: [{id, before, after, restored}], each snapshot containing
  height, next_top, text_height and clearance (minimum rendered margin).
All measurements in px. Use only on stacks with a constant gap and origin.
"""
import json
import math
import sys
from pathlib import Path


def number(row, name):
    value = row[name]
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(name)
    return value


def verify(data):
    errors = []
    for plan, actual in [('expected', 'rows'), ('probes', 'tests')]:
        ids = data[plan]
        rows = data[actual]
        got = [row['id'] for row in rows]
        if not ids or len(ids) != len(set(ids)) or sorted(ids) != sorted(got):
            errors.append(plan + ': missing, duplicate or unexpected IDs')
    for r in data['rows']:
        h, line = number(r, 'control_height'), number(r, 'line_height')
        delta = number(r, 'control_top') + h/2 - number(r, 'first_top') - line/2
        if min(h, line) <= 0 or abs(delta) > 0.01:
            errors.append(f"{r['id']}: first line delta {delta:g}")
    for t in data['tests']:
        b, a, r = (t[k] for k in ('before', 'after', 'restored'))
        for k in ('height', 'next_top', 'text_height', 'clearance'):
            for x in (b, a, r):
                number(x, k)
            if abs(r[k] - b[k]) > 0.01:
                errors.append(f"{t['id']}: not restored {k}")
        if any(min(x['height'], x['text_height']) <= 0 or x['clearance'] < -0.01
               or x['next_top'] < x['height'] - 0.01 for x in (b, a, r)):
            errors.append(t['id'] + ': invalid bounds')
        growth = a['height'] - b['height']
        if growth <= 0 or a['text_height'] <= b['text_height'] or abs(
                a['next_top'] - b['next_top'] - growth) > 0.01:
            errors.append(t['id'] + ': reflow')
    return errors


if __name__ == '__main__':
    try:
        errors = verify(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
    except (IndexError, KeyError, TypeError, ValueError, OSError) as exc:
        errors = [str(exc)]
    print(json.dumps({'errors': errors}, ensure_ascii=False))
    sys.exit(bool(errors))
