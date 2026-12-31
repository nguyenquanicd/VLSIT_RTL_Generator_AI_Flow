"""Regression tests for R-053 exclusions from Gate 5."""

import json
import tempfile
import unittest
from pathlib import Path

from check_verification_gate import GateError, check_formal_signoff, check_regression, digest


class FormalSignoffTest(unittest.TestCase):
    def test_raw_diagnostic_cannot_be_reported_as_proven(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw = root / "results.json"
            prop = {"property_id": "as_state", "status": "proven", "run_id": "formal-1"}
            formal = {"properties": [prop]}
            for evidence in (
                {"results": [{"status": "PROVEN"}]},
                {"signoff_eligible": False, "results": [{"status": "PROVEN"}]},
                {"results": [{"status": "DIAGNOSTIC", "tool_status": "PROVEN"}]},
            ):
                with self.subTest(evidence=evidence):
                    raw.write_text(json.dumps(evidence), encoding="utf-8")
                    prop["result_artifact"] = {"path": raw.name, "sha256": digest(raw)}
                    if evidence["results"][0]["status"] == "PROVEN" and "signoff_eligible" not in evidence:
                        check_formal_signoff(root, formal)
                    else:
                        with self.assertRaisesRegex(GateError, "R-053.*raw formal evidence"):
                            check_formal_signoff(root, formal)

    def test_diagnostic_run_id_cannot_enter_formal_regression(self):
        report = {
            "regression_rounds": [{
                "round": 1, "result": "pass", "started_utc": "2026-12-31T01:00:00Z",
                "finished_utc": "2026-12-31T01:01:00Z", "tc_run_ids": {},
                "property_run_ids": {"as_state": "formal-1"},
            }],
            "bug_fixes": [],
            "formal_summary": {"diagnostic_run_ids": ["formal-1"]},
        }
        with self.assertRaisesRegex(GateError, "R-053.*diagnostic run.*regression"):
            check_regression(report, [])


if __name__ == "__main__":
    unittest.main()
