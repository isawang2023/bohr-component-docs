"""Check the JSON delivery against a separately captured design inventory."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from component_options import select


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def slug(key):
    require(isinstance(key, str) and re.fullmatch(r'[0-9]+(?::[0-9]+)?', key), 'invalid node ID')
    return key.replace(':', '-')


def verify_page(directory, page, entry, expected):
    path = directory / (slug(page) + '.json')
    require(path.is_file(), 'missing independent page evidence ' + page)
    require(path.resolve().parent == directory, 'invalid evidence location')
    raw = read(path)
    source = raw['rules']
    require(source['id'] == page and not source['issues'], 'invalid source ' + page)
    require(source['r'] == expected['rules'], 'source rules node ' + page)
    require(source['text'] == entry['rules']['text'], 'rules text differs ' + page)
    require(source['instances'] == entry['rules']['instances'], 'rules instances differ ' + page)
    examples = entry['examples']
    if expected['examples'] is not None:
        require(source['e'] == examples['node'], 'source example node ' + page)
    else:
        require(examples.get('reason') and not examples['instances'], 'missing example rationale ' + page)
    instances = source['exampleInstances']
    if 'chart' in raw:
        require(examples.get('sheets') == raw['chart'], 'example sheets differ ' + page)
        instances = [pair for sheet in raw['chart'] for pair in sheet['instances']]
    require(instances == examples['instances'], 'example instances differ ' + page)
    require(raw.get('resolution') == entry.get('resolution'), 'source mapping differs ' + page)
    require(digest(path) == expected['evidence_sha256'], 'stale source ' + page)


def verify_asset(directory, page, key, data):
    path = directory / 'assets' / slug(page) / (slug(key) + '.json')
    require(path.is_file(), 'missing independent asset evidence ' + key)
    require(directory in path.resolve().parents, 'invalid asset evidence location')
    source = read(path)
    for field in ('schema_version', 'source', 'properties', 'dimensions', 'coverage',
                  'selection', 'combinations', 'constraints', 'cases', 'swap_targets', 'gaps'):
        if field in source or field in data:
            require(field in source and field in data and
                    json.dumps(source[field], sort_keys=True) == json.dumps(data[field], sort_keys=True),
                    'asset ' + key + ' differs: ' + field)


def check(root, inventory, evidence=None):
    root = Path(root).resolve()
    directory = Path(evidence or root.parent / 'evidence').resolve()
    require(directory.is_dir() and directory != root and root not in directory.parents
            and directory not in root.parents,
            'missing or non-independent evidence directory')
    source_pages = {p.stem for p in directory.glob('*.json')}
    require(source_pages == {slug(p) for p in inventory['pages']}, 'source page coverage')
    source_assets = {str(p.relative_to(directory / 'assets'))
                     for p in (directory / 'assets').rglob('*.json')}
    require(source_assets == {slug(p) + '/' + slug(k) + '.json'
                              for p, row in inventory['pages'].items() for k in row['assets']},
            'source asset coverage')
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
        verify_page(directory, page, entry, expected)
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
            verify_asset(directory, page, key, data)
            select(data, {})
            require(len(data['dimensions']) == expected['assets'][key], 'variants ' + key)
        require(ids == set(expected['assets']), 'missing assets ' + page)
        require(bool(ids) == (entry['kind'] == 'assets'), 'empty or invented assets ' + page)
        if entry['kind'] == 'references':
            refs = expected.get('references')
            if refs is None:
                refs = read(directory / 'references' / (slug(page) + '.json'))
            require(entry['references'] == refs and refs and all(p in inventory['pages']
                    and inventory['pages'][p]['assets'] for p in entry['references']), page)
    require(pages == set(inventory['pages']), 'page coverage')
    return dict(pages=len(pages), assets=len(seen))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--evidence', type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.root, read(args.inventory), args.evidence)))
