#!/usr/bin/env python3
"""Safe, explicit-consent updater and snooze helper for Caliper.

Never overwrites uncommitted edits, never switches or resets branches, never
executes remote shell scripts, and requires --yes to apply updates.

Usage:
    python3 scripts/update.py --yes                  # Fast-forward clean main checkout
    python3 scripts/update.py --dry-run              # Inspect without modifying anything
    python3 scripts/update.py --snooze [--hours 24] [--version X.Y.Z]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import check_update as cu  # noqa: E402

DEFAULT_SNOOZE_HOURS = 24.0
REMOTE_SLUG_RE = re.compile(
    r"^(?:https://github\.com/|git@github\.com:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)


@dataclass(frozen=True)
class UpdateActionResult:
    status: str  # "updated" | "up_to_date" | "dry_run" | "snoozed" | "refused" | "manual_required" | "error"
    previous_version: str
    new_version: str | None
    message: str


def _resolve_cache_path(env: dict[str, str] | os._Environ[str]) -> Path:
    plugin_data = env.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        return Path(plugin_data) / "update-check.json"
    return cu.default_cache_path()


def _read_plugin(plugin_root: Path) -> tuple[str, str]:
    data = json.loads((plugin_root / "plugin.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("plugin.json must be a JSON object")
    version = data.get("version")
    if not isinstance(version, str) or cu.parse_semver(version) is None:
        raise ValueError(f"Invalid version in plugin.json: {version!r}")
    return version, cu.extract_repo_slug(data)


def _git(plugin_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(plugin_root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _remote_matches_repo(remote_url: str, expected_slug: str) -> bool:
    match = REMOTE_SLUG_RE.fullmatch(remote_url.strip())
    if not match:
        return False
    return match.group(1).lower() == expected_slug.lower()


def snooze_update(
    *,
    plugin_root: Path = ROOT,
    cache_path: Path | None = None,
    version: str | None = None,
    hours: float = DEFAULT_SNOOZE_HOURS,
    env: dict[str, str] | os._Environ[str] | None = None,
    now_ts: float | None = None,
) -> UpdateActionResult:
    if hours <= 0:
        raise ValueError("--hours must be > 0")
    env_map = os.environ if env is None else env
    ts = time.time() if now_ts is None else now_ts
    current_version, slug = _read_plugin(plugin_root)
    cache_file = _resolve_cache_path(env_map) if cache_path is None else cache_path
    existing = cu._read_cache(cache_file) or {}

    target_version = version or (
        existing.get("latest_version")
        if isinstance(existing.get("latest_version"), str)
        else current_version
    )
    if cu.parse_semver(str(target_version)) is None:
        raise ValueError(f"Invalid version to snooze: {target_version!r}")

    payload = {
        **existing,
        "repo": slug,
        "snoozed_version": str(target_version).lstrip("v"),
        "snoozed_until_ts": ts + (hours * 3600.0),
    }
    cu._write_cache(cache_file, payload)
    return UpdateActionResult(
        status="snoozed",
        previous_version=current_version,
        new_version=None,
        message=f"Snoozed Caliper update prompt for v{payload['snoozed_version']} for {hours:g}h.",
    )


def apply_update(
    *,
    plugin_root: Path = ROOT,
    cache_path: Path | None = None,
    yes: bool = False,
    dry_run: bool = False,
    allow_any_remote: bool = False,
    env: dict[str, str] | os._Environ[str] | None = None,
    now_ts: float | None = None,
) -> UpdateActionResult:
    env_map = os.environ if env is None else env
    ts = time.time() if now_ts is None else now_ts
    cache_file = _resolve_cache_path(env_map) if cache_path is None else cache_path
    previous_version, expected_slug = _read_plugin(plugin_root)

    if not (plugin_root / ".git").exists():
        return UpdateActionResult(
            status="manual_required",
            previous_version=previous_version,
            new_version=None,
            message=(
                "Caliper is not a Git checkout here. Update using the same installer you used "
                "(install.sh / install.ps1 / npx skills update)."
            ),
        )

    origin = _git(plugin_root, "config", "--get", "remote.origin.url")
    remote_url = origin.stdout.strip()
    if origin.returncode != 0 or not remote_url:
        return UpdateActionResult(
            status="refused",
            previous_version=previous_version,
            new_version=None,
            message="No origin remote configured; refusing automatic update.",
        )

    if not allow_any_remote and not _remote_matches_repo(remote_url, expected_slug):
        return UpdateActionResult(
            status="refused",
            previous_version=previous_version,
            new_version=None,
            message=f"Origin remote does not match {expected_slug}; refusing automatic update.",
        )

    branch_proc = _git(plugin_root, "branch", "--show-current")
    branch = branch_proc.stdout.strip()
    if branch_proc.returncode != 0 or branch != "main":
        return UpdateActionResult(
            status="refused",
            previous_version=previous_version,
            new_version=None,
            message=f"Checkout is on branch {branch!r}, not 'main'; refusing automatic update.",
        )

    status_proc = _git(plugin_root, "status", "--porcelain")
    if status_proc.returncode != 0 or status_proc.stdout.strip():
        return UpdateActionResult(
            status="refused",
            previous_version=previous_version,
            new_version=None,
            message="Local uncommitted changes detected; commit or stash them before updating.",
        )

    if dry_run or not yes:
        note = "Would run: git pull --ff-only origin main"
        if not yes and not dry_run:
            note += " (re-run with --yes to apply)."
        return UpdateActionResult(
            status="dry_run" if dry_run else "refused",
            previous_version=previous_version,
            new_version=None,
            message=note,
        )

    pull = _git(plugin_root, "pull", "--ff-only", "origin", "main")
    if pull.returncode != 0:
        err = (pull.stderr or pull.stdout).strip().splitlines()
        detail = err[0] if err else "git pull failed"
        return UpdateActionResult(
            status="error",
            previous_version=previous_version,
            new_version=None,
            message=f"Fast-forward update failed: {detail}",
        )

    new_version, slug = _read_plugin(plugin_root)
    existing = cu._read_cache(cache_file) or {}
    refreshed = {
        k: v for k, v in existing.items() if k not in {"snoozed_until_ts", "snoozed_version"}
    }
    refreshed.update(
        {
            "repo": slug,
            "latest_version": new_version,
            "checked_ts": ts,
            "checked_at": cu._utc_now_iso(ts),
        }
    )
    cu._write_cache(cache_file, refreshed)

    if cu.parse_semver(new_version) != cu.parse_semver(previous_version):
        return UpdateActionResult(
            status="updated",
            previous_version=previous_version,
            new_version=new_version,
            message=f"Updated Caliper: v{previous_version} -> v{new_version}.",
        )
    return UpdateActionResult(
        status="up_to_date",
        previous_version=previous_version,
        new_version=new_version,
        message=f"Caliper is already up to date (v{new_version}).",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Safe, explicit-consent updater for Caliper.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--yes", action="store_true", help="Apply update (git pull --ff-only)")
    mode.add_argument("--dry-run", action="store_true", help="Verify preconditions without pulling")
    mode.add_argument("--snooze", action="store_true", help="Quiet update prompts for --hours")
    parser.add_argument("--hours", type=float, default=DEFAULT_SNOOZE_HOURS, help="Snooze duration")
    parser.add_argument("--version", default=None, help="Release version to snooze")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    try:
        if args.snooze:
            res = snooze_update(version=args.version, hours=args.hours)
        else:
            res = apply_update(yes=args.yes, dry_run=args.dry_run)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(asdict(res), indent=2))
    else:
        print(res.message)

    return 0 if res.status in {"updated", "up_to_date", "dry_run", "snoozed"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
