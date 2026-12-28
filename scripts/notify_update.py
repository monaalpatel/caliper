#!/usr/bin/env python3
"""Universal cross-OS daily + login/boot update notifier for Caliper.

Works independently of any IDE or editor (Linux cron, macOS launchd, Windows
Task Scheduler). Zero dependencies.

Modes:
    python3 scripts/notify_update.py                         # Check & notify (or Yes/No if --interactive)
    python3 scripts/notify_update.py --interactive           # Desktop Yes/No prompt -> safe update or 24h snooze
    python3 scripts/notify_update.py --auto-update           # Safe --ff-only update + notify
    python3 scripts/notify_update.py --install-schedule      # Daily 10:00 + on login/boot (add --interactive or --auto-update)
    python3 scripts/notify_update.py --uninstall-schedule    # Remove scheduled jobs
    python3 scripts/notify_update.py --status                # Show schedule status
    python3 scripts/notify_update.py --dry-run               # Preview without side effects
"""
from __future__ import annotations

import argparse
import os
import plistlib
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import check_update as cu  # noqa: E402
import session_update_hook as suh  # noqa: E402
import update as upd  # noqa: E402

CRON_MARKER = "# caliper-update-notifier"
LAUNCHD_LABEL = "io.caliper.update-notifier"
WINDOWS_TASK_NAME = "CaliperUpdateNotifier"
WINDOWS_LOGIN_TASK_NAME = "CaliperUpdateNotifierLogin"
DEFAULT_HOUR = 10
DEFAULT_MINUTE = 0


def _launchd_plist_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"


