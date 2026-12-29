"""Check the JSON delivery against a separately captured design inventory."""
import argparse
import hashlib
import json
from pathlib import Path

from component_options import select


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root, inventory):
    root = Path(root).resolve()
    pages = set()
    seen = set()

    def load(item):
        path = (root / item['path']).resolve()
        require(root in path.parents and path.is_file(), str(path))
        require(digest(path) == item['sha256'], 'changed file: ' + str(path))
        return json.loads(path.read_text(encoding='utf-8'))

    catalog = json.loads((root / 'index.json').read_text(encoding='utf-8'))
    require(inventory['pages'] and catalog['file_key'] == inventory['file_key'], 'file key')
    for item in catalog['pages']:
        page = item['page']
        require(page not in pages, 'duplicate page ' + page)
        pages.add(page)
        expected = inventory['pages'][page]
        entry = load(item)
        require(entry['page'] == page and entry['file_key'] == inventory['file_key'], page)
        require(entry['kind'] == expected['kind'] and entry['kind'] in
                ('assets', 'rules', 'references'), 'invalid kind ' + page)
        require(entry['rules']['node'] == expected['rules'] and entry['rules']['text'],
                'rules ' + page)
        require(entry['examples']['node'] == expected['examples'], 'examples ' + page)
        require(entry['evidence_sha256'] == expected['evidence_sha256'], 'stale evidence ' + page)
        ids = set()
        for asset in entry['assets']:
            data = load(asset)
            src = data['source']
            key = src['component_set']
            require(src['page'] == page and src['file_key'] == inventory['file_key']
                    and key == asset['id'] and key not in seen, 'source ' + key)
            seen.add(key)
            ids.add(key)
            require(all(k in data for k in ('selection', 'combinations', 'properties',
                                           'dimensions', 'constraints', 'cases')), key)
            select(data, {})
            require(len(data['dimensions']) == expected['assets'][key], 'variants ' + key)
        require(ids == set(expected['assets']), 'missing assets ' + page)
        require(bool(ids) == (entry['kind'] == 'assets'), 'empty or invented assets ' + page)
        if entry['kind'] == 'references':
            require(entry['references'] and all(p in inventory['pages']
                    and inventory['pages'][p]['assets'] for p in entry['references']), page)
    require(pages == set(inventory['pages']), 'page coverage')
    return dict(pages=len(pages), assets=len(seen))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('inventory', type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.root, json.loads(args.inventory.read_text(encoding='utf-8')))))
