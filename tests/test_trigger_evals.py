"""Offline tests for Caliper router trigger coverage and install.sh safety."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
TRIGGERS_DIR = ROOT / "evals" / "triggers"
INSTALL_SH = ROOT / "scripts" / "install.sh"

_spec = importlib.util.spec_from_file_location("check_triggers", TRIGGERS_DIR / "check_triggers.py")
assert _spec and _spec.loader
check_triggers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_triggers)


class TriggerEvalTests(unittest.TestCase):
    def test_all_trigger_cases_pass_offline_check(self) -> None:
        report = check_triggers.check_cases(TRIGGERS_DIR / "cases.json")
        self.assertEqual(report["status"], "pass", report["failures"])
        self.assertGreaterEqual(report["positive"], 10)
        self.assertGreaterEqual(report["negative"], 3)

    def test_install_sh_passes_posix_syntax_and_pins_release_tags(self) -> None:
        text = INSTALL_SH.read_text(encoding="utf-8")
        self.assertIn("resolve_latest_tag", text)
        self.assertIn("refs/tags/", text)
        self.assertIn("has local changes; refusing to overwrite", text)
        if shutil.which("sh"):
            res = subprocess.run(["sh", "-n", str(INSTALL_SH)], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main()
