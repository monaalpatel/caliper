"""Check the Caliper detector boundary without installing Impeccable in CI."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = (Path(__file__).resolve().parents[1] /
          "skills/caliper-design/caliper-audit/check_ui.py")
SPEC = importlib.util.spec_from_file_location("check_ui", SCRIPT)
check_ui = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_ui)


class CheckUiTests(unittest.TestCase):
    def invoke(self, *args, replies):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), patch.object(
            check_ui.subprocess, "run", side_effect=replies
        ) as runner:
            code = check_ui.main(list(args))
        return code, json.loads(output.getvalue()), runner

    @staticmethod
    def reply(code, rows, stderr=""):
        return subprocess.CompletedProcess([], code, json.dumps(rows), stderr)

    def test_rules_catalog_and_offline_environment(self):
        catalog = [{"id": "gradient-text", "name": "Gradient text"}]
        code, report, runner = self.invoke("rules", "--scope", "layout",
                                           replies=[self.reply(0, catalog)])
        self.assertEqual((code, report), (0, catalog))
        command = runner.call_args.args[0]
        self.assertEqual(command[1:], ["detect", "--json", "--scope", "layout", "--list-rules"])
        self.assertEqual(runner.call_args.kwargs["env"]["IMPECCABLE_OFFLINE"], "1")
        self.assertEqual(runner.call_args.kwargs["env"]["IMPECCABLE_NO_TELEMETRY"], "1")

    def test_reports_live_and_stale_inline_waivers(self):
        advisory = {"antipattern": "bounce-easing", "line": 10, "advisory": True}
        waived = {"antipattern": "gradient-text", "line": 20}
        unused = {"antipattern": "unused-ignore", "line": 5}
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "page.tsx").touch()
            code, report, _ = self.invoke(
                "--root", tmp, "scan", "--show-suppressed", "page.tsx",
                replies=[self.reply(2, [advisory, unused]),
                         self.reply(2, [advisory, waived, waived])],
            )
        self.assertEqual(code, 1)
        self.assertEqual(report["findings"], [advisory])
        self.assertEqual(report["unused_inline_ignores"], [unused])
        self.assertEqual(report["suppressed_inline"], [waived, waived])

    def test_changed_scan_preserves_advisory_status(self):
        row = {"antipattern": "bounce-easing", "advisory": True}
        code, report, runner = self.invoke("scan", "--changed", replies=[self.reply(0, [row])])
        self.assertEqual((code, report["status"], report["suppressed_inline"]), (0, "advisory", None))
        self.assertIn("--changed", runner.call_args.args[0])

    def test_operational_and_schema_errors_never_report_clean(self):
        for reply in (self.reply(1, [], "partial scan"), self.reply(0, [{"wrong": "schema"}]),
                      FileNotFoundError("not installed")):
            with self.subTest(reply=reply):
                code, report, _ = self.invoke("scan", "--changed", replies=[reply])
                self.assertEqual((code, report["status"]), (2, "incomplete"))

    def test_unstable_suppression_pass_is_incomplete(self):
        code, report, _ = self.invoke(
            "scan", "--changed", "--show-suppressed",
            replies=[self.reply(2, [{"antipattern": "gradient-text", "line": 2}]),
                     self.reply(0, [])],
        )
        self.assertEqual((code, report["status"]), (2, "incomplete"))


if __name__ == "__main__":
    unittest.main()
