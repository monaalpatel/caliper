"""Offline unit tests for scripts/check_update.py."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check_update.py"

spec = importlib.util.spec_from_file_location("check_update", SCRIPT)
assert spec and spec.loader
cu = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = cu
spec.loader.exec_module(cu)


def _write_plugin(root: Path, version: str) -> Path:
    path = root / "plugin.json"
    path.write_text(
        json.dumps(
            {
                "name": "caliper",
                "version": version,
                "repository": {"type": "git", "url": "https://github.com/monaalpatel/caliper.git"},
            }
        ),
        encoding="utf-8",
    )
    return path


class CheckUpdateTests(unittest.TestCase):
    def test_detects_newer_semver_and_caches_for_24h(self) -> None:
        calls: list[str | None] = []

        def fake_fetch(_slug: str, _cur: str, etag: str | None, _timeout: float):
            calls.append(etag)
            body = json.dumps(
                {
                    "tag_name": "v2.10.0",
                    "html_url": "https://github.com/monaalpatel/caliper/releases/tag/v2.10.0",
                }
            ).encode("utf-8")
            return cu.FetchResponse(status=200, body=body, etag='"abc123"')

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = _write_plugin(root, "2.2.0")
            cache = root / "cache.json"

            first = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, now_ts=1000.0, fetcher=fake_fetch
            )
            self.assertEqual(first.status, "update_available")
            self.assertTrue(first.update_available)
            self.assertFalse(first.cached)
            self.assertEqual(first.latest_version, "2.10.0")
            self.assertEqual(len(calls), 1)

            # Second call within TTL uses cache without hitting fetcher
            second = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, now_ts=2000.0, fetcher=fake_fetch
            )
            self.assertTrue(second.cached)
            self.assertTrue(second.update_available)
            self.assertEqual(len(calls), 1)

    def test_etag_304_refreshes_cache_without_rebuilding_payload(self) -> None:
        seen_etags: list[str | None] = []

        def fetch_200(_s: str, _c: str, etag: str | None, _t: float):
            seen_etags.append(etag)
            body = json.dumps(
                {
                    "tag_name": "v2.2.0",
                    "html_url": "https://github.com/monaalpatel/caliper/releases/tag/v2.2.0",
                }
            ).encode("utf-8")
            return cu.FetchResponse(status=200, body=body, etag='"v220"')

        def fetch_304(_s: str, _c: str, etag: str | None, _t: float):
            seen_etags.append(etag)
            return cu.FetchResponse(status=304, body=b"", etag=etag)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = _write_plugin(root, "2.2.0")
            cache = root / "cache.json"

            res1 = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, now_ts=0.0, fetcher=fetch_200
            )
            self.assertEqual(res1.status, "up_to_date")

            # After 25h, sends cached ETag and handles 304 cleanly
            res2 = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, now_ts=25 * 3600.0, fetcher=fetch_304
            )
            self.assertEqual(seen_etags, [None, '"v220"'])
            self.assertEqual(res2.status, "up_to_date")
            self.assertTrue(res2.cached)
            self.assertEqual(res2.reason, "not modified (ETag)")

    def test_respects_opt_out_and_ci_env_vars(self) -> None:
        def should_not_run(*_args):
            raise AssertionError("fetcher must not be called when opted out")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = _write_plugin(root, "2.2.0")
            cache = root / "cache.json"

            for env_map in (
                {"CALIPER_NO_UPDATE_CHECK": "1"},
                {"NO_UPDATE_NOTIFIER": "true"},
                {"CI": "true"},
            ):
                res = cu.check_for_update(
                    plugin_json=plugin, cache_path=cache, env=env_map, fetcher=should_not_run
                )
                self.assertEqual(res.status, "skipped")
                self.assertFalse(res.update_available)

    def test_offline_failure_and_unsafe_release_url_handled_safely(self) -> None:
        def boom(*_args):
            raise urllib.error.URLError("offline")

        def evil_url(*_args):
            body = json.dumps(
                {
                    "tag_name": "v2.3.0",
                    "html_url": "javascript:alert(1)",
                }
            ).encode("utf-8")
            return cu.FetchResponse(status=200, body=body)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = _write_plugin(root, "2.2.0")
            cache = root / "cache.json"

            offline = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, fetcher=boom
            )
            self.assertEqual(offline.status, "offline")
            self.assertFalse(offline.update_available)

            safe = cu.check_for_update(
                plugin_json=plugin, cache_path=cache, env={}, force=True, fetcher=evil_url
            )
            self.assertEqual(safe.status, "update_available")
            self.assertEqual(
                safe.release_url,
                "https://github.com/monaalpatel/caliper/releases/tag/v2.3.0",
            )


if __name__ == "__main__":
    unittest.main()
