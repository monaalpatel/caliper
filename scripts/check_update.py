#!/usr/bin/env python3
"""Zero-dependency, opt-in update checker for Caliper.

Checks local plugin.json against the latest published GitHub Release with:
  - HTTPS-only allowlisted GitHub API endpoint & strict TLS verification
  - Bounded response size (256 KiB) and short timeout (default 3.0s)
  - 24-hour atomic OS cache with ETag / If-None-Match rate-limit protection
  - Zero telemetry, zero auto-modification, calm offline failure handling
  - Standard opt-outs: CALIPER_NO_UPDATE_CHECK=1, NO_UPDATE_NOTIFIER=1, CI=true

Usage:
    python3 scripts/check_update.py [--json] [--force] [--check-exit] [--timeout 3.0]

Exit codes:
    0   Check completed (or skipped cleanly when opted out / offline)
    10  Update available (only when --check-exit is passed)
    2   Invalid CLI arguments or missing/invalid plugin.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PLUGIN_JSON = ROOT / "plugin.json"
DEFAULT_TTL_HOURS = 24.0
DEFAULT_TIMEOUT_SECS = 3.0
MAX_RESPONSE_BYTES = 256 * 1024
EXIT_UPDATE_AVAILABLE = 10

SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
GITHUB_REPO_URL_RE = re.compile(
    r"^https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)
SAFE_RELEASE_URL_PREFIX = "https://github.com/"
OPT_OUT_VARS = ("CALIPER_NO_UPDATE_CHECK", "NO_UPDATE_NOTIFIER")
TRUTHY = {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class UpdateResult:
    status: str  # "up_to_date" | "update_available" | "skipped" | "offline"
    current_version: str
    latest_version: str | None
    update_available: bool
    release_url: str | None
    checked_at: str
    cached: bool
    reason: str | None = None


@dataclass(frozen=True)
class FetchResponse:
    status: int
    body: bytes
    etag: str | None = None


class _SameHostRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allow redirects only over HTTPS to api.github.com."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname != "api.github.com":
            raise urllib.error.URLError("Blocked unsafe redirect outside api.github.com")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def parse_semver(value: str) -> tuple[int, int, int] | None:
    match = SEMVER_RE.fullmatch(value.strip())
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def extract_repo_slug(plugin_data: dict[str, object]) -> str:
    repo = plugin_data.get("repository")
    url = repo.get("url") if isinstance(repo, dict) else None
    if isinstance(url, str):
        match = GITHUB_REPO_URL_RE.fullmatch(url.strip())
        if match:
            return match.group(1)
    return "monaalpatel/caliper"


def default_cache_path() -> Path:
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "caliper" / "update-check.json"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "caliper" / "update-check.json"
    xdg = os.environ.get("XDG_CACHE_HOME")
    base_dir = Path(xdg) if xdg else Path.home() / ".cache"
    return base_dir / "caliper" / "update-check.json"


def is_opted_out(env: dict[str, str] | os._Environ[str]) -> str | None:
    for var in OPT_OUT_VARS:
        if env.get(var, "").strip().lower() in TRUTHY:
            return f"disabled via {var}"
    if env.get("CI", "").strip().lower() in TRUTHY:
        return "skipped in CI environment"
    return None


def _utc_now_iso(now_ts: float) -> str:
    return dt.datetime.fromtimestamp(now_ts, tz=dt.timezone.utc).replace(microsecond=0).isoformat()


def _safe_release_url(url: object, slug: str, tag: str) -> str:
    fallback = f"https://github.com/{slug}/releases/tag/{tag}"
    if not isinstance(url, str):
        return fallback
    cleaned = url.strip()
    if cleaned.startswith(SAFE_RELEASE_URL_PREFIX):
        return cleaned
    return fallback


def _read_cache(cache_path: Path) -> dict[str, object] | None:
    try:
        raw = cache_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def _write_cache(cache_path: Path, payload: dict[str, object]) -> None:
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=cache_path.parent,
            prefix=".update-check-",
            suffix=".tmp",
            delete=False,
        ) as tmp:
            json.dump(payload, tmp, indent=2)
            tmp.flush()
            tmp_path = Path(tmp.name)
        os.replace(tmp_path, cache_path)
    except OSError:
        return


def github_fetch(
    slug: str,
    current_version: str,
    etag: str | None,
    timeout: float,
) -> FetchResponse:
    if not REPO_SLUG_RE.fullmatch(slug):
        raise ValueError(f"Invalid GitHub repository slug: {slug!r}")
    url = f"https://api.github.com/repos/{slug}/releases/latest"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": f"caliper-update-check/{current_version}",
    }
    if etag:
        headers["If-None-Match"] = etag

    opener = urllib.request.build_opener(_SameHostRedirectHandler())
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = resp.read(MAX_RESPONSE_BYTES + 1)
            if len(body) > MAX_RESPONSE_BYTES:
                raise ValueError("Release response exceeded 256 KiB safety limit")
            return FetchResponse(
                status=int(getattr(resp, "status", 200)),
                body=body,
                etag=resp.headers.get("ETag"),
            )
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return FetchResponse(status=304, body=b"", etag=etag)
        raise


def _build_result(
    current_version: str,
    latest_version: str | None,
    release_url: str | None,
    checked_at: str,
    cached: bool,
    reason: str | None = None,
) -> UpdateResult:
    cur_t = parse_semver(current_version)
    lat_t = parse_semver(latest_version) if latest_version else None
    if cur_t and lat_t and lat_t > cur_t:
        return UpdateResult(
            status="update_available",
            current_version=current_version,
            latest_version=latest_version,
            update_available=True,
            release_url=release_url,
            checked_at=checked_at,
            cached=cached,
            reason=reason,
        )
    return UpdateResult(
        status="up_to_date",
        current_version=current_version,
        latest_version=latest_version,
        update_available=False,
        release_url=release_url,
        checked_at=checked_at,
        cached=cached,
        reason=reason,
    )


def check_for_update(
    *,
    plugin_json: Path = DEFAULT_PLUGIN_JSON,
    cache_path: Path | None = None,
    ttl_hours: float = DEFAULT_TTL_HOURS,
    timeout: float = DEFAULT_TIMEOUT_SECS,
    force: bool = False,
    env: dict[str, str] | os._Environ[str] | None = None,
    now_ts: float | None = None,
    fetcher: Callable[[str, str, str | None, float], FetchResponse] = github_fetch,
) -> UpdateResult:
    env_map = os.environ if env is None else env
    ts = time.time() if now_ts is None else now_ts
    checked_at = _utc_now_iso(ts)
    cache_file = default_cache_path() if cache_path is None else cache_path

    data = json.loads(plugin_json.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("plugin.json must be a JSON object")
    current_version = data.get("version")
    if not isinstance(current_version, str) or parse_semver(current_version) is None:
        raise ValueError(f"Invalid version in plugin.json: {current_version!r}")
    slug = extract_repo_slug(data)

    if not force:
        opt_out_reason = is_opted_out(env_map)
        if opt_out_reason:
            return UpdateResult(
                status="skipped",
                current_version=current_version,
                latest_version=None,
                update_available=False,
                release_url=None,
                checked_at=checked_at,
                cached=False,
                reason=opt_out_reason,
            )

    cached_data = _read_cache(cache_file)
    cached_etag: str | None = None
    if cached_data and cached_data.get("repo") == slug:
        raw_etag = cached_data.get("etag")
        cached_etag = raw_etag if isinstance(raw_etag, str) else None
        cached_ts = cached_data.get("checked_ts")
        cached_latest = cached_data.get("latest_version")
        cached_url = cached_data.get("release_url")
        if (
            not force
            and isinstance(cached_ts, (int, float))
            and (ts - float(cached_ts)) < (ttl_hours * 3600.0)
            and isinstance(cached_latest, str)
            and parse_semver(cached_latest) is not None
        ):
            return _build_result(
                current_version=current_version,
                latest_version=cached_latest,
                release_url=cached_url if isinstance(cached_url, str) else None,
                checked_at=str(cached_data.get("checked_at") or checked_at),
                cached=True,
            )

    try:
        resp = fetcher(slug, current_version, cached_etag, timeout)
    except (OSError, ValueError, urllib.error.URLError) as exc:
        return UpdateResult(
            status="offline",
            current_version=current_version,
            latest_version=None,
            update_available=False,
            release_url=None,
            checked_at=checked_at,
            cached=False,
            reason=f"could not check releases ({type(exc).__name__})",
        )

    if resp.status == 304 and cached_data:
        cached_latest = cached_data.get("latest_version")
        cached_url = cached_data.get("release_url")
        if isinstance(cached_latest, str) and parse_semver(cached_latest) is not None:
            refreshed = {
                "repo": slug,
                "latest_version": cached_latest,
                "release_url": cached_url,
                "etag": resp.etag or cached_etag,
                "checked_ts": ts,
                "checked_at": checked_at,
            }
            _write_cache(cache_file, refreshed)
            return _build_result(
                current_version=current_version,
                latest_version=cached_latest,
                release_url=cached_url if isinstance(cached_url, str) else None,
                checked_at=checked_at,
                cached=True,
                reason="not modified (ETag)",
            )

    try:
        payload = json.loads(resp.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return UpdateResult(
            status="offline",
            current_version=current_version,
            latest_version=None,
            update_available=False,
            release_url=None,
            checked_at=checked_at,
            cached=False,
            reason="invalid release payload",
        )

    if not isinstance(payload, dict) or payload.get("draft") or payload.get("prerelease"):
        return UpdateResult(
            status="up_to_date",
            current_version=current_version,
            latest_version=current_version,
            update_available=False,
            release_url=None,
            checked_at=checked_at,
            cached=False,
            reason="no stable release published",
        )

    raw_tag = payload.get("tag_name")
    if not isinstance(raw_tag, str) or parse_semver(raw_tag) is None:
        return UpdateResult(
            status="offline",
            current_version=current_version,
            latest_version=None,
            update_available=False,
            release_url=None,
            checked_at=checked_at,
            cached=False,
            reason="latest release tag is not valid semver",
        )

    latest_version = raw_tag.lstrip("v")
    release_url = _safe_release_url(payload.get("html_url"), slug, raw_tag)
    new_cache: dict[str, object] = {}
    if cached_data and cached_data.get("repo") == slug:
        for keep_key in ("snoozed_version", "snoozed_until_ts"):
            if keep_key in cached_data:
                new_cache[keep_key] = cached_data[keep_key]
    new_cache.update(
        {
            "repo": slug,
            "latest_version": latest_version,
            "release_url": release_url,
            "etag": resp.etag,
            "checked_ts": ts,
            "checked_at": checked_at,
        }
    )
    _write_cache(cache_file, new_cache)
    return _build_result(
        current_version=current_version,
        latest_version=latest_version,
        release_url=release_url,
        checked_at=checked_at,
        cached=False,
    )


def _format_human(result: UpdateResult, verbose: bool) -> str | None:
    if result.status == "update_available":
        lines = [
            f"Caliper update available: {result.current_version} -> {result.latest_version}",
        ]
        if result.release_url:
            lines.append(f"Release notes: {result.release_url}")
        lines.append("Update: git -C ~/tools/caliper pull  (or re-run install.sh / install.ps1 / npx skills update)")
        return "\n".join(lines)
    if verbose:
        suffix = f" ({result.reason})" if result.reason else ""
        return f"Caliper {result.current_version}: {result.status}{suffix}"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Zero-dependency, opt-in update checker for Caliper."
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache and env opt-outs")
    parser.add_argument("--verbose", action="store_true", help="Print status even when up to date")
    parser.add_argument(
        "--check-exit",
        action="store_true",
        help=f"Exit {EXIT_UPDATE_AVAILABLE} when a newer release is available",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECS,
        help=f"HTTP timeout in seconds (default: {DEFAULT_TIMEOUT_SECS})",
    )
    parser.add_argument(
        "--ttl-hours",
        type=float,
        default=DEFAULT_TTL_HOURS,
        help=f"Cache TTL in hours (default: {DEFAULT_TTL_HOURS})",
    )
    parser.add_argument(
        "--plugin-json",
        type=Path,
        default=DEFAULT_PLUGIN_JSON,
        help="Path to local plugin.json",
    )
    args = parser.parse_args(argv)

    if args.timeout <= 0 or args.ttl_hours < 0:
        print("ERROR: --timeout must be > 0 and --ttl-hours must be >= 0", file=sys.stderr)
        return 2

    try:
        result = check_for_update(
            plugin_json=args.plugin_json,
            ttl_hours=args.ttl_hours,
            timeout=args.timeout,
            force=args.force,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(asdict(result), indent=2))
    else:
        message = _format_human(result, verbose=args.verbose)
        if message:
            print(message)

    if args.check_exit and result.update_available:
        return EXIT_UPDATE_AVAILABLE
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
