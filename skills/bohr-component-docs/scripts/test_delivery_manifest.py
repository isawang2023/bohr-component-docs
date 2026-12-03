"""Synthetic record validation; does not certify Figma contents."""
import unittest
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
