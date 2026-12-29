#!/usr/bin/env python3
"""Locate Caliper design contracts and delegate structured tokens to Google DESIGN.md."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

EXPORT_FORMATS = ("dtcg", "css-vars", "css-tailwind", "json-tailwind")


def find_contract(path: Path) -> Path:
    path = path.absolute()
    if not path.is_dir():
        if path.is_file():
            return path
        raise FileNotFoundError(f"Design contract does not exist: {path}")
    for candidate in (path / ".caliper" / "DESIGN.md", path / "DESIGN.md"):
        if candidate.exists() or candidate.is_symlink():
            if not candidate.is_file():
                raise ValueError(f"Expected a regular file: {candidate}")
            return candidate
    raise FileNotFoundError(f"No .caliper/DESIGN.md or DESIGN.md in {path}")


def has_token_section(text: str) -> bool:
    return bool(re.match(r"^---\r?\n", text)) or bool(re.search(r"^ {0,3}`{3,}yaml[ \t]*\r?$", text, re.MULTILINE))


def google(cli: str, command: str, document: Path, output_format: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            [cli, command, str(document), "--format", output_format],
            stdin=subprocess.DEVNULL,
            capture_output=True, text=True, encoding="utf-8", timeout=30, check=False,
        )
    except FileNotFoundError as exc:
        raise ValueError("Install @google/design.md (tested with 0.5.0) or pass --cli PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Google DESIGN.md CLI timed out.") from exc


def export_tokens(cli: str, document: Path, output_format: str) -> str:
    result = google(cli, "export", document, output_format)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Google DESIGN.md could not export the tokens.")
    return result.stdout


def is_exported_token(tree: object, path: str) -> bool:
    for part in path.split("."):
        if not part or not isinstance(tree, dict):
            return False
        tree = tree.get(part)
    return isinstance(tree, dict) and "$value" in tree


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "export"))
    parser.add_argument("path", nargs="?", type=Path, default=Path("."),
                        help="Project directory or an explicit DESIGN.md file")
    parser.add_argument("--cli", default="design.md", help="Google DESIGN.md executable")
    parser.add_argument("--format", choices=EXPORT_FORMATS,
                        help="Export format (defaults to dtcg for export)")
    parser.add_argument("--require", action="append", default=[], metavar="DTCG_PATH",
                        help="Require an exported token, such as color.light.bg (repeatable)")
    args = parser.parse_args(argv)
    if args.command == "check" and args.format:
        parser.error("--format is only used with export")

    try:
        document = find_contract(args.path)
        if not has_token_section(document.read_text(encoding="utf-8-sig")):
            if args.command == "export" or args.require:
                raise ValueError(f"{document} has prose only. Add an explicit DESIGN.md token section to export.")
            print(json.dumps({"document": str(document), "mode": "prose", "lint": None}, indent=2))
            return 0

        lint = google(args.cli, "lint", document, "json")
        if lint.returncode not in (0, 1):
            raise ValueError(lint.stderr.strip() or "Google DESIGN.md could not lint the document.")
        findings = json.loads(lint.stdout)
        errors = findings["summary"]["errors"]
        if type(errors) is not int or errors < 0:
            raise ValueError("Google DESIGN.md did not report an error count.")
        report = {"document": str(document), "mode": "structured", "lint": findings}
        dtcg = None
        if args.require:
            missing = []
            if not (errors or lint.returncode):
                dtcg = export_tokens(args.cli, document, "dtcg")
                tree = json.loads(dtcg)
                missing = [path for path in args.require if not is_exported_token(tree, path)]
            report["required_tokens"] = {"checked": dtcg is not None, "missing": missing}
        failed = bool(errors or lint.returncode or report.get("required_tokens", {}).get("missing"))
        if args.command == "check":
            print(json.dumps(report, indent=2))
            return int(failed)
        if failed:
            print(json.dumps(report, indent=2), file=sys.stderr)
            return 1

        output_format = args.format or "dtcg"
        sys.stdout.write(dtcg if dtcg is not None and output_format == "dtcg"
                         else export_tokens(args.cli, document, output_format))
        return 0
    except (OSError, TypeError, KeyError, ValueError) as exc:
        print(f"Design tokens: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
