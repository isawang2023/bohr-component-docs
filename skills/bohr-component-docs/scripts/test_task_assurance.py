"""Synthetic regressions for lost field evidence and premature issue closure."""
import copy
import json
from check_evidence import digest
from test_check_evidence import EvidenceTests
import unittest


class AssuranceTests(unittest.TestCase):
    run_check = EvidenceTests.run_check
    def setUp(self):
        EvidenceTests.setUp(self)
        self.contract['assurance_version'] = 1
        self.contract['protection_scope'] = [{'id': 'old-label', 'fields': ['characters', 'x']}]
        self.before = {'nodes': [{'id': 'old-label', 'fields': {'characters': 'Label', 'x': 4}}]}
        self.after = copy.deepcopy(self.before)
        self.ledger = {'issues': []}
        self.assurance = {'checked_revision': 'r1', 'dispositions': []}
        self.save_assurance()

    def ref(self, name, value):
        p = self.root / name
        p.write_text(json.dumps(value))
        return {'path': name, 'sha256': digest(p), 'locator': name}

    def save_assurance(self):
        self.assurance['before'] = self.ref('before.json', self.before)
        self.assurance['after'] = self.ref('after.json', self.after)
        self.assurance['ledger'] = self.ref('issues.json', self.ledger)
        self.assurance['ledger_source'] = self.ref('current-issues.json', self.ledger)
        self.report['assurance'] = self.assurance

    def errors(self):
        self.save_assurance()
        return self.run_check()['errors']

    def issue(self):
        self.ledger['issues'] = [{'id': 'I-1', 'source': 'human', 'summary': 'wrong platform',
            'prevention': 'check platform-specific source and target', 'events': [
                {'type': 'reported', 'actor': 'reviewer', 'role': 'human', 'date': '2026-12-03',
                 'revision': 'r0', 'evidence': self.ref('feedback.txt', {'text': 'wrong platform'})}]}]
        self.assurance['dispositions'] = [{'id': 'I-1', 'action': 'regression', 'checks': ['D'], 'checked_revision': 'r1'}]

    def test_field_records_unchanged_pass(self):
        self.assertEqual([], self.errors())

    def test_hash_only_protection_is_rejected(self):
        self.before = {'sha256': 'summary-only'}
        self.assertTrue(any('逐字段' in e for e in self.errors()))

    def test_missing_before_field_is_rejected(self):
        del self.before['nodes'][0]['fields']['x']
        self.assertTrue(any('字段覆盖' in e for e in self.errors()))

    def test_hidden_geometry_drift_cannot_be_waived(self):
        self.after['nodes'][0]['fields']['x'] = 4.5
        self.assertTrue(any('old-label.x' in e for e in self.errors()))

    def test_unread_historical_issue_is_rejected(self):
        self.issue(); self.assurance['dispositions'] = []
        self.assertTrue(any('I-1' in e for e in self.errors()))

    def test_human_issue_fixed_without_review_stays_open(self):
        self.issue()
        self.assertTrue(any('人工复核' in e for e in self.errors()))

    def test_agent_cannot_close_human_issue(self):
        self.issue()
        for kind in ['fixed', 'verified']:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'agent', 'role': 'agent', 'revision': 'r1', 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {'observed': True})})
        self.assertTrue(any('人工复核' in e for e in self.errors()))

    def test_human_review_at_wrong_revision_is_rejected(self):
        self.issue()
        for kind, rev in [('fixed','r1'),('verified','r0')]:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': rev, 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {})})
        self.assertTrue(any('人工复核' in e for e in self.errors()))

    def test_unrelated_full_issue_does_not_expand_local_task(self):
        self.issue()
        self.assurance['dispositions'] = [{'id': 'I-1', 'action': 'outside-scope', 'reason': 'local text only; no business edits; full issue remains open'}]
        self.assertEqual([], self.errors())

    def test_stale_issue_snapshot_is_rejected(self):
        self.save_assurance()
        (self.root/'issues.json').write_text('{}')
        self.assertTrue(any('摘要' in e for e in self.run_check()['errors']))

    def test_safety_record_cannot_be_omitted(self):
        self.report.pop('assurance')
        self.assertTrue(any('assurance' in e for e in self.run_check()['errors']))

    def test_current_human_review_can_close_issue(self):
        self.issue()
        for kind in ['fixed', 'verified']:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': 'r1', 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {'decision': 'passed'})})
        self.assertEqual([], self.errors())

    def test_reopened_human_issue_is_not_closed(self):
        self.issue()
        for kind in ['fixed', 'verified', 'reopened']:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': 'r1', 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {'decision': kind})})
        self.assertTrue(any('人工复核' in e for e in self.errors()))

    def test_cli_cannot_drop_new_fields_to_use_legacy_api(self):
        import subprocess
        import sys
        from pathlib import Path
        self.contract.pop('assurance_version')
        self.report.pop('assurance')
        self.run_check()
        result = subprocess.run([sys.executable, str(Path(__file__).with_name('check_evidence.py')), str(self.root/'contract.json'), str(self.root/'report.json')], capture_output=True, text=True)
        self.assertEqual(1, result.returncode)
        self.assertIn('assurance', result.stdout)

    def test_old_human_approval_requires_explicit_impact_evidence(self):
        self.issue()
        for kind in ['fixed', 'verified']:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': 'r0', 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {'decision': 'passed'})})
        self.assertTrue(any('人工结论复用' in e for e in self.errors()))

    def test_unaffected_human_approval_can_reuse_with_evidence(self):
        self.issue()
        for kind in ['fixed', 'verified']:
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': 'r0', 'date': '2026-12-03', 'evidence': self.ref(kind+'.json', {'decision': 'passed'})})
        self.assurance['dispositions'][0]['human_review_reuse'] = {'from_revision': 'r0', 'to_revision': 'r1', 'target': 'old-label', 'fields': ['characters'], 'reason': 'this reviewed text did not change', 'evidence': self.ref('impact.json', {'before': 'Label', 'after': 'Label'})}
        self.assertEqual([], self.errors())

    def test_default_api_cannot_bypass_assurance_by_deleting_declaration(self):
        from check_evidence import validate
        self.contract.pop('assurance_version'); self.report.pop('assurance')
        self.run_check()
        self.assertTrue(any('assurance' in e for e in validate(self.root/'contract.json', self.root/'report.json')['errors']))

    def test_old_ledger_snapshot_cannot_hide_new_feedback(self):
        self.save_assurance()
        (self.root/'current-issues.json').write_text('{"issues": [{"id": "new-feedback"}]}')
        self.assertTrue(any('摘要' in e for e in self.run_check()['errors']))

    def test_reopened_issue_cannot_reuse_fix_before_reopen(self):
        self.issue()
        for seq, kind in enumerate(['fixed', 'verified', 'reopened', 'verified']):
            self.ledger['issues'][0]['events'].append({'type': kind, 'actor': 'reviewer', 'role': 'human', 'revision': 'r1', 'date': '2026-12-03', 'evidence': self.ref(str(seq)+kind+'.json', {'decision': kind})})
        self.assertTrue(any('人工复核' in e for e in self.errors()))
