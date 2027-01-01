"""Capability contract and measurement requirements at the Gate 5 boundary."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from check_verification_gate import GateError, check_capability_signoff, digest


class CapabilitySignoffTest(unittest.TestCase):
    def test_legacy_spec_retains_its_gate_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "hds.md").write_text("# Approved legacy HDS\n", encoding="utf-8")
            self.assertIsNone(check_capability_signoff(root, "hds.md"))

    def test_gate_requires_and_hashes_capability_measurements(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "spec").mkdir()
            (root / "schemas").mkdir()
            (root / "spec/hds.md").write_text(
                "### 11.3\n**Capability contract:** [CSR source](map.json)\n", encoding="utf-8")
            (root / "spec/map.json").write_text(json.dumps({"capabilities": {"mode": "local"}}))
            checker = root / "checker.py"
            checker.touch()
            with self.assertRaisesRegex(GateError, "missing.*capability_results"):
                check_capability_signoff(root, "spec/hds.md", checker)
            evidence = root / "schemas/capability_results.json"
            evidence.write_text(json.dumps({"runs": []}))
            with patch("check_verification_gate.subprocess.run") as run:
                run.return_value = subprocess.CompletedProcess([], 1, "", "override read 0x10; expected 0x20")
                with self.assertRaisesRegex(GateError, "read 0x10; expected 0x20"):
                    check_capability_signoff(root, "spec/hds.md", checker)
                run.return_value = subprocess.CompletedProcess([], 0, "", "")
                self.assertEqual(check_capability_signoff(root, "spec/hds.md", checker), digest(evidence))
                self.assertEqual(run.call_args.args[0][-3:],
                                 [str(root / "spec/map.json"), "--results", str(evidence)])
