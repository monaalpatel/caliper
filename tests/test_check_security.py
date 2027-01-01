"""Unit tests for skills/caliper-security/caliper-preprod/check_security.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "skills" / "caliper-security" / "caliper-preprod" / "check_security.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class CheckSecurityTests(unittest.TestCase):
    def test_clean_project_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text(
                "import sqlite3\n"
                "def find_user(conn, uid: int):\n"
                "    return conn.execute('SELECT id FROM users WHERE id = ?', (uid,)).fetchone()\n",
                encoding="utf-8",
            )
            (root / "main.rs").write_text(
                "pub fn add(a: i32, b: i32) -> Option<i32> {\n"
                "    a.checked_add(b)\n"
                "}\n",
                encoding="utf-8",
            )
            (root / "Dockerfile").write_text(
                "FROM python:3.12-slim\n"
                "USER appuser\n"
                "CMD [\"python\", \"app.py\"]\n",
                encoding="utf-8",
            )
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["files_scanned"], 3)
            self.assertEqual(payload["summary"], {"critical": 0, "high": 0, "medium": 0})

    def test_reports_exclude_source_text(self) -> None:
        credential = "SYNTHETIC_CALIPER_VALUE_9341"
        marker = "SOURCE_ONLY_MARKER_8163"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "settings.py"
            source.write_text(
                f'api_key = "{credential}"\n'
                f'logger.info("{marker}", requests.get(url, ' + 'verify=' + 'False))\n',
                encoding="utf-8",
            )
            for options in ((), ("--json",)):
                with self.subTest(options=options):
                    proc = _run(str(source), *options)
                    self.assertEqual(proc.returncode, 1)
                    self.assertNotIn(credential, proc.stdout + proc.stderr)
                    self.assertNotIn(marker, proc.stdout + proc.stderr)
            findings = json.loads(proc.stdout)["findings"]
            self.assertEqual({(item["rule_id"], item["line"]) for item in findings}, {("SEC003", 1), ("SEC008", 2)})
            self.assertTrue(all("snippet" not in item for item in findings))

    def test_empty_scan_is_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = _run(str(root))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("RESULT: INCOMPLETE", proc.stdout)

            (root / "notes.txt").write_text("Not source code.", encoding="utf-8")
            (root / "empty.py").touch()
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "INCOMPLETE")
            self.assertEqual(payload["files_scanned"], 0)
            self.assertEqual(payload["skipped"], {"empty_files": 1, "unsupported_files": 1})

    def test_partial_scan_reports_skipped_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('ready')\n", encoding="utf-8")
            (root / "build").mkdir()
            (root / "build" / "generated.py").write_text("print('generated')\n", encoding="utf-8")
            (root / "large.py").write_bytes(b"x" * (2 * 1024 * 1024 + 1))
            (root / "binary.py").write_bytes(b"\x00invalid")
            (root / "encoding.py").write_bytes(b"\xff")
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["files_scanned"], 1)
            self.assertEqual(payload["status"], "INCOMPLETE")
            self.assertEqual(payload["skipped"], {
                "excluded_directories": 1,
                "oversized_files": 1,
                "binary_files": 1,
                "undecodable_files": 1,
            })
            (root / "Dockerfile").write_text("FROM python:3.12-slim\nUSER root\n", encoding="utf-8")
            blocked = _run(str(root), "--json")
            result = json.loads(blocked.stdout)
            self.assertEqual(blocked.returncode, 1)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(result["coverage_incomplete"])

    def test_unreadable_source_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('ready')\n", encoding="utf-8")
            source = root / "unreadable.py"
            source.touch()
            source.chmod(0)
            try:
                if os.access(source, os.R_OK):
                    self.skipTest("Runner can read files without read permissions")
                proc = _run(str(root), "--json")
                payload = json.loads(proc.stdout)
                self.assertEqual(proc.returncode, 2)
                self.assertEqual(payload["status"], "INCOMPLETE")
                self.assertEqual(payload["files_scanned"], 1)
                self.assertEqual(payload["skipped"], {"unreadable_files": 1})
            finally:
                source.chmod(0o600)

    def test_python_critical_and_high_rules(self) -> None:
        fake_gh = "gh" + "p_" + ("A1b2C3d4" * 3)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "vuln.py").write_text(
                f'token = "{fake_gh}"\n'
                'password = "Sup3rS3cretValue!"\n'
                'conn.' + 'execute(f"SELECT * FROM users WHERE name = \'{name}\'")\n'
                'subprocess.' + 'run(cmd, shell=True)\n'
                'pickle.' + 'loads(data)\n'
                'requests.get(url, ' + 'verify=' + 'False)\n'
                'digest = hashlib.' + 'md5(b\'abc\').hexdigest()\n'
                'cfg = yaml.' + 'load(raw)\n',
                encoding="utf-8",
            )
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            ids = {f["rule_id"] for f in payload["findings"]}
            for expected in ("SEC002", "SEC003", "SEC004", "SEC005", "SEC006", "SEC008", "SEC101", "SEC102"):
                self.assertIn(expected, ids)

    def test_js_xss_and_cors_wildcard_with_credentials(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "view.tsx").write_text(
                "export const Bad = ({ html }: { html: string }) => (\n"
                "  <div dangerouslySetInnerHTML={{ __html: html }} />\n"
                ");\n",
                encoding="utf-8",
            )
            (root / "server.py").write_text(
                'app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)\n',
                encoding="utf-8",
            )
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 1)
            ids = {f["rule_id"] for f in json.loads(proc.stdout)["findings"]}
            self.assertIn("SEC007", ids)
            self.assertIn("SEC103", ids)

    def test_rust_unsafe_and_unwrap_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "lib.rs").write_text(
                "pub fn bad(ptr: *const u8) -> u8 {\n"
                "    unsafe { *ptr }\n"
                "}\n"
                "pub fn good(ptr: *const u8) -> u8 {\n"
                "    // SAFETY: caller guarantees ptr is valid and aligned.\n"
                "    unsafe { *ptr }\n"
                "}\n"
                "pub fn risky(v: Option<u8>) -> u8 {\n"
                "    v.unwrap()\n"
                "}\n"
                "#[cfg(test)]\n"
                "mod tests {\n"
                "    #[test]\n"
                "    fn ok() { Some(1).unwrap(); }\n"
                "}\n",
                encoding="utf-8",
            )
            proc = _run(str(root), "--json", "--fail-on", "medium")
            self.assertEqual(proc.returncode, 1)
            findings = json.loads(proc.stdout)["findings"]
            unsafe_lines = [f["line"] for f in findings if f["rule_id"] == "SEC104"]
            unwrap_lines = [f["line"] for f in findings if f["rule_id"] == "CODE201"]
            self.assertEqual(unsafe_lines, [2])
            self.assertEqual(unwrap_lines, [9])

    def test_env_gitignore_and_dockerfile_user(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("DEBUG=false\n", encoding="utf-8")
            (root / "Dockerfile").write_text("FROM python:3.12-slim\nCMD [\"python\"]\n", encoding="utf-8")
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 1)
            ids = {f["rule_id"] for f in json.loads(proc.stdout)["findings"]}
            self.assertIn("SEC105", ids)
            self.assertIn("DEP101", ids)

            (root / ".gitignore").write_text(".env\n", encoding="utf-8")
            (root / "Dockerfile").write_text("FROM python:3.12-slim\nUSER nonroot\n", encoding="utf-8")
            proc2 = _run(str(root), "--json")
            self.assertEqual(proc2.returncode, 0)

    def test_fail_on_threshold_and_inline_ignore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "svc.py").write_text(
                "API = 'http://api.internal.example/v1'\n"
                "ignored = hashlib.md5(b'x')  # caliper-ignore: SEC101\n",
                encoding="utf-8",
            )
            # Medium only should pass default --fail-on high
            self.assertEqual(_run(str(root)).returncode, 0)
            # Strict --fail-on medium catches SEC202
            proc = _run(str(root), "--json", "--fail-on", "medium")
            self.assertEqual(proc.returncode, 1)
            ids = {f["rule_id"] for f in json.loads(proc.stdout)["findings"]}
            self.assertEqual(ids, {"SEC202"})

    def test_extended_api_jwt_xxe_k8s_and_rust_shell_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "auth.py").write_text(
                'payload = jwt.decode(tok, options={"verify_' + 'signature": False})\n'
                'tree = ET.' + 'fromstring(raw_xml)\n',
                encoding="utf-8",
            )
            (root / "handler.ts").write_text(
                'el.' + 'insertAdjacentHTML("beforeend", html);\n'
                'window.' + 'addEventListener("message", (e) => console.log(e.data));\n',
                encoding="utf-8",
            )
            (root / "exec.rs").write_text(
                'pub fn run() { let _ = std::process::Command::' + 'new("sh").arg("-c").arg("id"); }\n',
                encoding="utf-8",
            )
            (root / "pod.yaml").write_text(
                "securityContext:\n"
                "  privileged: true\n",
                encoding="utf-8",
            )
            proc = _run(str(root), "--json", "--fail-on", "medium")
            self.assertEqual(proc.returncode, 1)
            ids = {f["rule_id"] for f in json.loads(proc.stdout)["findings"]}
            for expected in ("SEC009", "SEC010", "SEC106", "SEC107", "SEC108", "SEC203"):
                self.assertIn(expected, ids)

    def test_generic_only_go_file_scans_secrets_and_reports_incomplete(self) -> None:
        fake_gh = "gh" + "p_" + ("X1y2Z3w4" * 3)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.go").write_text(
                "package main\n"
                "// TODO: check comment ignored for secrets\n"
                "func main() {}\n",
                encoding="utf-8",
            )
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "INCOMPLETE")
            self.assertTrue(payload["coverage_incomplete"])
            self.assertEqual(payload["files_scanned"], 1)
            self.assertEqual(payload["skipped"]["generic_only_files"], 1)

            human = _run(str(root))
            self.assertEqual(human.returncode, 2)
            self.assertIn("Partial coverage:", human.stdout)

            (root / "main.go").write_text(
                f'package main\nconst token = "{fake_gh}"\n',
                encoding="utf-8",
            )
            blocked = _run(str(root), "--json")
            self.assertEqual(blocked.returncode, 1)
            b_payload = json.loads(blocked.stdout)
            self.assertEqual(b_payload["status"], "BLOCKED")
            self.assertTrue(b_payload["coverage_incomplete"])
            self.assertIn("SEC002", {f["rule_id"] for f in b_payload["findings"]})

    def test_sarif_output_is_valid_and_omits_source_text(self) -> None:
        secret = "SYNTHETIC_SARIF_SECRET_4821"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "cfg.py"
            source.write_text(f'api_key = "{secret}"\n', encoding="utf-8")
            proc = _run(str(source), "--sarif")
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn(secret, proc.stdout + proc.stderr)
            sarif = json.loads(proc.stdout)
            self.assertEqual(sarif["version"], "2.1.0")
            run = sarif["runs"][0]
            self.assertEqual(run["tool"]["driver"]["name"], "caliper-security")
            self.assertTrue(run["invocations"][0]["executionSuccessful"])
            self.assertEqual(run["invocations"][0]["toolExecutionNotifications"], [])
            self.assertEqual(run["results"][0]["ruleId"], "SEC003")
            self.assertEqual(run["results"][0]["level"], "error")
            self.assertEqual(run["results"][0]["locations"][0]["physicalLocation"]["region"]["startLine"], 1)

    def test_allow_partial_and_sarif_notifications(self) -> None:
        fake_gh = "gh" + "p_" + ("P1q2R3s4" * 3)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.go").write_text("package main\nfunc main() {}\n", encoding="utf-8")

            # Clean Go with --allow-partial exits 0 with PARTIAL (never PASS)
            proc = _run(str(root), "--allow-partial", "--json")
            self.assertEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "PARTIAL")
            self.assertTrue(payload["coverage_incomplete"])
            self.assertTrue(payload["partial_allowed"])

            # SARIF records warning notification even with zero results
            sarif_proc = _run(str(root), "--allow-partial", "--sarif")
            self.assertEqual(sarif_proc.returncode, 0)
            inv = json.loads(sarif_proc.stdout)["runs"][0]["invocations"][0]
            self.assertTrue(inv["executionSuccessful"])
            self.assertEqual(inv["toolExecutionNotifications"][0]["level"], "warning")
            self.assertIn("Partial coverage", inv["toolExecutionNotifications"][0]["message"]["text"])

            # Real scan error still fails with INCOMPLETE (exit 2) and executionSuccessful=False
            (root / "bad.py").write_bytes(b"\x00binary")
            err_proc = _run(str(root), "--allow-partial", "--json")
            self.assertEqual(err_proc.returncode, 2)
            self.assertEqual(json.loads(err_proc.stdout)["status"], "INCOMPLETE")
            err_sarif = json.loads(_run(str(root), "--allow-partial", "--sarif").stdout)["runs"][0]["invocations"][0]
            self.assertFalse(err_sarif["executionSuccessful"])
            self.assertTrue(any(n["level"] == "error" for n in err_sarif["toolExecutionNotifications"]))

            # Secret in Go still blocks even with --allow-partial
            (root / "main.go").write_text(f'package main\nconst t = "{fake_gh}"\n', encoding="utf-8")
            blk = _run(str(root), "--allow-partial", "--json")
            self.assertEqual(blk.returncode, 1)
            self.assertEqual(json.loads(blk.stdout)["status"], "BLOCKED")

    def test_db_url_credentials_and_node_child_process_exec(self) -> None:
        fake_pwd = "S3cr3tDbPass99"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "db.go").write_text(
                f'package main\nconst dsn = "postgres://admin:{fake_pwd}@db.internal:5432/app"\n'
                'const safe = "postgres://user:example@localhost:5432/app"\n'
                'const env = "redis://:${REDIS_PASSWORD}@localhost:6379"\n',
                encoding="utf-8",
            )
            (root / "run.js").write_text(
                "import { execSync } from 'node:child_process';\n"
                "export function run(cmd) { return execSync(cmd); }\n"
                "export function parse(re, s) { return re.exec(s); }\n",
                encoding="utf-8",
            )
            (root / "direct.ts").write_text(
                "const out = child_process.exec(userCmd);\n",
                encoding="utf-8",
            )
            proc = _run(str(root), "--json")
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn(fake_pwd, proc.stdout + proc.stderr)
            findings = json.loads(proc.stdout)["findings"]
            db_hits = [(f["file"], f["line"], f["rule_id"]) for f in findings if f["rule_id"] == "SEC011"]
            self.assertEqual(db_hits, [("db.go", 2, "SEC011")])
            exec_hits = {(f["file"], f["line"]) for f in findings if f["rule_id"] == "SEC005"}
            self.assertEqual(exec_hits, {("run.js", 2), ("direct.ts", 1)})

    def test_missing_path_exits_2(self) -> None:
        proc = _run("/nonexistent/caliper/target/path")
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
