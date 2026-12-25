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


class TemplateReferenceTests(unittest.TestCase):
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

        self.header_item = dict(self.item, id='examples-header', template_role='header')
        self.header_row = dict(self.row, id='examples-header')
        self.contract['checks'].append(self.header_item)
        self.report['checks'].append(self.header_row)
        root['checks'].append('examples-header')
        self.header_source = '31899:1808'
        self.header = dict(self.match, id='h', main=self.header_source, setId=self.header_source,
                           overrides=[dict(id='title', overriddenFields=['characters', 'hyperlink'])],
                           chain=[['h', '中文页头', 'INSTANCE'], ['c', 'Container', 'FRAME'],
                                  ['examples', 'Examples', 'FRAME']])
        self.header_ref = dict(id='examples', matches=[self.header], scanned=1,
                               unresolved=[], headerSlots=[['h', 'INSTANCE']])

    def errors(self):
        for name, source, ref, row in [('footer', CHINESE_FOOTER, self.ref, self.row),
                                       ('header', self.header_source, self.header_ref, self.header_row)]:
            raw = self.root / (name + '.json')
            raw.write_text(json.dumps(dict(fileKey=BOHRIUM_FILE, setId=source,
                                           page='page', sourceKey='key', refs=[ref])))
            row['evidence'] = [dict(path=raw.name, kind='raw-design',
                                    sha256=digest(raw), locator='examples')]
        return self.run_check()['errors']

    def test_header_allows_page_text_and_links(self):
        self.assertEqual([], self.errors())

    def test_footer_without_header_check_fails(self):
        del self.header_item['template_role']
        self.assertIn('页头', str(self.errors()))

    def test_header_rejects_legacy_master_even_with_chinese_title(self):
        self.header_source = '17031:160640'
        self.header.update(main=self.header_source, setId=self.header_source)
        self.assertIn('页头', str(self.errors()))

    def test_missing_static_or_duplicate_header_fails(self):
        for slots in ([], [['h', 'FRAME']], [['h', 'INSTANCE'], ['old', 'INSTANCE']]):
            with self.subTest(slots=slots):
                self.header_ref['headerSlots'] = slots
                self.assertIn('页头', str(self.errors()))

    def test_hidden_or_unverified_header_fails(self):
        for field, value in [('hidden', ['c']), ('mainKey', 'other'), ('remote', True)]:
            with self.subTest(field=field):
                self.header_ref['matches'] = [{**self.header, field:value}]
                self.assertIn('页头', str(self.errors()))

    def test_header_from_another_examples_root_fails(self):
        self.header_ref['id'] = self.header['chain'][-1][0] = 'other'
        self.assertIn('页头', str(self.errors()))

    def test_local_header_repair_checks_only_header(self):
        self.contract.update(task_mode='local', deliverables=[])
        self.contract['request_basis']['requested_mode'] = 'local'
        del self.contract['document_roots'], self.item['template_role']
        self.assertEqual([], self.errors())
        self.header_ref['matches'] = []
        self.assertIn('页头', str(self.errors()))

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
        del self.contract['document_roots'], self.header_item['template_role']
        self.assertEqual([], self.errors())
        self.match['main'] = 'other'
        self.assertIn('页脚', str(self.errors()))