def send_notification(
    title: str,
    body: str,
    *,
    platform_name: str | None = None,
    which_fn: Callable[[str], str | None] = shutil.which,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> bool:
    """Send an injection-safe read-only desktop notification. Return True if sent."""
    plat = sys.platform if platform_name is None else platform_name
    if plat.startswith("linux"):
        if not which_fn("notify-send"):
            return False
        proc = runner(
            ["notify-send", title, body],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode == 0
    if plat == "darwin":
        if not which_fn("osascript"):
            return False
        script = (
            "on run argv\n"
            "  display notification (item 2 of argv) with title (item 1 of argv)\n"
            "end run"
        )
        proc = runner(
            ["osascript", "-e", script, title, body],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode == 0
    if plat == "win32":
        pwsh = which_fn("pwsh") or which_fn("powershell")
        if not pwsh:
            return False
        ps_script = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$n = New-Object System.Windows.Forms.NotifyIcon; "
            "$n.Icon = [System.Drawing.SystemIcons]::Information; "
            "$n.BalloonTipTitle = $env:CALIPER_NOTIFY_TITLE; "
            "$n.BalloonTipText = $env:CALIPER_NOTIFY_BODY; "
            "$n.Visible = $true; $n.ShowBalloonTip(7000); "
            "Start-Sleep -Seconds 1; $n.Dispose()"
        )
        env = {**os.environ, "CALIPER_NOTIFY_TITLE": title, "CALIPER_NOTIFY_BODY": body}
        proc = runner(
            [pwsh, "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        return proc.returncode == 0
    return False


def prompt_yes_no(
    title: str,
    body: str,
    *,
    platform_name: str | None = None,
    which_fn: Callable[[str], str | None] = shutil.which,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> str | None:
    """Show a native clickable Yes/No prompt. Return 'yes', 'no', or None if unavailable."""
    plat = sys.platform if platform_name is None else platform_name

    if plat.startswith("linux"):
        if which_fn("notify-send"):
            help_proc = runner(["notify-send", "--help"], capture_output=True, text=True, check=False)
            if help_proc.returncode == 0 and "--action" in (help_proc.stdout + help_proc.stderr):
                proc = runner(
                    [
                        "notify-send",
                        "--wait",
                        "--action=yes=Update Now",
                        "--action=no=Skip 24h",
                        title,
                        body,
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                choice = proc.stdout.strip().lower()
                if choice in {"yes", "no"}:
                    return choice
                # Closed/expired without choosing -> snooze not triggered unless explicit 'no'
                return "dismissed"
        if which_fn("zenity"):
            proc = runner(
                [
                    "zenity",
                    "--question",
                    f"--title={title}",
                    f"--text={body}",
                    "--ok-label=Update Now",
                    "--cancel-label=Skip 24h",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0:
                return "yes"
            if proc.returncode == 1:
                return "no"
            return "dismissed"
        return None

    if plat == "darwin":
        if not which_fn("osascript"):
            return None
        script = (
            "on run argv\n"
            "  set r to display dialog (item 2 of argv) with title (item 1 of argv) "
            "buttons {\"Skip 24h\", \"Update Now\"} default button \"Update Now\"\n"
            "  return button returned of r\n"
            "end run"
        )
        proc = runner(
            ["osascript", "-e", script, title, body],
            capture_output=True,
            text=True,
            check=False,
        )
        out = proc.stdout.strip()
        if out == "Update Now":
            return "yes"
        if out == "Skip 24h":
            return "no"
        return "dismissed"

    if plat == "win32":
        pwsh = which_fn("pwsh") or which_fn("powershell")
        if not pwsh:
            return None
        ps_script = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$r = [System.Windows.Forms.MessageBox]::Show("
            "$env:CALIPER_NOTIFY_BODY, $env:CALIPER_NOTIFY_TITLE, "
            "[System.Windows.Forms.MessageBoxButtons]::YesNo, "
            "[System.Windows.Forms.MessageBoxIcon]::Information); "
            "if ($r -eq 'Yes') { Write-Output 'yes' } else { Write-Output 'no' }"
        )
        env = {**os.environ, "CALIPER_NOTIFY_TITLE": title, "CALIPER_NOTIFY_BODY": body}
        proc = runner(
            [pwsh, "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        choice = proc.stdout.strip().lower()
        return choice if choice in {"yes", "no"} else "dismissed"

    return None


def _validate_time(hour: int, minute: int) -> None:
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(f"Invalid schedule time {hour:02d}:{minute:02d} (expected 00..23:00..59)")


def _mode_flags(auto_update: bool, interactive: bool) -> str:
    if auto_update:
        return " --auto-update"
    if interactive:
        return " --interactive"
    return ""


def build_cron_lines(
    python_exe: str,
    script_path: Path,
    hour: int,
    minute: int,
    auto_update: bool,
    interactive: bool = False,
    on_login: bool = True,
) -> list[str]:
    _validate_time(hour, minute)
    cmd = f"{shlex.quote(python_exe)} {shlex.quote(str(script_path))}{_mode_flags(auto_update, interactive)}"
    lines = [f"{minute} {hour} * * * {cmd} {CRON_MARKER}"]
    if on_login:
        lines.append(f"@reboot sleep 20 && {cmd} {CRON_MARKER}")
    return lines


def update_crontab_text(existing: str, new_lines: list[str] | None) -> str:
    lines = [ln for ln in existing.splitlines() if CRON_MARKER not in ln]
    if new_lines:
        lines.extend(new_lines)
    return ("\n".join(lines).strip() + "\n") if lines else ""


def build_launchd_plist(
    python_exe: str,
    script_path: Path,
    hour: int,
    minute: int,
    auto_update: bool,
    interactive: bool = False,
    on_login: bool = True,
) -> bytes:
    _validate_time(hour, minute)
    args = [python_exe, str(script_path)]
    if auto_update:
        args.append("--auto-update")
    elif interactive:
        args.append("--interactive")
    payload = {
        "Label": LAUNCHD_LABEL,
        "ProgramArguments": args,
        "StartCalendarInterval": {"Hour": hour, "Minute": minute},
        "RunAtLoad": on_login,
        "StandardOutPath": str(Path.home() / "Library" / "Logs" / "caliper-update.log"),
        "StandardErrorPath": str(Path.home() / "Library" / "Logs" / "caliper-update.err"),
    }
    return plistlib.dumps(payload)


def install_schedule(
    *,
    hour: int = DEFAULT_HOUR,
    minute: int = DEFAULT_MINUTE,
    auto_update: bool = False,
    interactive: bool = False,
    on_login: bool = True,
    dry_run: bool = False,
    python_exe: str = sys.executable,
    script_path: Path = Path(__file__).resolve(),
    platform_name: str | None = None,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> str:
    _validate_time(hour, minute)
    if auto_update and interactive:
        raise ValueError("Choose either --auto-update or --interactive, not both.")
    plat = sys.platform if platform_name is None else platform_name
    mode_label = "auto-update" if auto_update else ("interactive Yes/No" if interactive else "notify-only")
    cadence = f"daily at {hour:02d}:{minute:02d}" + (" + on login/boot" if on_login else "")

    if plat.startswith("linux"):
        new_lines = build_cron_lines(python_exe, script_path, hour, minute, auto_update, interactive, on_login)
        if dry_run:
            return "Would install crontab entries:\n" + "\n".join(new_lines)
        current = runner(["crontab", "-l"], capture_output=True, text=True, check=False)
        existing = current.stdout if current.returncode == 0 else ""
        updated = update_crontab_text(existing, new_lines)
        proc = runner(["crontab", "-"], input=updated, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"crontab install failed: {(proc.stderr or proc.stdout).strip()}")
        return f"Installed cron schedule: {cadence} ({mode_label})."

    if plat == "darwin":
        plist_bytes = build_launchd_plist(python_exe, script_path, hour, minute, auto_update, interactive, on_login)
        plist_path = _launchd_plist_path()
        if dry_run:
            return f"Would write {plist_path} (RunAtLoad={on_login}) and run launchctl load."
        plist_path.parent.mkdir(parents=True, exist_ok=True)
        plist_path.write_bytes(plist_bytes)
        runner(["launchctl", "unload", str(plist_path)], capture_output=True, text=True, check=False)
        proc = runner(["launchctl", "load", str(plist_path)], capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"launchctl load failed: {(proc.stderr or proc.stdout).strip()}")
        return f"Installed launchd schedule: {cadence} ({mode_label})."

    if plat == "win32":
        task_cmd = f'"{python_exe}" "{script_path}"{_mode_flags(auto_update, interactive)}'
        cmds = [
            [
                "schtasks", "/Create", "/F",
                "/SC", "DAILY",
                "/TN", WINDOWS_TASK_NAME,
                "/TR", task_cmd,
                "/ST", f"{hour:02d}:{minute:02d}",
            ]
        ]
        if on_login:
            cmds.append(
                [
                    "schtasks", "/Create", "/F",
                    "/SC", "ONLOGON",
                    "/TN", WINDOWS_LOGIN_TASK_NAME,
                    "/TR", task_cmd,
                ]
            )
        if dry_run:
            return "Would run:\n" + "\n".join(" ".join(c) for c in cmds)
        for cmd in cmds:
            proc = runner(cmd, capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"schtasks create failed: {(proc.stderr or proc.stdout).strip()}")
        return f"Installed Task Scheduler: {cadence} ({mode_label})."

    raise RuntimeError(f"Unsupported platform for scheduling: {plat}")


def uninstall_schedule(
    *,
    dry_run: bool = False,
    platform_name: str | None = None,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> str:
    plat = sys.platform if platform_name is None else platform_name

    if plat.startswith("linux"):
        current = runner(["crontab", "-l"], capture_output=True, text=True, check=False)
        if current.returncode != 0 or CRON_MARKER not in current.stdout:
            return "No Caliper cron jobs installed."
        if dry_run:
            return "Would remove Caliper crontab entries."
        updated = update_crontab_text(current.stdout, None)
        if updated:
            proc = runner(["crontab", "-"], input=updated, capture_output=True, text=True, check=False)
        else:
            proc = runner(["crontab", "-r"], capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"crontab remove failed: {(proc.stderr or proc.stdout).strip()}")
        return "Removed Caliper cron jobs."

    if plat == "darwin":
        plist_path = _launchd_plist_path()
        if not plist_path.exists():
            return "No Caliper launchd job installed."
        if dry_run:
            return f"Would unload and delete {plist_path}."
        runner(["launchctl", "unload", str(plist_path)], capture_output=True, text=True, check=False)
        plist_path.unlink(missing_ok=True)
        return "Removed Caliper launchd job."

    if plat == "win32":
        if dry_run:
            return f"Would delete scheduled tasks {WINDOWS_TASK_NAME} and {WINDOWS_LOGIN_TASK_NAME}."
        removed = 0
        for name in (WINDOWS_TASK_NAME, WINDOWS_LOGIN_TASK_NAME):
            proc = runner(["schtasks", "/Delete", "/F", "/TN", name], capture_output=True, text=True, check=False)
            if proc.returncode == 0:
                removed += 1
        return "Removed Caliper scheduled tasks." if removed else "No Caliper scheduled tasks installed."

    raise RuntimeError(f"Unsupported platform for scheduling: {plat}")


def schedule_status(
    *,
    platform_name: str | None = None,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> str:
    plat = sys.platform if platform_name is None else platform_name
    if plat.startswith("linux"):
        current = runner(["crontab", "-l"], capture_output=True, text=True, check=False)
        if current.returncode == 0:
            matches = [ln for ln in current.stdout.splitlines() if CRON_MARKER in ln]
            if matches:
                return "Installed:\n" + "\n".join(matches)
        return "Not installed."
    if plat == "darwin":
        plist_path = _launchd_plist_path()
        return f"Installed: {plist_path}" if plist_path.exists() else "Not installed."
    if plat == "win32":
        found = []
        for name in (WINDOWS_TASK_NAME, WINDOWS_LOGIN_TASK_NAME):
            proc = runner(["schtasks", "/Query", "/TN", name], capture_output=True, text=True, check=False)
            if proc.returncode == 0:
                found.append(name)
        return f"Installed: {', '.join(found)}" if found else "Not installed."
    return f"Unsupported platform: {plat}"


def run_check_and_notify(
    *,
    plugin_root: Path = ROOT,
    auto_update: bool = False,
    interactive: bool = False,
    dry_run: bool = False,
    force: bool = False,
    env: dict[str, str] | os._Environ[str] | None = None,
    now_ts: float | None = None,
    fetcher: Callable[[str, str, str | None, float], cu.FetchResponse] = cu.github_fetch,
    notifier: Callable[[str, str], bool] = send_notification,
    prompter: Callable[[str, str], str | None] = prompt_yes_no,
    updater: Callable[..., upd.UpdateActionResult] = upd.apply_update,
) -> str:
    env_map = os.environ if env is None else env
    ts = time.time() if now_ts is None else now_ts
    cache_path = suh.resolve_cache_path(env_map)

    result = cu.check_for_update(
        plugin_json=plugin_root / "plugin.json",
        cache_path=cache_path,
        env=env_map,
        force=force,
        now_ts=ts,
        fetcher=fetcher,
    )
    if not result.update_available or not result.latest_version:
        return f"No update ({result.status})."
    if not force and suh.is_snoozed(cache_path, result.latest_version, ts):
        return f"Snoozed for v{result.latest_version}."

    def _run_update() -> str:
        res = updater(plugin_root=plugin_root, cache_path=cache_path, yes=True, env=env_map, now_ts=ts)
        if res.status == "updated":
            title = f"Caliper updated to v{res.new_version}"
            body = f"Updated from v{res.previous_version} to v{res.new_version}."
            notifier(title, body)
            return body
        title = f"Caliper v{result.latest_version} available"
        body = f"Update skipped: {res.message}"
        notifier(title, body)
        return body

    if auto_update and not dry_run:
        return _run_update()

    title = f"Caliper v{result.latest_version} available"
    if interactive:
        body = f"Installed: v{result.current_version}. Update to v{result.latest_version} now?"
        if dry_run:
            return f"Would prompt Yes/No: {title} — {body}"
        choice = prompter(title, body)
        if choice == "yes":
            return _run_update()
        if choice == "no":
            upd.snooze_update(
                plugin_root=plugin_root,
                cache_path=cache_path,
                version=result.latest_version,
                now_ts=ts,
            )
            return f"Snoozed v{result.latest_version} for 24h."
        if choice == "dismissed":
            return f"Prompt dismissed for v{result.latest_version}."
        # Fallback if no interactive dialog tool is available

    body = (
        f"Installed: v{result.current_version}. "
        f"Update: python3 {plugin_root / 'scripts' / 'update.py'} --yes"
    )
    if dry_run:
        return f"Would notify: {title} — {body}"
    sent = notifier(title, body)
    return f"{title} — {body}" if sent else f"{title} — {body} (desktop notifier unavailable)"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Universal OS daily + login update notifier for Caliper.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--install-schedule", action="store_true", help="Install daily + login/boot check")
    action.add_argument("--uninstall-schedule", action="store_true", help="Remove scheduled jobs")
    action.add_argument("--status", action="store_true", help="Show scheduled job status")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--interactive",
        action="store_true",
        help="Show clickable Yes/No desktop prompt (falls back to notify-only)",
    )
    mode.add_argument(
        "--auto-update",
        action="store_true",
        help="Opt-in safe --ff-only update (clean main checkout only) before notifying",
    )
    parser.add_argument("--no-on-login", action="store_true", help="Daily schedule only (skip boot/login trigger)")
    parser.add_argument("--hour", type=int, default=DEFAULT_HOUR, help="Schedule hour 0..23 (default 10)")
    parser.add_argument("--minute", type=int, default=DEFAULT_MINUTE, help="Schedule minute 0..59 (default 0)")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache/snooze/opt-outs")
    parser.add_argument("--dry-run", action="store_true", help="Preview without side effects")
    args = parser.parse_args(argv)

    try:
        if args.install_schedule:
            print(
                install_schedule(
                    hour=args.hour,
                    minute=args.minute,
                    auto_update=args.auto_update,
                    interactive=args.interactive,
                    on_login=not args.no_on_login,
                    dry_run=args.dry_run,
                )
            )
        elif args.uninstall_schedule:
            print(uninstall_schedule(dry_run=args.dry_run))
        elif args.status:
            print(schedule_status())
        else:
            print(
                run_check_and_notify(
                    auto_update=args.auto_update,
                    interactive=args.interactive,
                    dry_run=args.dry_run,
                    force=args.force,
                )
            )
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
