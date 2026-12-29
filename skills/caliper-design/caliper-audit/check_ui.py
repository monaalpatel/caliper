#!/usr/bin/env python3
"""Run Impeccable's read-only web detector and report findings and inline waivers."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess


TESTED_VERSION = "4.13.22"


def detect(cli: str, root: Path, args: list[str], key: str) -> tuple[int, list[dict]]:
    env = dict(os.environ, CI="1", IMPECCABLE_NO_TELEMETRY="1", IMPECCABLE_OFFLINE="1")
    try:
        result = subprocess.run(
            [cli, "detect", "--json", *args],
            cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", timeout=90, check=False,
        )
    except FileNotFoundError as exc:
        raise ValueError(f"Install impeccable@{TESTED_VERSION} or pass --cli PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Impeccable timed out. Narrow the scan to the affected files.") from exc

    if result.returncode not in (0, 2) or ("--list-rules" in args and result.returncode != 0):
        raise ValueError(result.stderr.strip() or f"Impeccable exited with status {result.returncode}.")
    rows = json.loads(result.stdout)
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not isinstance(row.get(key), str) or not row[key]
        for row in rows
    ):
        raise ValueError("Impeccable returned an unexpected JSON report.")
    if not rows and (key == "id" or result.returncode == 2):
        raise ValueError("Impeccable returned an empty report for a nonempty result.")
    return result.returncode, rows


def scan_targets(root: Path, targets: list[Path]) -> list[str]:
    paths = []
    for target in targets:
        path = (root / target).resolve(strict=True)
        if not path.is_relative_to(root) or not (path.is_file() or path.is_dir()):
            raise ValueError(f"Expected a local file or directory within {root}: {target}")
        paths.append(str(path))
    return paths


def inline_suppressed(visible: list[dict], unfiltered: list[dict]) -> list[dict]:
    remaining = Counter(json.dumps(row, sort_keys=True) for row in visible)
    suppressed = []
    for row in unfiltered:
        key = json.dumps(row, sort_keys=True)
        if remaining[key]:
            remaining[key] -= 1
        else:
            suppressed.append(row)
    if any(remaining.values()):
        raise ValueError("Detector results changed between suppression passes. Retry on stable source.")
    return suppressed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Project directory")
    parser.add_argument("--cli", default="impeccable", help="Installed Impeccable executable")
    commands = parser.add_subparsers(dest="command", required=True)
    rules = commands.add_parser("rules", help="Print the installed rule catalog as JSON")
    scan = commands.add_parser("scan", help="Scan local web source and print a JSON report")
    for command in (rules, scan):
        command.add_argument("--scope", choices=("layout", "type"), action="append", default=[])
    scan.add_argument("targets", type=Path, nargs="*", help="Web files or directories relative to --root")
    scan.add_argument("--changed", action="store_true", help="Scan changed web files in the Git worktree")
    scan.add_argument("--show-suppressed", action="store_true", help="Show findings waived by inline comments")
    args = parser.parse_args(argv)
    if args.command == "scan" and args.changed == bool(args.targets):
        parser.error("scan requires target paths or --changed")

    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError(f"Project root is not a directory: {root}")
        cli = str(Path(args.cli).absolute()) if os.path.dirname(args.cli) else args.cli
        flags = ["--scope", ",".join(args.scope)] if args.scope else []
        if args.command == "rules":
            _, catalog = detect(cli, root, [*flags, "--list-rules"], "id")
            print(json.dumps(catalog, indent=2))
            return 0

        targets = scan_targets(root, args.targets)
        flags += ["--changed"] if args.changed else targets
        code, rows = detect(cli, root, [*flags, "--report-unused-ignores"], "antipattern")
        findings = [row for row in rows if row["antipattern"] != "unused-ignore"]
        unused = [row for row in rows if row["antipattern"] == "unused-ignore"]
        suppressed = None
        if args.show_suppressed:
            _, unfiltered = detect(cli, root, [*flags, "--no-inline-ignores"], "antipattern")
            suppressed = inline_suppressed(findings, unfiltered)
        status = "findings" if code == 2 or unused else "advisory" if findings else "clean"
        print(json.dumps({
            "engine": "impeccable",
            "coverage": "web-source",
            "root": str(root),
            "targets": targets if targets else "git-changed",
            "scopes": args.scope,
            "status": status,
            "findings": findings,
            "unused_inline_ignores": unused,
            "suppressed_inline": suppressed,
        }, indent=2))
        return 1 if status == "findings" else 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"engine": "impeccable", "status": "incomplete", "error": str(exc)}, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
