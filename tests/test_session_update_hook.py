"""Offline unit tests for scripts/session_update_hook.py across all 4 hosts."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cu = _load("check_update", ROOT / "scripts" / "check_update.py")
hook = _load("session_update_hook", ROOT / "scripts" / "session_update_hook.py")
upd = _load("caliper_update", ROOT / "scripts" / "update.py")


def _write_plugin(root: Path, version: str) -> None:
    (root / "plugin.json").write_text(
        json.dumps(
            {
                "name": "caliper",
                "version": version,
                "repository": {"type": "git", "url": "https://github.com/monaalpatel/caliper.git"},
            }
        ),
        encoding="utf-8",
    )


def _fetch_version(ver: str):
    def _fetch(_s: str, _c: str, _e: str | None, _t: float):
        body = json.dumps(
            {
                "tag_name": f"v{ver}",
                "html_url": f"https://github.com/monaalpatel/caliper/releases/tag/v{ver}",
            }
        ).encode("utf-8")
        return cu.FetchResponse(status=200, body=body, etag=f'"v{ver}"')

    return _fetch


class SessionUpdateHookTests(unittest.TestCase):
    def test_all_six_host_schemas_when_update_available(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin_data = root / "pdata"
            _write_plugin(root, "2.2.0")

            # Antigravity (protojson + user_markdown)
            ag = json.loads(
                hook.run_hook(
                    host="antigravity",
                    plugin_root=root,
                    env={"PLUGIN_DATA": str(plugin_data)},
                    now_ts=1000.0,
                    fetcher=_fetch_version("2.3.0"),
                )
            )
            step = ag["injectSteps"][0]["systemMessage"]
            self.assertIn("2.2.0 -> 2.3.0", step["systemMessage"])
            self.assertIn("--yes", step["systemMessage"])
            self.assertIn("--snooze --version 2.3.0", step["systemMessage"])
            self.assertIn("v2.3.0", step["metadata"]["user_markdown"])

            # Claude Code & Devin AI (hookSpecificOutput + systemMessage)
            for host in ("claude", "devin"):
                out = json.loads(
                    hook.run_hook(
                        host=host,
                        plugin_root=root,
                        env={"PLUGIN_DATA": str(plugin_data)},
                        now_ts=1001.0,
                        fetcher=_fetch_version("2.3.0"),
                    )
                )
                self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")
                self.assertIn("2.2.0 -> 2.3.0", out["hookSpecificOutput"]["additionalContext"])
                self.assertIn("v2.3.0", out["systemMessage"])

            # VS Code / GitHub Copilot (hookSpecificOutput.additionalContext)
            vsc = json.loads(
                hook.run_hook(
                    host="vscode",
                    plugin_root=root,
                    env={"PLUGIN_DATA": str(plugin_data)},
                    now_ts=1001.5,
                    fetcher=_fetch_version("2.3.0"),
                )
            )
            self.assertEqual(vsc["hookSpecificOutput"]["hookEventName"], "SessionStart")
            self.assertIn("v2.3.0", vsc["hookSpecificOutput"]["additionalContext"])
            self.assertIn("--yes", vsc["hookSpecificOutput"]["additionalContext"])

            # Cursor (additional_context)
            cur = json.loads(
                hook.run_hook(
                    host="cursor",
                    plugin_root=root,
                    env={"PLUGIN_DATA": str(plugin_data)},
                    now_ts=1002.0,
                    fetcher=_fetch_version("2.3.0"),
                )
            )
            self.assertIn("additional_context", cur)
            self.assertIn("v2.3.0", cur["additional_context"])
            self.assertIn("--yes", cur["additional_context"])

            # OpenAI Codex CLI (plain text stdout)
            cdx = hook.run_hook(
                host="codex",
                plugin_root=root,
                env={"PLUGIN_DATA": str(plugin_data)},
                now_ts=1003.0,
                fetcher=_fetch_version("2.3.0"),
            )
            self.assertIn("Caliper v2.3.0 is available", cdx)
            self.assertIn("--yes", cdx)

    def test_quiet_output_for_all_hosts_when_up_to_date_or_opted_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin_data = root / "pdata"
            _write_plugin(root, "2.2.0")

            for host in ("antigravity", "claude", "vscode", "devin", "cursor"):
                self.assertEqual(
                    hook.run_hook(
                        host=host,
                        plugin_root=root,
                        env={"PLUGIN_DATA": str(plugin_data)},
                        now_ts=1000.0,
                        fetcher=_fetch_version("2.2.0"),
                    ),
                    "{}",
                )
            self.assertEqual(
                hook.run_hook(
                    host="codex",
                    plugin_root=root,
                    env={"PLUGIN_DATA": str(plugin_data), "CALIPER_NO_UPDATE_CHECK": "1"},
                    now_ts=1000.0,
                    fetcher=_fetch_version("2.2.0"),
                ),
                "",
            )

    def test_snooze_silences_same_version_but_not_newer_release(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin_data = root / "pdata"
            cache_path = plugin_data / "update-check.json"
            _write_plugin(root, "2.2.0")

            upd.snooze_update(
                plugin_root=root,
                cache_path=cache_path,
                version="2.3.0",
                hours=24,
                now_ts=1000.0,
            )
            quiet = hook.run_hook(
                host="antigravity",
                plugin_root=root,
                env={"PLUGIN_DATA": str(plugin_data)},
                now_ts=2000.0,
                fetcher=_fetch_version("2.3.0"),
            )
            self.assertEqual(quiet, "{}")

            alert = json.loads(
                hook.run_hook(
                    host="antigravity",
                    plugin_root=root,
                    env={"PLUGIN_DATA": str(plugin_data)},
                    now_ts=2000.0 + (25 * 3600.0),
                    fetcher=_fetch_version("2.4.0"),
                )
            )
            self.assertIn("injectSteps", alert)
            self.assertIn("v2.4.0", alert["injectSteps"][0]["systemMessage"]["metadata"]["user_markdown"])

    def test_cli_handles_all_hosts_and_malformed_stdin(self) -> None:
        for host, expected in (
            ("antigravity", "{}"),
            ("claude", "{}"),
            ("vscode", "{}"),
            ("devin", "{}"),
            ("cursor", "{}"),
            ("codex", ""),
        ):
            with self.subTest(host=host):
                proc = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "session_update_hook.py"), "--host", host],
                    input="{not-json",
                    capture_output=True,
                    text=True,
                    env={"PATH": "", "CALIPER_NO_UPDATE_CHECK": "1"},
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(proc.stdout.strip(), expected)


if __name__ == "__main__":
    unittest.main()
