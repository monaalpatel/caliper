#!/usr/bin/env python3
"""Zero-dependency Conventional Commits SemVer helper for Caliper releases.

Subcommands:
    compute <current_semver> <commits_file>
        Prints next x.y.z version (or empty string if no release bump is needed).
    bump <new_semver> <plugin_json> <changelog_md> <commits_file> [--date YYYY-MM-DD]
        Updates plugin.json version and prepends a CHANGELOG.md section.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
CONVENTIONAL_RE = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s*(?P<desc>.+)$"
)
RECORD_SEP = "\x1e"

MAJOR = 3
MINOR = 2
PATCH = 1
NONE = 0


def parse_semver(version: str) -> tuple[int, int, int]:
    match = SEMVER_RE.fullmatch(version.strip())
    if not match:
        raise ValueError(f"Invalid semver: {version!r}")
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def classify_commit(message: str) -> tuple[int, str | None, str]:
    """Return (bump_level, commit_type, subject_line)."""
    lines = [ln.strip() for ln in message.splitlines() if ln.strip()]
    if not lines:
        return NONE, None, ""
    subject = lines[0]
    match = CONVENTIONAL_RE.match(subject)
    if not match:
        return NONE, None, subject
    ctype = match.group("type")
    scope = match.group("scope") or ""
    if ctype == "chore" and scope == "release":
        return NONE, ctype, subject
    if match.group("bang") or any(
        ln.startswith(("BREAKING CHANGE:", "BREAKING-CHANGE:")) for ln in lines[1:]
    ):
        return MAJOR, ctype, subject
    if ctype == "feat":
        return MINOR, ctype, subject
    if ctype in {"fix", "perf", "refactor"}:
        return PATCH, ctype, subject
    return NONE, ctype, subject


def compute_next_version(current: str, raw_commits: str) -> str | None:
    major, minor, patch = parse_semver(current)
    highest = NONE
    for chunk in raw_commits.split(RECORD_SEP):
        level, _, _ = classify_commit(chunk)
        if level > highest:
            highest = level
    if highest == NONE:
        return None
    if highest == MAJOR:
        return f"{major + 1}.0.0"
    if highest == MINOR:
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def build_changelog_section(version: str, raw_commits: str, release_date: str) -> str:
    added: list[str] = []
    changed: list[str] = []
    breaking: list[str] = []
    for chunk in raw_commits.split(RECORD_SEP):
        level, ctype, subject = classify_commit(chunk)
        if level == NONE or not subject:
            continue
        if level == MAJOR:
            breaking.append(f"- {subject}")
        elif ctype == "feat":
            added.append(f"- {subject}")
        else:
            changed.append(f"- {subject}")

    parts = [f"## [{version}] - {release_date}"]
    if breaking:
        parts.extend(["", "### Breaking Changes", *breaking])
    if added:
        parts.extend(["", "### Added", *added])
    if changed:
        parts.extend(["", "### Changed", *changed])
    if len(parts) == 1:
        parts.extend(["", "### Changed", f"- Release {version}."])
    return "\n".join(parts) + "\n"


def bump_files(
    version: str,
    plugin_json: Path,
    changelog_md: Path,
    raw_commits: str,
    release_date: str,
) -> None:
    parse_semver(version)
    data = json.loads(plugin_json.read_text(encoding="utf-8"))
    data["version"] = version
    plugin_json.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    marketplace_json = plugin_json.parent / ".github" / "plugin" / "marketplace.json"
    if marketplace_json.is_file():
        mdata = json.loads(marketplace_json.read_text(encoding="utf-8"))
        for entry in mdata.get("plugins", []):
            if entry.get("name") == data.get("name"):
                entry["version"] = version
        marketplace_json.write_text(json.dumps(mdata, indent=2) + "\n", encoding="utf-8")

    changelog = changelog_md.read_text(encoding="utf-8")
    if f"## [{version}]" in changelog:
        return
    section = build_changelog_section(version, raw_commits, release_date)
    marker = "\n## ["
    idx = changelog.find(marker)
    if idx != -1:
        updated = changelog[: idx + 1] + section + "\n" + changelog[idx + 1 :]
    else:
        updated = changelog.rstrip() + "\n\n" + section
    changelog_md.write_text(updated, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Caliper SemVer release helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_compute = sub.add_parser("compute", help="Compute next SemVer from commits file")
    p_compute.add_argument("current")
    p_compute.add_argument("commits_file")

    p_bump = sub.add_parser("bump", help="Bump plugin.json and prepend CHANGELOG.md")
    p_bump.add_argument("version")
    p_bump.add_argument("plugin_json")
    p_bump.add_argument("changelog_md")
    p_bump.add_argument("commits_file")
    p_bump.add_argument("--date", default=dt.date.today().isoformat())

    args = parser.parse_args(argv)
    if args.cmd == "compute":
        raw = Path(args.commits_file).read_text(encoding="utf-8")
        nxt = compute_next_version(args.current, raw)
        if nxt:
            print(nxt)
        return 0

    raw = Path(args.commits_file).read_text(encoding="utf-8")
    bump_files(
        args.version,
        Path(args.plugin_json),
        Path(args.changelog_md),
        raw,
        args.date,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
