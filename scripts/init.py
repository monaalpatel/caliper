#!/usr/bin/env python3
"""Zero-dependency bootstrapper for Caliper's project memory directory (.caliper/).

Copies the three starter templates into <target>/.caliper/ and creates
<target>/.caliper/specs/ without overwriting any existing files.

Usage:
    python3 scripts/init.py [target] [--dry-run]

Exit codes:
    0  Initialized (or all files already present)
    2  Invalid target or missing template source
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATES: tuple[tuple[str, str], ...] = (
    ("skills/caliper-design/templates/DESIGN.md", ".caliper/DESIGN.md"),
    ("skills/caliper-backend/templates/RUNBOOK.md", ".caliper/RUNBOOK.md"),
    ("skills/caliper-security/templates/SECURITY.md", ".caliper/SECURITY.md"),
)


def init_project(
    target: Path,
    *,
    repo_root: Path = ROOT,
    dry_run: bool = False,
) -> tuple[list[str], list[str]]:
    """Copy starter templates into target/.caliper/ without overwriting."""
    resolved = target.expanduser().resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise ValueError(f"Target directory does not exist: {resolved}")

    caliper_dir = resolved / ".caliper"
    if caliper_dir.is_symlink():
        raise ValueError(f"Refusing to write through symlink: {caliper_dir}")
    if caliper_dir.exists() and not caliper_dir.is_dir():
        raise ValueError(f"Expected directory at {caliper_dir}")

    sources: list[tuple[Path, str]] = []
    for src_rel, dst_rel in TEMPLATES:
        src = repo_root / src_rel
        if not src.is_file():
            raise FileNotFoundError(f"Missing template: {src_rel}")
        sources.append((src, dst_rel))

    created: list[str] = []
    skipped: list[str] = []

    specs_dir = resolved / ".caliper" / "specs"
    if specs_dir.is_symlink():
        raise ValueError(f"Refusing to write through symlink: {specs_dir}")
    if specs_dir.exists() and not specs_dir.is_dir():
        raise ValueError(f"Expected directory at {specs_dir}")

    specs_existed = specs_dir.exists()
    if not specs_existed:
        if not dry_run:
            specs_dir.mkdir(parents=True, exist_ok=True)
        created.append(".caliper/specs/")

    for src, dst_rel in sources:
        dst = resolved / dst_rel
        if dst.is_symlink():
            raise ValueError(f"Refusing to write through symlink: {dst}")
        if dst.exists():
            skipped.append(dst_rel)
            continue
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        created.append(dst_rel)

    return created, skipped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Initialize .caliper/ templates in a project without overwriting existing files."
    )
    parser.add_argument("target", nargs="?", default=".", help="Target project directory (default: .)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be created without writing files")
    args = parser.parse_args(argv)

    target = Path(args.target)
    try:
        created, skipped = init_project(target, dry_run=args.dry_run)
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    prefix = "[dry-run] " if args.dry_run else ""
    for item in created:
        print(f"{prefix}CREATED {item}")
    for item in skipped:
        print(f"{prefix}SKIP    {item} (already exists)")
    if not created and not skipped:
        print(f"{prefix}OK (nothing to do)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
