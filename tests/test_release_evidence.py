"""Exercise the release evidence ledger through its CLI."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "skills/caliper-security/caliper-preprod/recipes/check_release_evidence.py"
RELEASE = "sha256:candidate"
CHECKS = ("SCAN", "SEC", "DB", "CODE", "DEP", "AI", "DEPLOY", "FE", "OBS")


class ReleaseEvidenceTests(unittest.TestCase):
    def run_check(self, evidence):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "evidence.json"
            path.write_text(evidence if isinstance(evidence, str) else json.dumps(evidence),
                            encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CHECKER), "--release", RELEASE, str(path)],
                capture_output=True, text=True, timeout=10, check=False,
            )
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)

    def complete_evidence(self):
        return {
            name: {"release": RELEASE, "status": "PASS", "evidence": f"CI result {name}"}
            for name in CHECKS
        }

    def test_complete_evidence_for_exact_release_passes(self):
        evidence = self.complete_evidence()
        evidence["AI"].update(status="NOT_APPLICABLE", evidence="No AI component")
        code, report = self.run_check(evidence)
        self.assertEqual((code, report["verdict"]), (0, "PASS"))
        self.assertEqual(report["release"], RELEASE)
        self.assertEqual(set(report["checks"]), set(CHECKS))

    def test_missing_stale_or_skipped_required_checks_are_incomplete(self):
        evidence = self.complete_evidence()
        del evidence["OBS"]
        evidence["DB"]["release"] = "sha256:previous"
        evidence["SCAN"]["status"] = "NOT_APPLICABLE"
        evidence["FE"]["evidence"] = " "
        code, report = self.run_check(evidence)
        self.assertEqual((code, report["verdict"]), (2, "INCOMPLETE"))
        self.assertEqual({gap["check"] for gap in report["gaps"]}, {"DB", "FE", "OBS", "SCAN"})

    def test_blocker_takes_precedence_over_incomplete_coverage(self):
        evidence = self.complete_evidence()
        del evidence["OBS"]
        evidence["SEC"].update(status="BLOCKED", evidence="High finding still open")
        code, report = self.run_check(evidence)
        self.assertEqual((code, report["verdict"]), (1, "BLOCKED"))
        self.assertEqual(report["blockers"], [{"check": "SEC", "reason": "High finding still open"}])
        self.assertEqual(report["gaps"][0]["check"], "OBS")

    def test_ambiguous_or_invalid_json_never_passes(self):
        for raw in ('{"SEC": {}, "SEC": {}}', '{"SCAN":', '[]'):
            with self.subTest(raw=raw):
                code, report = self.run_check(raw)
                self.assertEqual((code, report["verdict"]), (2, "INCOMPLETE"))
                self.assertEqual(report["gaps"][0]["check"], "INPUT")
