import json
import tempfile
import unittest
from pathlib import Path

from check_json_delivery import check, digest


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'bundle'
        self.root.mkdir()
        self.source = self.root.parent / 'evidence/1.json'
        self.source.parent.mkdir()
        self.source.write_text(json.dumps(dict(rules=dict(id='1', r='2', issues=[],
            text=[['3', '规则']], instances=[], exampleInstances=[]))))
        self.entry = dict(page='1', file_key='file', kind='rules', assets=[],
                          rules=dict(node='2', text=[['3', '规则']], instances=[]),
                          examples=dict(node=None, instances=[], reason='仅规则'), evidence_sha256=digest(self.source))
        self.expected = dict(file_key='file', pages={'1': dict(kind='rules', assets={},
                             rules='2', examples=None, evidence_sha256=digest(self.source))})
        self.save()

    def save(self):
        path = self.root / 'rules.json'
        path.write_text(json.dumps(self.entry))
        item = dict(page='1', path=path.name, sha256=digest(path))
        (self.root / 'index.json').write_text(json.dumps(dict(file_key='file', pages=[item])))

    def test_rules_without_fake_variants(self):
        self.assertEqual(check(self.root, self.expected), dict(pages=1, assets=0))

    def test_changed_file(self):
        (self.root / 'rules.json').write_text('{}')
        with self.assertRaises(ValueError):
            check(self.root, self.expected)

    def test_invalid_reference(self):
        self.entry.update(kind='references', references=['missing'])
        self.expected['pages']['1'].update(kind='references', references=['missing'])
        self.save()
        with self.assertRaises(ValueError):
            check(self.root, self.expected)

    def test_stale_source(self):
        self.expected['pages']['1']['evidence_sha256'] = 'b' * 64
        with self.assertRaises(ValueError):
            check(self.root, self.expected)
