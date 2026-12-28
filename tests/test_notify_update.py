"""Offline unit tests for scripts/notify_update.py."""
from __future__ import annotations

import importlib.util
import json
import plistlib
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
suh = _load("session_update_hook", ROOT / "scripts" / "session_update_hook.py")
upd = _load("caliper_update", ROOT / "scripts" / "update.py")
nu = _load("notify_update", ROOT / "scripts" / "notify_update.py")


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


def _fetch_ver(ver: str):
    def _f(_s: str, _c: str, _e: str | None, _t: float):
        body = json.dumps(
            {
                "tag_name": f"v{ver}",
                "html_url": f"https://github.com/monaalpatel/caliper/releases/tag/v{ver}",
            }
        ).encode("utf-8")
        return cu.FetchResponse(status=200, body=body)

    return _f


class NotifyUpdateTests(unittest.TestCase):
    def test_crontab_merge_includes_daily_and_reboot_and_preserves_jobs(self) -> None:
        existing = "0 9 * * * /usr/bin/backup.sh\n30 8 * * * python3 old.py # caliper-update-notifier\n"
        new_lines = nu.build_cron_lines(
            "/usr/bin/python3",
            Path("/opt/caliper/scripts/notify_update.py"),
            10,
            15,
            False,
            interactive=True,
            on_login=True,
        )
        self.assertEqual(len(new_lines), 2)
        self.assertIn("15 10 * * *", new_lines[0])
        self.assertIn("--interactive", new_lines[0])
        self.assertIn("@reboot", new_lines[1])

        merged = nu.update_crontab_text(existing, new_lines)
        self.assertIn("/usr/bin/backup.sh", merged)
        self.assertNotIn("old.py", merged)
        self.assertEqual(merged.count(nu.CRON_MARKER), 2)

        removed = nu.update_crontab_text(merged, None)
        self.assertIn("/usr/bin/backup.sh", removed)
        self.assertNotIn(nu.CRON_MARKER, removed)

    def test_invalid_schedule_time_rejected(self) -> None:
        with self.assertRaises(ValueError):
            nu.build_cron_lines("/usr/bin/python3", Path("/tmp/a.py"), 24, 0, False)
        with self.assertRaises(ValueError):
            nu.build_cron_lines("/usr/bin/python3", Path("/tmp/a.py"), 10, 60, False)

    def test_notify_and_yes_no_prompt_use_arg_lists(self) -> None:
        seen: list[list[str]] = []

        def fake_run(cmd, **_kwargs):
            seen.append(list(cmd))
            if "--help" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "--action=KEY=TEXT", "")
            if "--action=yes=Update Now" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "yes\n", "")
            return subprocess.CompletedProcess(cmd, 0, "Skip 24h\n", "")

        ok_linux = nu.send_notification(
            "Title $(id)",
            "Body `whoami`",
            platform_name="linux",
            which_fn=lambda _n: "/usr/bin/notify-send",
            runner=fake_run,
        )
        self.assertTrue(ok_linux)
        self.assertEqual(seen[0], ["notify-send", "Title $(id)", "Body `whoami`"])

        choice_linux = nu.prompt_yes_no(
            "Update?",
            "v2.3.0",
            platform_name="linux",
            which_fn=lambda _n: "/usr/bin/notify-send",
            runner=fake_run,
        )
        self.assertEqual(choice_linux, "yes")

        choice_mac = nu.prompt_yes_no(
            "Update?",
            "v2.3.0",
            platform_name="darwin",
            which_fn=lambda _n: "/usr/bin/osascript",
            runner=fake_run,
        )
        self.assertEqual(choice_mac, "no")

    def test_interactive_yes_updates_no_snoozes_and_fallback_notifies(self) -> None:
        sent: list[tuple[str, str]] = []
        updated_calls = 0

        def fake_notify(title: str, body: str) -> bool:
            sent.append((title, body))
            return True

        def fake_updater(**_kwargs):
            nonlocal updated_calls
            updated_calls += 1
            return upd.UpdateActionResult("updated", "2.2.0", "2.3.0", "Updated.")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_plugin(root, "2.2.0")
            env = {"PLUGIN_DATA": str(root / "pdata")}

            # Interactive 'yes' runs updater & sends updated confirmation
            res_yes = nu.run_check_and_notify(
                plugin_root=root,
                interactive=True,
                env=env,
                now_ts=100.0,
                fetcher=_fetch_ver("2.3.0"),
                prompter=lambda _t, _b: "yes",
                notifier=fake_notify,
                updater=fake_updater,
            )
            self.assertEqual(updated_calls, 1)
            self.assertIn("2.3.0", res_yes)
            self.assertIn("updated to v2.3.0", sent[-1][0])

            # Interactive 'no' snoozes for 24h without updating
            res_no = nu.run_check_and_notify(
                plugin_root=root,
                interactive=True,
                env=env,
                now_ts=200.0,
                fetcher=_fetch_ver("2.3.0"),
                prompter=lambda _t, _b: "no",
                notifier=fake_notify,
                updater=fake_updater,
            )
            self.assertEqual(updated_calls, 1)
            self.assertIn("Snoozed v2.3.0", res_no)
            self.assertTrue(suh.is_snoozed(root / "pdata" / "update-check.json", "2.3.0", 300.0))

            # Unavailable prompt falls back cleanly to read-only notification
            nu.run_check_and_notify(
                plugin_root=root,
                interactive=True,
                force=True,
                env=env,
                now_ts=400.0,
                fetcher=_fetch_ver("2.3.0"),
                prompter=lambda _t, _b: None,
                notifier=fake_notify,
                updater=fake_updater,
            )
            self.assertIn("v2.3.0 available", sent[-1][0])

    def test_launchd_and_windows_include_login_triggers(self) -> None:
        raw_plist = nu.build_launchd_plist(
            "/usr/bin/python3",
            Path("/opt/caliper/scripts/notify_update.py"),
            9,
            30,
            False,
            interactive=True,
            on_login=True,
        )
        plist = plistlib.loads(raw_plist)
        self.assertTrue(plist["RunAtLoad"])
        self.assertIn("--interactive", plist["ProgramArguments"])

        win = nu.install_schedule(
            hour=9, minute=30, interactive=True, on_login=True, dry_run=True, platform_name="win32"
        )
        self.assertIn("DAILY", win)
        self.assertIn("ONLOGON", win)
        self.assertIn("--interactive", win)


if __name__ == "__main__":
    unittest.main()
