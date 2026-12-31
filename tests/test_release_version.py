"""Unit tests for scripts/release_version.py."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "release_version.py"

spec = importlib.util.spec_from_file_location("release_version", SCRIPT)
assert spec and spec.loader
rv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rv)


class ReleaseVersionTests(unittest.TestCase):
    def test_no_bump_for_docs_chore_or_release_commits(self) -> None:
        raw = (
            "docs: polish readme\x1e"
            "chore(release): v2.1.0\x1e"
            "ci: tweak matrix\x1e"
            "test: add case"
        )
        self.assertIsNone(rv.compute_next_version("2.1.0", raw))

    def test_patch_minor_major_precedence(self) -> None:
        self.assertEqual(rv.compute_next_version("2.1.0", "fix: edge case"), "2.1.1")
        self.assertEqual(rv.compute_next_version("2.1.0", "perf(api): cache"), "2.1.1")
        self.assertEqual(
            rv.compute_next_version("2.1.0", "fix: small\x1efeat: new rule"),
            "2.2.0",
        )
        self.assertEqual(
            rv.compute_next_version("2.1.0", "feat: new\x1efix!: breaking change"),
            "3.0.0",
        )
        self.assertEqual(
            rv.compute_next_version(
                "2.1.0",
                "refactor: rename flag\n\nBREAKING CHANGE: flag removed",
            ),
            "3.0.0",
        )

    def test_bump_files_updates_manifest_and_changelog_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = root / "plugin.json"
            mkt = root / ".github" / "plugin" / "marketplace.json"
            mkt.parent.mkdir(parents=True)
            changelog = root / "CHANGELOG.md"
            plugin.write_text(json.dumps({"name": "caliper", "version": "2.1.0"}, indent=2) + "\n", encoding="utf-8")
            mkt.write_text(
                json.dumps({"name": "caliper", "plugins": [{"name": "caliper", "version": "2.1.0"}]}, indent=2) + "\n",
                encoding="utf-8",
            )
            changelog.write_text("# Changelog\n\n## [2.1.0] - 2026-12-28\n\n### Added\n- Initial\n", encoding="utf-8")
            raw = "feat: add rule\x1efix: tighten check"
            rv.bump_files("2.2.0", plugin, changelog, raw, "2026-12-29")
            # Idempotent re-run does not duplicate heading
            rv.bump_files("2.2.0", plugin, changelog, raw, "2026-12-29")

            self.assertEqual(json.loads(plugin.read_text(encoding="utf-8"))["version"], "2.2.0")
            self.assertEqual(json.loads(mkt.read_text(encoding="utf-8"))["plugins"][0]["version"], "2.2.0")
            text = changelog.read_text(encoding="utf-8")
            self.assertEqual(text.count("## [2.2.0]"), 1)
            self.assertIn("- feat: add rule", text)
            self.assertIn("- fix: tighten check", text)
            self.assertLess(text.index("## [2.2.0]"), text.index("## [2.1.0]"))

    def test_invalid_semver_rejected(self) -> None:
        with self.assertRaises(ValueError):
            rv.compute_next_version("v2.1", "fix: bad")


if __name__ == "__main__":
    unittest.main()
