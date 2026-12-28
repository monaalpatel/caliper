"""Offline unit tests for scripts/update.py."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


upd = _load("caliper_update", ROOT / "scripts" / "update.py")


def _git(cwd: Path, *args: str) -> None:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr or proc.stdout}")


def _write_plugin(root: Path, version: str) -> None:
    (root / "plugin.json").write_text(
        json.dumps(
            {
                "name": "caliper",
                "version": version,
                "repository": {"type": "git", "url": "https://github.com/monaalpatel/caliper.git"},
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def _setup_repo_pair(base: Path) -> tuple[Path, Path, Path]:
    """Create (bare_remote, upstream_work, client_clone) on branch main."""
    bare = base / "remote.git"
    upstream = base / "upstream"
    client = base / "client"
    bare.mkdir()
    _git(bare, "init", "--bare", "-b", "main")
    _git(base, "clone", str(bare), str(upstream))
    _git(upstream, "config", "user.name", "Test User")
    _git(upstream, "config", "user.email", "test@example.com")
    _write_plugin(upstream, "2.2.0")
    _git(upstream, "add", "plugin.json")
    _git(upstream, "commit", "-m", "initial")
    _git(upstream, "push", "-u", "origin", "main")
    _git(base, "clone", str(bare), str(client))
    _git(client, "config", "user.name", "Test User")
    _git(client, "config", "user.email", "test@example.com")
    return bare, upstream, client


class UpdateScriptTests(unittest.TestCase):
    def test_non_git_directory_requires_manual_update(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_plugin(root, "2.2.0")
            res = upd.apply_update(plugin_root=root, cache_path=root / "c.json", yes=True)
            self.assertEqual(res.status, "manual_required")

    def test_refuses_mismatched_origin_remote(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _, _, client = _setup_repo_pair(base)
            res = upd.apply_update(plugin_root=client, cache_path=base / "c.json", yes=True)
            self.assertEqual(res.status, "refused")
            self.assertIn("Origin remote does not match", res.message)

    def test_refuses_dirty_tree_and_feature_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _, _, client = _setup_repo_pair(base)
            (client / "notes.tmp").write_text("dirty\n", encoding="utf-8")
            dirty = upd.apply_update(
                plugin_root=client,
                cache_path=base / "c.json",
                yes=True,
                allow_any_remote=True,
            )
            self.assertEqual(dirty.status, "refused")
            self.assertIn("uncommitted", dirty.message)

            (client / "notes.tmp").unlink()
            _git(client, "checkout", "-b", "feature/test")
            wrong_branch = upd.apply_update(
                plugin_root=client,
                cache_path=base / "c.json",
                yes=True,
                allow_any_remote=True,
            )
            self.assertEqual(wrong_branch.status, "refused")
            self.assertIn("not 'main'", wrong_branch.message)

    def test_dry_run_and_fast_forward_update_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _, upstream, client = _setup_repo_pair(base)
            cache = base / "cache.json"

            # Publish 2.3.0 upstream
            _write_plugin(upstream, "2.3.0")
            _git(upstream, "add", "plugin.json")
            _git(upstream, "commit", "-m", "feat: v2.3.0")
            _git(upstream, "push", "origin", "main")

            dry = upd.apply_update(
                plugin_root=client,
                cache_path=cache,
                dry_run=True,
                allow_any_remote=True,
            )
            self.assertEqual(dry.status, "dry_run")
            self.assertEqual(json.loads((client / "plugin.json").read_text())["version"], "2.2.0")

            # Seed snooze and ensure successful update clears it
            upd.snooze_update(plugin_root=client, cache_path=cache, version="2.3.0", now_ts=10.0)
            applied = upd.apply_update(
                plugin_root=client,
                cache_path=cache,
                yes=True,
                allow_any_remote=True,
                now_ts=20.0,
            )
            self.assertEqual(applied.status, "updated")
            self.assertEqual(applied.previous_version, "2.2.0")
            self.assertEqual(applied.new_version, "2.3.0")
            saved_cache = json.loads(cache.read_text(encoding="utf-8"))
            self.assertNotIn("snoozed_until_ts", saved_cache)
            self.assertEqual(saved_cache["latest_version"], "2.3.0")


if __name__ == "__main__":
    unittest.main()
