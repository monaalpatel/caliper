"""Unit tests for the zero-dependency caliper-overwatch pre-push guard."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "caliper-security" / "caliper-overwatch" / "check_prepush.py"


def _git(repo: Path, *args: str) -> None:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr or proc.stdout}")


def _init_repo(repo: Path) -> None:
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test User")
    _git(repo, "config", "user.email", "test@example.com")
    (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "initial")


def _run_overwatch(repo: Path, *args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(repo), *args, "--json"],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
    return proc.returncode, payload


class CheckPrepushTests(unittest.TestCase):
    def test_clean_docs_change_passes_without_test_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "NOTES.md").write_text("Updated documentation.\n", encoding="utf-8")
            code, report = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code, 0)
            self.assertEqual(report["verdict"], "PASS")
            self.assertEqual(report["blocking_count"], 0)
            self.assertEqual(report["notes"], [])

    def test_sensitive_env_file_blocks_push(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / ".env").write_text("SECRET_TOKEN=example\n", encoding="utf-8")
            code, report = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code, 1)
            self.assertEqual(report["verdict"], "BLOCKED")
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("OW-SECRET-FILE", rules)

    def test_conflict_marker_blocks_push(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "app.py").write_text("<<<<<<< HEAD\nx = 1\n=======\nx = 2\n>>>>>>> feat\n", encoding="utf-8")
            code, report = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code, 1)
            self.assertEqual(report["verdict"], "BLOCKED")
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("OW-CONFLICT-MARKER", rules)

    def test_debug_breakpoint_caught_in_strict_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "app.py").write_text("def run():\n    breakpoint()\n", encoding="utf-8")
            code_default, report_default = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code_default, 0)
            self.assertTrue(any(f["rule"] == "OW-DEBUG-BREAKPOINT" for f in report_default["findings"]))
            self.assertTrue(any("no matching test updates" in n for n in report_default["notes"]))

            code_strict, report_strict = _run_overwatch(repo, "--base", "main", "--fail-on", "medium")
            self.assertEqual(code_strict, 1)
            self.assertEqual(report_strict["verdict"], "BLOCKED")

    def test_all_scope_catches_committed_sensitive_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "id_rsa").write_text("placeholder\n", encoding="utf-8")
            _git(repo, "add", "id_rsa")
            _git(repo, "commit", "-m", "oops key")
            code, report = _run_overwatch(repo, "--all")
            self.assertEqual(code, 1)
            self.assertEqual(report["scope"], "all")
            self.assertTrue(any(f["rule"] == "OW-KEY-FILE" for f in report["findings"]))

    def test_go_file_blocks_secrets_and_never_false_passes(self) -> None:
        fake_gh = "gh" + "p_" + ("A1b2C3d4" * 3)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "main.go").write_text(
                "package main\nfunc main() {}\n",
                encoding="utf-8",
            )
            code_clean, report_clean = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code_clean, 2)
            self.assertEqual(report_clean["verdict"], "INCOMPLETE")
            self.assertFalse(report_clean["security_scan_ok"])
            self.assertTrue(any("secrets/credentials/markers only" in n for n in report_clean["notes"]))

            (repo / "main.go").write_text(
                f'package main\nconst token = "{fake_gh}"\n',
                encoding="utf-8",
            )
            code_secret, report_secret = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code_secret, 1)
            self.assertEqual(report_secret["verdict"], "BLOCKED")
            rules = {f["rule"] for f in report_secret["findings"]}
            self.assertIn("SEC002", rules)
            self.assertNotIn("SEC-SCAN", rules)

    def test_binary_python_file_marks_overwatch_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "blob.py").write_bytes(b"\x00binary")
            code, report = _run_overwatch(repo, "--base", "main")
            self.assertEqual(code, 2)
            self.assertEqual(report["verdict"], "INCOMPLETE")
            self.assertFalse(report["security_scan_ok"])
            self.assertTrue(any("did not complete" in n for n in report["notes"]))

    def test_sarif_output_includes_line_and_file_level_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / ".env").write_text("SECRET_TOKEN=example\n", encoding="utf-8")
            (repo / "app.py").write_text("<<<<<<< HEAD\nx = 1\n=======\nx = 2\n>>>>>>> feat\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(repo), "--base", "main", "--sarif"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(proc.returncode, 1)
            sarif = json.loads(proc.stdout)
            self.assertEqual(sarif["version"], "2.1.0")
            run = sarif["runs"][0]
            self.assertEqual(run["tool"]["driver"]["name"], "caliper-overwatch")
            self.assertTrue(run["invocations"][0]["executionSuccessful"])
            by_rule = {r["ruleId"]: r for r in run["results"]}
            self.assertIn("OW-SECRET-FILE", by_rule)
            self.assertNotIn("region", by_rule["OW-SECRET-FILE"]["locations"][0]["physicalLocation"])
            self.assertEqual(
                by_rule["OW-CONFLICT-MARKER"]["locations"][0]["physicalLocation"]["region"]["startLine"],
                1,
            )

    def test_allow_partial_distinguishes_language_gap_from_real_errors(self) -> None:
        fake_gh = "gh" + "p_" + ("K1l2M3n4" * 3)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            (repo / "main.go").write_text("package main\nfunc main() {}\n", encoding="utf-8")

            code_partial, report_partial = _run_overwatch(repo, "--base", "main", "--allow-partial")
            self.assertEqual(code_partial, 0)
            self.assertEqual(report_partial["verdict"], "PARTIAL")
            self.assertTrue(report_partial["partial_coverage"])
            self.assertTrue(report_partial["partial_allowed"])
            self.assertFalse(report_partial["security_scan_ok"])

            sarif_proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(repo), "--base", "main", "--allow-partial", "--sarif"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(sarif_proc.returncode, 0)
            inv = json.loads(sarif_proc.stdout)["runs"][0]["invocations"][0]
            self.assertTrue(inv["executionSuccessful"])
            self.assertEqual(inv["toolExecutionNotifications"][0]["level"], "warning")

            # Binary file still forces INCOMPLETE (exit 2) even with --allow-partial
            (repo / "blob.py").write_bytes(b"\x00binary")
            code_err, report_err = _run_overwatch(repo, "--base", "main", "--allow-partial")
            self.assertEqual(code_err, 2)
            self.assertEqual(report_err["verdict"], "INCOMPLETE")

            # Secret in Go still forces BLOCKED (exit 1) even with --allow-partial
            (repo / "main.go").write_text(f'package main\nconst t = "{fake_gh}"\n', encoding="utf-8")
            code_blk, report_blk = _run_overwatch(repo, "--base", "main", "--allow-partial")
            self.assertEqual(code_blk, 1)
            self.assertEqual(report_blk["verdict"], "BLOCKED")

    def test_invalid_flag_like_base_ref_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_repo(repo)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(repo), "--base=-not-a-ref", "--json"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("Invalid base ref", proc.stderr)


if __name__ == "__main__":
    unittest.main()
