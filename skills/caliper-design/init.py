#!/usr/bin/env python3
"""Zero-dependency bootstrapper for Caliper's project memory directory (.caliper/).

Lives inside skills/caliper-design/ so it ships with ``npx skills add`` and
other router-folder installs that do not copy repo-root ``scripts/``.
Resolves templates relative to the parent ``skills/`` directory, creates
``<target>/.caliper/specs/``, and copies available starter templates without
overwriting existing files.

Usage:
    python3 init.py [target] [--dry-run]

Exit codes:
    0  Initialized (or all available files already present)
    2  Invalid target or no template sources found
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SKILLS_ROOT = Path(__file__).resolve().parent.parent

TEMPLATES: tuple[tuple[str, str], ...] = (
    ("caliper-design/templates/DESIGN.md", ".caliper/DESIGN.md"),
    ("caliper-backend/templates/RUNBOOK.md", ".caliper/RUNBOOK.md"),
    ("caliper-security/templates/SECURITY.md", ".caliper/SECURITY.md"),
)


def init_project(
    target: Path,
    *,
    skills_root: Path = SKILLS_ROOT,
    dry_run: bool = False,
) -> tuple[list[str], list[str], list[str]]:
    """Copy available starter templates into target/.caliper/ without overwriting."""
    resolved = target.expanduser().resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise ValueError(f"Target directory does not exist: {resolved}")

    caliper_dir = resolved / ".caliper"
    if caliper_dir.is_symlink():
        raise ValueError(f"Refusing to write through symlink: {caliper_dir}")
    if caliper_dir.exists() and not caliper_dir.is_dir():
        raise ValueError(f"Expected directory at {caliper_dir}")

    available: list[tuple[Path, str]] = []
    missing_templates: list[str] = []
    for src_rel, dst_rel in TEMPLATES:
        src = skills_root / src_rel
        if src.is_file():
            available.append((src, dst_rel))
        else:
            missing_templates.append(src_rel)

    if not available:
        raise FileNotFoundError(f"No Caliper templates found under {skills_root}")

    created: list[str] = []
    skipped: list[str] = []

    specs_dir = resolved / ".caliper" / "specs"
    if specs_dir.is_symlink():
        raise ValueError(f"Refusing to write through symlink: {specs_dir}")
    if specs_dir.exists() and not specs_dir.is_dir():
        raise ValueError(f"Expected directory at {specs_dir}")

    if not specs_dir.exists():
        if not dry_run:
            specs_dir.mkdir(parents=True, exist_ok=True)
        created.append(".caliper/specs/")

    for src, dst_rel in available:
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

    return created, skipped, missing_templates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Initialize .caliper/ templates in a project without overwriting existing files."
    )
    parser.add_argument("target", nargs="?", default=".", help="Target project directory (default: .)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be created without writing files")
    args = parser.parse_args(argv)

    target = Path(args.target)
    try:
        created, skipped, missing = init_project(target, dry_run=args.dry_run)
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    prefix = "[dry-run] " if args.dry_run else ""
    for item in created:
        print(f"{prefix}CREATED {item}")
    for item in skipped:
        print(f"{prefix}SKIP    {item} (already exists)")
    for item in missing:
        print(f"{prefix}MISSING {item} (sibling pillar not installed)")
    if not created and not skipped and not missing:
        print(f"{prefix}OK (nothing to do)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
