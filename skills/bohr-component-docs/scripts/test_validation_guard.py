"""Behavior tests use real temporary ledgers and files, never remote tools."""
import concurrent.futures
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('validation_guard.py')

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.exists(), 'Missing local executable budget/evidence guard')
        spec = importlib.util.spec_from_file_location('validation_guard', SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / 'budget.sqlite'
        self.g = self.mod.Guard(self.db)
        self.scope = dict(component='file/page', node='1:2', state='Light', check_id='header',
                          revision='r1', source_revision='button-r1', dependency_revision='deps-r1')
        self.evidence = self.root / 'raw.json'
        self.evidence.write_text('{"actual":"readback"}')

    def start(self, limit=3, rounds=2):
        self.g.init('stable-batch', limit, rounds)
        self.g.begin()

    def passed(self):
        tickets = self.g.reserve(self.scope, 'read')
        self.g.claim(tickets[0])
        self.g.finish(tickets[0], 'passed', [self.evidence])

    def test_zero_budget_refuses_call(self):
        self.start(0)
        with self.assertRaises(self.mod.Denied): self.g.reserve(self.scope, 'read')
        self.assertEqual(self.g.status()['used_remote_calls'], 0)

    def test_cannot_reset_existing_ledger_even_with_new_batch_name(self):
        self.start()
        with self.assertRaises(self.mod.Denied): self.g.init('renamed', 100, 2)
        self.assertEqual(self.g.status()['max_remote_calls'], 3)

    def test_write_reserves_readback_and_protection_atomically(self):
        self.start(2)
        with self.assertRaises(self.mod.Denied): self.g.reserve(self.scope, 'write')
        self.assertEqual(self.g.status()['used_remote_calls'], 0)

    def test_write_followups_remain_usable_when_budget_fully_reserved(self):
        self.start(3)
        tickets = self.g.reserve(self.scope, 'write')
        self.assertEqual(len(tickets), 3)
        for t in tickets:
            self.g.claim(t)
            self.g.finish(t, 'observed', [self.evidence])
        self.assertEqual(self.g.status()['used_remote_calls'], 3)
        self.assertEqual(self.g.status()['pending'], 0)

    def test_claim_is_single_use_and_crash_does_not_refund(self):
        self.start(1)
        t = self.g.reserve(self.scope, 'read')[0]
        self.g.claim(t)
        with self.assertRaises(self.mod.Denied): self.g.claim(t)
        other = self.mod.Guard(self.db)
        self.assertEqual(other.status()['used_remote_calls'], 1)
        with self.assertRaises(self.mod.Denied): other.reserve(self.scope, 'read')

    def test_failed_call_is_charged_and_identical_retry_denied(self):
        self.start()
        t = self.g.reserve(self.scope, 'read')[0]
        self.g.claim(t)
        self.g.finish(t, 'failed', [])
        with self.assertRaises(self.mod.Denied): self.g.reserve(self.scope, 'read')
        self.assertEqual(self.g.status()['used_remote_calls'], 1)

    def test_round_limit_beats_remaining_calls(self):
        self.start(20)
        self.g.begin()
        with self.assertRaises(self.mod.Denied): self.g.begin()
        self.assertEqual(self.g.status()['rounds_used'], 2)

    def test_pending_tickets_block_new_round(self):
        self.start()
        self.g.reserve(self.scope, 'read')
        with self.assertRaises(self.mod.Denied): self.g.begin()

    def test_valid_evidence_reused_without_new_reservation(self):
        self.start()
        self.passed()
        self.assertEqual(self.g.reuse(self.scope, current=True)['decision'], 'reuse')
        with self.assertRaises(self.mod.Denied): self.g.reserve(self.scope, 'read')
        self.assertEqual(self.g.status()['used_remote_calls'], 1)

    def test_unknown_remote_revision_not_current_pass(self):
        self.start()
        self.passed()
        self.assertEqual(self.g.reuse(self.scope, current=False)['decision'], 'historical-only')

    def test_changed_dependency_requires_targeted_recheck(self):
        self.start()
        self.passed()
        changed = dict(self.scope, dependency_revision='deps-r2')
        self.assertEqual(self.g.reuse(changed)['decision'], 'needs-check')
        self.assertEqual(len(self.g.reserve(changed, 'read')), 1)

    def test_tampered_or_missing_evidence_cannot_be_reused(self):
        self.start()
        self.passed()
        self.evidence.write_text('changed')
        self.assertEqual(self.g.reuse(self.scope)['decision'], 'needs-check')
        self.evidence.unlink()
        self.assertEqual(self.g.reuse(self.scope)['decision'], 'needs-check')

    def test_missing_version_and_negative_budget_are_rejected(self):
        with self.assertRaises(self.mod.Denied): self.g.init('batch', -1, 2)
        self.start()
        with self.assertRaises(self.mod.Denied): self.g.reserve(dict(self.scope, revision=''), 'read')

    def test_parallel_reservations_cannot_overspend(self):
        self.start(1)
        def attempt(i):
            try:
                self.mod.Guard(self.db).reserve(dict(self.scope, node=str(i)), 'read')
                return True
            except self.mod.Denied: return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            self.assertEqual(sum(pool.map(attempt, range(6))), 1)
        self.assertEqual(self.g.status()['used_remote_calls'], 1)

    def test_partial_write_group_cannot_be_reused(self):
        self.start(3)
        tickets = self.g.reserve(self.scope, 'write')
        self.g.claim(tickets[0]); self.g.finish(tickets[0], 'observed', [self.evidence])
        self.g.claim(tickets[1]); self.g.finish(tickets[1], 'passed', [self.evidence])
        self.assertEqual(self.g.reuse(self.scope)['decision'], 'needs-check')

    def test_followup_cannot_be_claimed_before_write_resolved(self):
        self.start(3)
        tickets = self.g.reserve(self.scope, 'write')
        with self.assertRaises(self.mod.Denied): self.g.claim(tickets[1])

    def test_missing_saved_evidence_allows_one_targeted_recheck(self):
        self.start(3)
        self.passed()
        self.evidence.unlink()
        self.assertEqual(len(self.g.reserve(self.scope, 'read')), 1)
        with self.assertRaises(self.mod.Denied): self.g.reserve(self.scope, 'read')

    def test_write_receipt_cannot_certify_acceptance(self):
        self.start(3)
        t = self.g.reserve(self.scope, 'write')[0]
        self.g.claim(t)
        with self.assertRaises(self.mod.Denied): self.g.finish(t, 'passed', [self.evidence])

    def report_files(self):
        import hashlib
        contract = self.root/'contract.json'; contract.write_text('{"checks":[]}')
        report = self.root/'report.json'
        report.write_text(json.dumps({'contract_sha256': hashlib.sha256(contract.read_bytes()).hexdigest(),
            'revision': 'r1', 'checks': [{'id': 'header', 'target': '1:2', 'checked_revision': 'r1',
            'status': '已通过', 'evidence': [{'path': 'raw.json', 'sha256': hashlib.sha256(self.evidence.read_bytes()).hexdigest()}]}]}))
        return contract, report

    def test_existing_report_can_be_adopted_at_zero_remote_budget(self):
        self.g.init('batch', 0)
        contract, report = self.report_files()
        self.g.adopt(self.scope, contract, report)
        self.assertEqual(self.g.reuse(self.scope, current=True)['decision'], 'reuse')
        self.assertEqual(self.g.status()['used_remote_calls'], 0)
        report.write_text('{}')
        self.assertEqual(self.g.reuse(self.scope)['decision'], 'needs-check')

    def test_adoption_rejects_wrong_target_or_evidence_digest(self):
        self.g.init('batch', 0)
        contract, report = self.report_files()
        with self.assertRaises(self.mod.Denied): self.g.adopt(dict(self.scope, node='other'), contract, report)
        self.evidence.write_text('tampered')
        with self.assertRaises(self.mod.Denied): self.g.adopt(self.scope, contract, report)

    def test_cli_denial_is_nonzero_and_persistent(self):
        def run(*args):
            return subprocess.run([sys.executable, '-B', str(SCRIPT), '--ledger', str(self.db), *args], capture_output=True, text=True)
        self.assertEqual(run('init', '--batch', 'b', '--calls', '0').returncode, 0)
        self.assertEqual(run('begin').returncode, 0)
        req = self.root/'request.json'
        req.write_text(json.dumps(self.scope))
        denied = run('reserve', '--scope', str(req), '--operation', 'read')
        self.assertEqual(denied.returncode, 1)
        self.assertEqual(json.loads(denied.stdout)['decision'], 'deny')
        self.assertEqual(json.loads(run('status').stdout)['used_remote_calls'], 0)

if __name__ == '__main__': unittest.main()
