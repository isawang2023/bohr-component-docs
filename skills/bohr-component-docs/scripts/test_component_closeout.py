"""Offline closeout via the ordinary task CLI. No JSON-specific CLI switch."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import test_task_assurance as fixtures
from check_evidence import digest
import test_json_delivery as package_fixtures


class OrdinaryCloseout(unittest.TestCase):
    def setUp(self):
        self.task = fixtures.AssuranceTests()
        self.task.setUp()
        self.addCleanup(self.task.doCleanups)
        package = package_fixtures.DeliveryTest()
        package.setUp()
        self.addCleanup(package.doCleanups)
        self.package = package
        self.root = package.root.parent
        self.task.root = self.root
        self.task.raw.replace(self.root / self.task.raw.name)
        self.task.save_assurance()
        c = self.task.contract
        c['request_basis']['text'] = '把方向组件的说明改成中文。'
        c['component_scope'] = dict(file_key='file', pages=['1'])
        for i in (4, 8):
            c['checks'][i].update(applicable=False, reason='local translation only')
            self.task.report['checks'][i]['status'] = '不适用'
            self.task.report['checks'][i].pop('execution')
        self.task.run_check()
        self.inventory = self.root / 'inventory.json'
        self.inventory.write_text(json.dumps(package.expected))

    def close(self, expected):
        proc = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('check_evidence.py')),
                               str(self.root / 'contract.json'), str(self.root / 'report.json')],
                              text=True, capture_output=True)
        self.assertEqual(expected, proc.returncode, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual('通过' if not expected else '未通过', result['json_delivery']['status'])
        return result

    def test_local_change_runs_gate(self):
        self.close(0)
        source = self.package.source
        raw = json.loads(source.read_text())
        raw['rules']['text'][0][1] = '更新后的方向说明'
        source.write_text(json.dumps(raw))
        self.assertIn('rules text', str(self.close(1)))
        sha = digest(source)
        self.package.expected['pages']['1']['evidence_sha256'] = sha
        self.inventory.write_text(json.dumps(self.package.expected))
        self.package.entry['evidence_sha256'] = sha
        self.package.save()
        self.assertIn('rules text', str(self.close(1)))
        self.package.entry['rules']['text'] = raw['rules']['text']
        self.package.save()
        self.close(0)

    def test_missing_inventory_blocks(self):
        self.inventory.unlink()
        self.assertIn('inventory.json', str(self.close(1)))

    def test_unrelated_bundle_blocks(self):
        self.task.contract['component_scope']['pages'] = ['2']
        self.task.run_check()
        self.assertIn('task scope mismatch', str(self.close(1)))

    def test_changed_instances_block(self):
        self.package.entry['examples']['instances'] = [['4', '5']]
        self.package.save()
        self.close(1)
