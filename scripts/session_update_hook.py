#!/usr/bin/env python3
"""Multi-host SessionStart update-notification hook for Caliper.

One shared engine backing 4 agent hosts with each host's exact output schema:
  - antigravity (default): protojson injectSteps + metadata.user_markdown
  - claude / devin:        hookSpecificOutput.additionalContext + systemMessage
  - vscode:                hookSpecificOutput.additionalContext (Copilot / VS Code)
  - cursor:                {"additional_context": "..."}
  - codex:                 plain-text prompt on stdout (empty when quiet)

Checks at most once per 24 hours via scripts/check_update.py. Never modifies
files, never auto-updates, and always fails open (exit 0).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import check_update as cu  # noqa: E402

SUPPORTED_HOSTS = ("antigravity", "claude", "vscode", "devin", "cursor", "codex")


def resolve_cache_path(env: dict[str, str] | os._Environ[str]) -> Path:
    plugin_data = env.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        return Path(plugin_data) / "update-check.json"
    return cu.default_cache_path()


def is_snoozed(
    cache_path: Path,
    latest_version: str,
    now_ts: float,
) -> bool:
    cached = cu._read_cache(cache_path)
    if not cached:
        return False
    snoozed_until = cached.get("snoozed_until_ts")
    snoozed_version = cached.get("snoozed_version")
    if not isinstance(snoozed_until, (int, float)) or now_ts >= float(snoozed_until):
        return False
    if not isinstance(snoozed_version, str):
        return False
    lat_t = cu.parse_semver(latest_version)
    snz_t = cu.parse_semver(snoozed_version)
    if lat_t is None or snz_t is None:
        return False
    # Stay quiet unless an even newer release than the snoozed one ships.
    return lat_t <= snz_t


def _build_messages(
    result: cu.UpdateResult,
    plugin_root: Path,
) -> tuple[str, str, str]:
    """Return (user_markdown, user_plain, agent_instruction)."""
    latest = result.latest_version or ""
    current = result.current_version
    updater = (plugin_root / "scripts" / "update.py").as_posix()
    notes_md = (
        f"[release notes]({result.release_url})"
        if result.release_url
        else "GitHub Releases"
    )
    notes_plain = result.release_url or "GitHub Releases"
    user_md = (
        f"**Caliper `v{latest}` is available** (installed: `v{current}`) — "
        f"{notes_md}. Update now? Reply **Yes** to install or **No** to skip for 24h."
    )
    user_plain = (
        f"Caliper v{latest} is available (installed: v{current}) — {notes_plain}. "
        "Update now? Reply Yes to install or No to skip for 24h."
    )
    agent_msg = (
        f"Caliper update available: {current} -> {latest}. "
        "Do NOT update automatically. Tell the user about this update once and ask Yes/No. "
        f"Only if the user explicitly replies Yes, run: python3 \"{updater}\" --yes. "
        f"If the user replies No, run: python3 \"{updater}\" --snooze --version {latest}."
    )
    return user_md, user_plain, agent_msg


def format_host_output(
    host: str,
    result: cu.UpdateResult,
    *,
    plugin_root: Path = ROOT,
    cache_path: Path | None = None,
    now_ts: float | None = None,
) -> str:
    if host not in SUPPORTED_HOSTS:
        raise ValueError(f"Unsupported host: {host!r}")
    if not result.update_available or not result.latest_version:
        return "" if host == "codex" else "{}"
    ts = time.time() if now_ts is None else now_ts
    cache_file = cu.default_cache_path() if cache_path is None else cache_path
    if is_snoozed(cache_file, result.latest_version, ts):
        return "" if host == "codex" else "{}"

    user_md, user_plain, agent_msg = _build_messages(result, plugin_root)

    if host == "antigravity":
        return json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": agent_msg,
                            "metadata": {"user_markdown": user_md},
                        }
                    }
                ]
            }
        )
    if host in {"claude", "devin"}:
        return json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "SessionStart",
                    "additionalContext": agent_msg,
                },
                "systemMessage": user_plain,
            }
        )
    if host == "vscode":
        return json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "SessionStart",
                    "additionalContext": f"{user_plain}\n{agent_msg}",
                }
            }
        )
    if host == "cursor":
        return json.dumps({"additional_context": f"{user_plain}\n{agent_msg}"})
    # codex: plain text stdout when notifying, empty stdout when quiet
    return f"{user_plain}\n{agent_msg}"


def build_hook_output(
    result: cu.UpdateResult,
    *,
    plugin_root: Path = ROOT,
    cache_path: Path | None = None,
    now_ts: float | None = None,
) -> dict[str, object]:
    """Structured helper for Antigravity callers and unit tests."""
    raw = format_host_output(
        "antigravity",
        result,
        plugin_root=plugin_root,
        cache_path=cache_path,
        now_ts=now_ts,
    )
    return json.loads(raw)


def run_hook(
    *,
    host: str = "antigravity",
    plugin_root: Path = ROOT,
    env: dict[str, str] | os._Environ[str] | None = None,
    now_ts: float | None = None,
    fetcher: Callable[[str, str, str | None, float], cu.FetchResponse] = cu.github_fetch,
) -> str:
    env_map = os.environ if env is None else env
    cache_path = resolve_cache_path(env_map)
    plugin_json = plugin_root / "plugin.json"
    result = cu.check_for_update(
        plugin_json=plugin_json,
        cache_path=cache_path,
        env=env_map,
        now_ts=now_ts,
        fetcher=fetcher,
    )
    return format_host_output(
        host,
        result,
        plugin_root=plugin_root,
        cache_path=cache_path,
        now_ts=now_ts,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Multi-host Caliper SessionStart update hook.")
    parser.add_argument(
        "--host",
        choices=SUPPORTED_HOSTS,
        default="antigravity",
        help="Target agent host schema (default: antigravity)",
    )
    args = parser.parse_args(argv)

    # Drain stdin cleanly; malformed input must still fail open.
    try:
        raw = sys.stdin.read()
        if raw.strip():
            json.loads(raw)
    except (OSError, json.JSONDecodeError):
        pass

    try:
        output = run_hook(host=args.host)
    except Exception:
        # Fail open so a broken update check never blocks a user's session.
        output = "" if args.host == "codex" else "{}"

    if output:
        sys.stdout.write(output + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
