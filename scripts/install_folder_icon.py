#!/usr/bin/env python3
"""Install the Caliper folder icon into local Material Icon Theme extensions.

Registers ``folder-caliper`` (closed) and ``folder-caliper-open`` (open) for
``caliper``, ``.caliper``, ``_caliper``, ``-caliper``, and ``__caliper__``
across locally installed VS Code-compatible editors that use
``pkief.material-icon-theme``.

Usage:
    python3 scripts/install_folder_icon.py
    python3 scripts/install_folder_icon.py --dry-run

Note:
    Updating ``pkief.material-icon-theme`` or regenerating its icon manifest
    after changing ``material-icon-theme.*`` settings overwrites these local
    entries; re-run this script afterward to restore them.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLOSED_ICON_SRC = REPO_ROOT / "assets" / "folder-caliper.svg"

OPEN_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">
  <path id="folder" fill="#546e7a" d="M14.483 6H4.721a1 1 0 0 0-.949.684L2 12V5h12a1 1 0 0 0-1-1H7.562a1 1 0 0 1-.64-.232l-.644-.536A1 1 0 0 0 5.638 3H2a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h11l2.403-5.606A1 1 0 0 0 14.483 6"/>
  <g id="motive">
    <path fill="#eceff1" d="M7.5 5.8h7.9a.5.5 0 0 1 .5.5v1.1a.5.5 0 0 1-.5.5H9.1v3.1l2.15 1.85v1.55l-3.2-2.6a.65.65 0 0 1-.25-.5V7.9H7.5a.5.5 0 0 1-.5-.5V6.3a.5.5 0 0 1 .5-.5z"/>
    <path fill="#eceff1" d="M13.5 5.6h1.3a.45.45 0 0 1 .45.45v5.25a.65.65 0 0 1-.25.5l-3.2 2.6v-1.55l2.15-1.85V7.9h-.45z"/>
    <polygon fill="#b0bec5" points="11.52,8.8 13.05,9.7 11.52,10.6 10.0,9.7"/>
    <path fill="#4fc3f7" d="M10.0 10.55 11.52 11.45 13.05 10.55v.65l-1.53.9-1.52-.9z"/>
    <circle cx="14.35" cy="6.85" r=".6" fill="#4fc3f7"/>
  </g>
</svg>
"""

FOLDER_NAMES = ("caliper", ".caliper", "_caliper", "-caliper", "__caliper__")

EDITOR_EXTENSION_DIRS = (
    ".vscode/extensions",
    ".vscode-insiders/extensions",
    ".vscode-oss/extensions",
    ".vscodium/extensions",
    ".cursor/extensions",
    ".windsurf/extensions",
    ".antigravity-ide/extensions",
    ".trae/extensions",
    ".positron/extensions",
)


def find_material_icon_dirs(home: Path) -> list[Path]:
    found: list[Path] = []
    for rel_dir in EDITOR_EXTENSION_DIRS:
        ext_root = home / rel_dir
        if not ext_root.is_dir():
            continue
        for candidate in sorted(ext_root.glob("pkief.material-icon-theme-*")):
            if candidate.is_dir():
                found.append(candidate)
    return found


def patch_extension_dir(ext_dir: Path, *, dry_run: bool) -> bool:
    icons_dir = ext_dir / "icons"
    manifest_path = ext_dir / "dist" / "material-icons.json"
    if not icons_dir.is_dir() or not manifest_path.is_file():
        print(f"SKIP (missing icons/ or dist/material-icons.json): {ext_dir}")
        return False

    if dry_run:
        print(f"WOULD PATCH: {ext_dir}")
        return True

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        print(f"SKIP (unexpected manifest format): {ext_dir}")
        return False

    shutil.copyfile(CLOSED_ICON_SRC, icons_dir / "folder-caliper.svg")
    (icons_dir / "folder-caliper-open.svg").write_text(OPEN_ICON_SVG, encoding="utf-8")

    icon_defs = data.setdefault("iconDefinitions", {})
    icon_defs["folder-caliper"] = {"iconPath": "./../icons/folder-caliper.svg"}
    icon_defs["folder-caliper-open"] = {"iconPath": "./../icons/folder-caliper-open.svg"}

    folder_names = data.setdefault("folderNames", {})
    folder_names_expanded = data.setdefault("folderNamesExpanded", {})
    for name in FOLDER_NAMES:
        folder_names[name] = "folder-caliper"
        folder_names_expanded[name] = "folder-caliper-open"

    manifest_path.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"PATCHED: {ext_dir}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install the Caliper folder icon into local Material Icon Theme extensions."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List extension directories that would be patched without modifying files.",
    )
    args = parser.parse_args()

    if not CLOSED_ICON_SRC.is_file():
        raise SystemExit(f"Missing icon asset: {CLOSED_ICON_SRC}")

    targets = find_material_icon_dirs(Path.home())
    if not targets:
        print("No pkief.material-icon-theme installations found.")
        return 0

    patched = sum(patch_extension_dir(target, dry_run=args.dry_run) for target in targets)
    action = "Would patch" if args.dry_run else "Patched"
    print(f"{action} {patched} extension directory(ies). Reload editor windows to apply.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
