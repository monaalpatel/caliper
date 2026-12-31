"""Drive the workflow evidence tools through their normal CLI entry points."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


SKILLS = Path(__file__).resolve().parents[1] / "skills"


def run_tool(tool, data=None, *args):
    return subprocess.run(
        [sys.executable, str(SKILLS / tool), *map(str, args)],
        input=json.dumps(data) if data is not None else None,
        text=True, capture_output=True, timeout=5, check=False,
    )


class InteractionEvidenceTests(unittest.TestCase):
    tool = "caliper-design/caliper-craft/compare_interactions.py"

    def test_comparison_preserves_focus_and_reports_regression_and_missing_probe(self):
        scope = "profile / test account / keyboard"
        before = {"focus": {"observed": "language-button"}, "saved": {"observed": True},
                  "confirmation": {"observed": None}}
        after = {"focus": {"observed": "language-button"}, "saved": {"observed": 1}}
        result = run_tool(self.tool, {"before": {"scope": scope, "checks": before},
                                      "after": {"scope": scope, "checks": after}})
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        rows = {row["check"]: row for row in report["checks"]}
        self.assertEqual(rows["focus"]["after"], {"observed": "language-button"})
        self.assertEqual(rows["focus"]["status"], "preserved")
        self.assertEqual(rows["saved"]["status"], "changed")
        self.assertEqual(rows["confirmation"]["status"], "unverified")

    def test_different_scope_is_invalid(self):
        probe = {"escape": {"observed": "launcher"}}
        result = run_tool(self.tool, {"before": {"scope": "keyboard", "checks": probe},
                                      "after": {"scope": "touch", "checks": probe}})
        self.assertEqual(result.returncode, 2)
        self.assertIn("same route", result.stderr)


class TraceEvidenceTests(unittest.TestCase):
    tool = "caliper-backend/caliper-spec/check_impact_trace.py"

    def test_reports_the_weakest_hop_and_separate_index_coverage(self):
        binding = {"from": "route", "to": "queue", "confidence": "configured",
                   "sources": ["binding.py:12", "flags.toml:4"]}
        effect = {"from": "queue", "to": "write", "confidence": "unknown",
                  "reason": "provider selection unavailable"}
        data = {"revision": "new", "index": {"revision": "old", "excluded": ["flags.toml"]},
                "environments": {"staging": [binding, effect], "preview": [binding]}}
        result = run_tool(self.tool, data)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["index"], {"revision": "old", "stale": True, "excluded": ["flags.toml"]})
        self.assertEqual(report["environments"]["staging"]["weakest_hops"], [2])
        self.assertEqual(report["environments"]["preview"]["confidence"], "configured")
        self.assertEqual(report["environments"]["preview"]["hops"][0]["sources"], binding["sources"])
        effect["from"] = "another queue"
        result = run_tool(self.tool, data)
        self.assertEqual(result.returncode, 2)
        self.assertIn("disconnected hop", result.stderr)


class ReleaseInventoryTests(unittest.TestCase):
    tool = "caliper-security/caliper-hardening/inspect_release_zip.py"

    def test_inspects_names_without_extraction_and_records_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "release.zip"
            with zipfile.ZipFile(archive, "w") as out:
                out.writestr("app/main.js", "export {}")
                out.writestr("app/main.js.map", "{}")
                out.writestr("app/.env", "KEY=value")
                out.writestr("app/.env.example", "KEY=placeholder")
                out.writestr("app/plugin.pack", "fixture")
            result = run_tool(self.tool, None, archive)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["digest"], "sha256:" + hashlib.sha256(archive.read_bytes()).hexdigest())
            self.assertEqual(report["inspector"]["version"], "1")
            flagged = [item["member"] for item in report["findings"]]
            self.assertEqual(flagged, ["app/.env", "app/main.js.map"])
            self.assertEqual(report["nested_coverage_gaps"][0]["member"], "app/plugin.pack")
            self.assertFalse(report["coverage"]["member_contents"])
            self.assertFalse(report["coverage"]["runtime"])
            self.assertEqual(list(Path(tmp).iterdir()), [archive])

    def test_invalid_zip_is_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "release.zip"
            archive.write_text("fixture")
            result = run_tool(self.tool, None, archive)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)
