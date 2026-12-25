"""Synthetic record validation; does not certify Figma contents."""
import json
import unittest
from check_evidence import BOHRIUM_FILE, CHINESE_FOOTER, digest
import test_check_evidence as fixtures


class DeliveryManifestTests(unittest.TestCase):
    run_check = fixtures.EvidenceTests.run_check

    def setUp(self):
        fixtures.EvidenceTests.setUp(self)
        from test_package_contract import document_fixture
        document_fixture(self)

    def test_separate_roots_with_registered_checks_pass(self):
        self.assertEqual([], self.run_check()['errors'])

    def test_full_documentation_without_roots_is_rejected(self):
        del self.contract['document_roots']
        self.assertTrue(self.run_check()['errors'])

    def test_rules_and_examples_cannot_share_one_root(self):
        self.contract['document_roots']['examples']['node_id'] = '1:1'
        self.assertTrue(self.run_check()['errors'])

    def test_dangling_check_cannot_cover_deliverable(self):
        self.contract['document_roots']['examples']['checks'] = ['missing']
        self.assertTrue(self.run_check()['errors'])

    def test_inapplicable_checks_cannot_cover_deliverable(self):
        next(x for x in self.contract['checks'] if x['id'] == 'rules-A').update(applicable=False, reason='excluded')
        next(x for x in self.report['checks'] if x['id'] == 'rules-A')['status'] = '不适用'
        self.assertTrue(self.run_check()['errors'])

    def test_explicit_cross_file_requirement_is_enforced(self):
        self.contract['separate_document_files'] = True
        self.assertTrue(self.run_check()['errors'])

    def test_cross_file_roots_with_same_node_number_are_distinct(self):
        self.contract['separate_document_files'] = True
        self.contract['document_roots']['examples'].update(file_key='other', node_id='1:1')
        for row in self.report['checks']:
            if row['id'] in self.contract['document_roots']['examples']['checks']:
                row['target_root'] = {'file_key': 'other', 'node_id': '1:1'}
        self.assertEqual([], self.run_check()['errors'])

    def test_local_edit_does_not_require_whole_document_manifest(self):
        self.contract.update(task_mode='local')
        self.contract['request_basis']['requested_mode'] = 'local'
        self.contract.pop('deliverables')
        self.contract.pop('document_roots')
        self.assertEqual([], self.run_check()['errors'])


class FooterTests(unittest.TestCase):
    run_check = fixtures.EvidenceTests.run_check

    def setUp(self):
        DeliveryManifestTests.setUp(self)
        root = self.contract['document_roots']['examples']
        root['file_key'] = BOHRIUM_FILE
        for row in self.report['checks']:
            if row['id'] in root['checks']:
                row['target_root']['file_key'] = BOHRIUM_FILE
        self.item = next(x for x in self.contract['checks'] if x['id'] == 'examples-B')
        self.item['template_role'] = 'footer'
        self.row = next(x for x in self.report['checks'] if x['id'] == 'examples-B')
        self.match = dict(id='i', main=CHINESE_FOOTER, setId=CHINESE_FOOTER,
                          mainKey='key', setKey='key', remote=False, overrides=[],
                          hidden=[], sizing=['FILL', 'HUG'], chain=[
                              ['i', '页脚', 'INSTANCE'], ['c', 'Container', 'FRAME'],
                              ['examples', 'Examples', 'FRAME']])
        self.ref = dict(id='examples', matches=[self.match], scanned=1,
                        unresolved=[], footerSlots=[['i', 'INSTANCE']])

    def errors(self):
        raw = self.root / 'footer.json'
        raw.write_text(json.dumps(dict(fileKey=BOHRIUM_FILE, setId=CHINESE_FOOTER,
                                       page='page', sourceKey='key', refs=[self.ref])))
        self.row['evidence'] = [dict(path=raw.name, kind='raw-design',
                                     sha256=digest(raw), locator='examples')]
        return self.run_check()['errors']

    def test_visible_footer_passes(self):
        self.assertEqual([], self.errors())

    def test_layout_alone_is_insufficient(self):
        del self.item['template_role']
        self.assertIn('页脚', str(self.errors()))

    def test_missing_readback_is_rejected(self):
        self.assertIn('页脚', str(self.run_check()['errors']))

    def test_empty_static_or_duplicate_slots_fail(self):
        for slots in ([], [['i','FRAME']], [['i','INSTANCE'],['old','FRAME']]):
            with self.subTest(slots=slots):
                self.ref['footerSlots'] = slots
                self.assertIn('页脚', str(self.errors()))

    def test_wrong_source_hidden_overridden_or_fixed_fail(self):
        for field, value in [('main','other'), ('mainKey','other'), ('hidden',['c']),
                             ('overrides',['characters']), ('sizing',['FIXED','HUG'])]:
            with self.subTest(field=field):
                self.ref['matches'] = [{**self.match, field:value}]
                self.assertIn('页脚', str(self.errors()))

    def test_another_examples_root_fails(self):
        self.ref['id'] = self.match['chain'][-1][0] = 'other'
        self.assertIn('页脚', str(self.errors()))

    def test_local_footer_repair_needs_no_other_roots(self):
        self.contract.update(task_mode='local', deliverables=[])
        self.contract['request_basis']['requested_mode'] = 'local'
        del self.contract['document_roots']
        self.assertEqual([], self.errors())
        self.match['main'] = 'other'
        self.assertIn('页脚', str(self.errors()))
