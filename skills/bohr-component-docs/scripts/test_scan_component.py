"""Offline scanner checks. No CLI, network, or Figma session required."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import scan_component as scan


class ScanTests(unittest.TestCase):
    def test_entrypoint(self):
        result = subprocess.run([sys.executable, scan.__file__, "--help"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_read_only(self):
        with patch.object(scan.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 0, stdout='{"total":0}', stderr="diagnostic")) as runner:
            self.assertEqual(scan.run_codex("codex", "prompt", 10), '{"total":0}')
            args = runner.call_args.args[0]
            self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
            self.assertFalse(any("bypass" in arg for arg in args))

    def test_escaped_braces(self):
        self.assertEqual(scan.extract_json('{"label":"}"}'), {"label": "}"})

    def run_usage(self, reply):
        with tempfile.TemporaryDirectory() as tmp, patch.object(scan, "find_codex", return_value="codex"), \
                patch.object(scan, "run_codex", return_value=reply), \
                patch.object(sys, "argv", ["scan", "--file-key", "f", "--component-set",
                             "1:2", "--name", "box", "--only", "usage", "--out", tmp]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            path = Path(tmp) / "box-usage.json"
            path.write_text('{"prior":true}')
            return scan.main(), json.loads(path.read_text())

    def test_failure_preserves_previous_result(self):
        for bad in ['{"error":"no access"}', '{"message":"wrong response"}', "invalid"]:
            self.assertEqual(self.run_usage(bad), (1, {"prior": True}))

    def test_business_grouping(self):
        result, data = self.run_usage(json.dumps({"total": 2, "by_page": [],
            "by_block": [{"page": "P", "ancestors": ["P", "Flex", "Form / Account"],
                          "count": 2, "block_id": "2:3"}]}))
        self.assertEqual(result, 0)
        self.assertEqual(data["by_business_block"][0]["block"], "Form / Account")

    def test_cli_nonzero_rejects_partial_output(self):
        with patch.object(scan.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 1, stdout='{"total":0}', stderr="failed")):
            self.assertFalse(scan.run_codex("codex", "prompt", 10))

    def test_properties_owner_and_count(self):
        record = {"component_set": "1:2", "variant_count": 3,
                  "properties": {"State": {"type": "VARIANT"}}, "sizes": {"Default": [16, 16]}}
        self.assertTrue(scan.valid_result(record, "properties", "1:2"))
        self.assertFalse(scan.valid_result(record, "properties", "1:3"))
        self.assertFalse(scan.valid_result(dict(record, variant_count=0), "properties", "1:2"))
