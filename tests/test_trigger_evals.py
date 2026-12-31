"""Offline tests for Caliper description-coverage checks and installers."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TRIGGERS_DIR = ROOT / "evals" / "triggers"
INSTALL_SH = ROOT / "scripts" / "install.sh"
INSTALL_PS1 = ROOT / "scripts" / "install.ps1"

_spec = importlib.util.spec_from_file_location("check_triggers", TRIGGERS_DIR / "check_triggers.py")
assert _spec and _spec.loader
check_triggers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_triggers)


class DescriptionCoverageAndInstallerTests(unittest.TestCase):
    def test_description_coverage_check_passes_and_reports_kind(self) -> None:
        report = check_triggers.check_cases(TRIGGERS_DIR / "cases.json")
        self.assertEqual(report["kind"], "description-coverage")
        self.assertEqual(report["status"], "pass", report["failures"])
        self.assertGreaterEqual(report["positive"], 10)
        self.assertGreaterEqual(report["negative"], 3)

    def test_install_ps1_pins_tags_and_checks_exit_codes(self) -> None:
        text = INSTALL_PS1.read_text(encoding="utf-8")
        self.assertIn("Resolve-LatestTag", text)
        self.assertIn("refs/tags/", text)
        self.assertIn("refs/heads/main", text)
        self.assertIn("FETCH_HEAD", text)
        self.assertGreaterEqual(text.count("$LASTEXITCODE -ne 0"), 4)
        self.assertIn("has local changes; refusing to overwrite", text)

    def test_install_sh_switches_fresh_tag_to_main_and_back(self) -> None:
        if not (shutil.which("sh") and shutil.which("git")):
            self.skipTest("sh and git are required")
        syntax = subprocess.run(["sh", "-n", str(INSTALL_SH)], capture_output=True, text=True, check=False)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            remote = base / "remote.git"
            work = base / "work"
            install_dir = base / "caliper"
            plugin_dir = base / "plugins"

            def git(*args: str, cwd: Path | None = None) -> str:
                res = subprocess.run(
                    ["git", *args],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                return res.stdout.strip()

            git("init", "--bare", "--initial-branch=main", str(remote))
            git("clone", str(remote), str(work))
            git("config", "user.email", "test@example.com", cwd=work)
            git("config", "user.name", "Test", cwd=work)

            (work / "VERSION").write_text("1.0.0\n", encoding="utf-8")
            git("add", "VERSION", cwd=work)
            git("commit", "-m", "v1.0.0", cwd=work)
            git("tag", "v1.0.0", cwd=work)

            (work / "VERSION").write_text("1.1.0-dev\n", encoding="utf-8")
            git("add", "VERSION", cwd=work)
            git("commit", "-m", "main dev", cwd=work)
            git("push", "origin", "main", "v1.0.0", cwd=work)

            def run_install(ref: str | None = None) -> None:
                env = os.environ.copy()
                env["CALIPER_REPO_URL"] = f"file://{remote}"
                env["CALIPER_DIR"] = str(install_dir)
                env["ANTIGRAVITY_PLUGINS_DIR"] = str(plugin_dir)
                if ref is None:
                    env.pop("CALIPER_REF", None)
                else:
                    env["CALIPER_REF"] = ref
                res = subprocess.run(["sh", str(INSTALL_SH)], env=env, capture_output=True, text=True, check=False)
                self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

            # fresh latest tag -> main -> v1.0.0 -> latest
            run_install()
            self.assertEqual((install_dir / "VERSION").read_text(encoding="utf-8").strip(), "1.0.0")
            run_install("main")
            self.assertEqual((install_dir / "VERSION").read_text(encoding="utf-8").strip(), "1.1.0-dev")
            run_install("v1.0.0")
            self.assertEqual((install_dir / "VERSION").read_text(encoding="utf-8").strip(), "1.0.0")
            run_install()
            self.assertEqual((install_dir / "VERSION").read_text(encoding="utf-8").strip(), "1.0.0")


if __name__ == "__main__":
    unittest.main()
