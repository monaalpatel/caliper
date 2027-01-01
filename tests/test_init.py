"""Unit tests for scripts/init.py."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "init.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class InitScriptTests(unittest.TestCase):
    def test_creates_templates_and_specs_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            proc = _run(str(target))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue((target / ".caliper" / "specs").is_dir())
            for name in ("DESIGN.md", "RUNBOOK.md", "SECURITY.md"):
                path = target / ".caliper" / name
                self.assertTrue(path.is_file(), f"missing {name}")
                self.assertGreater(len(path.read_text(encoding="utf-8")), 0)
            self.assertIn("CREATED .caliper/specs/", proc.stdout)
            self.assertIn("CREATED .caliper/DESIGN.md", proc.stdout)

    def test_never_overwrites_existing_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            caliper = target / ".caliper"
            caliper.mkdir()
            custom = "# My custom design rules\n"
            (caliper / "DESIGN.md").write_text(custom, encoding="utf-8")

            proc = _run(str(target))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual((caliper / "DESIGN.md").read_text(encoding="utf-8"), custom)
            self.assertIn("SKIP    .caliper/DESIGN.md", proc.stdout)
            self.assertTrue((caliper / "RUNBOOK.md").is_file())
            self.assertTrue((caliper / "SECURITY.md").is_file())

    def test_dry_run_does_not_write_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            proc = _run(str(target), "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertFalse((target / ".caliper").exists())
            self.assertIn("[dry-run] CREATED .caliper/DESIGN.md", proc.stdout)

    def test_missing_target_exits_2(self) -> None:
        proc = _run("/nonexistent/caliper/init/target")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("ERROR:", proc.stderr)

    def test_refuses_symlinked_caliper_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            outside = base / "outside"
            outside.mkdir()
            target = base / "project"
            target.mkdir()
            (target / ".caliper").symlink_to(outside)

            proc = _run(str(target))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("symlink", proc.stderr.lower())


if __name__ == "__main__":
    unittest.main()
