#!/usr/bin/env python3
"""Zero-dependency pre-push overwatch guard for Git repositories.

Checks outgoing commits + staged/unstaged changes (or all tracked files with --all):
  - Blocked sensitive filenames (.env, private keys, credential dumps, DB snapshots)
  - Merge conflict markers (<<<<<<< / ======= / >>>>>>>)
  - Large accidental files (> 2 MB medium, > 10 MB high)
  - Debug breakpoints (interactive Python debugger calls) in non-test source files
  - Static security scan via sibling caliper-preprod/check_security.py
  - Informational warning when risky source files change without test updates

Exit codes:
  0  PASS        — no findings at or above the configured threshold
  1  BLOCKED     — one or more findings met or exceeded the threshold
  2  INCOMPLETE  — invalid input, non-git target, or incomplete scan coverage
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}
MEDIUM_BYTES = 2 * 1024 * 1024
HIGH_BYTES = 10 * 1024 * 1024

ALLOWED_ENV_TEMPLATES = {
    ".env.example",
    ".env.sample",
    ".env.template",
    ".env.dist",
}

SENSITIVE_BASENAMES = {
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
    "service_account.json",
    ".netrc",
    ".pypirc",
    ".npmrc",
}

SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore")
DB_SUFFIXES = (".sqlite", ".sqlite3", ".db")

TEXT_SUFFIXES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rs", ".go", ".java",
    ".kt", ".rb", ".php", ".cs", ".c", ".h", ".cpp", ".hpp", ".sql", ".yaml",
    ".yml", ".json", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".md", ".txt",
    ".html", ".css", ".scss", ".xml", ".svg",
}

CODE_SUFFIXES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rs", ".go", ".java",
    ".kt", ".rb", ".php", ".cs", ".c", ".h", ".cpp", ".hpp", ".sql",
}

SEC_SCAN_SUFFIXES = CODE_SUFFIXES | {
    ".sh", ".bash", ".yml", ".yaml", ".toml", ".json", ".env",
}
SCOPED_SUBPROCESS_LIMIT = 10

CONFLICT_RE = re.compile(r"^(<{7}|={7}|>{7})(\s|$)")
# Built without literal call tokens so self-scans stay clean.
DEBUG_PY_RE = re.compile(r"\b(?:break" + r"point\(\)|i?pd" + r"b\.set_trace\(\))")

SECURITY_SCANNER = (
    Path(__file__).resolve().parent.parent / "caliper-preprod" / "check_security.py"
)


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
        timeout=30,
    )


def _resolve_base(repo: Path, explicit_base: str | None) -> str | None:
    if explicit_base:
        if explicit_base.startswith("-"):
            raise ValueError(f"Invalid base ref: {explicit_base}")
        proc = _git(repo, "rev-parse", "--verify", explicit_base)
        if proc.returncode != 0:
            raise ValueError(f"Base ref not found: {explicit_base}")
        return explicit_base
    for candidate in ("@{upstream}", "origin/main", "main", "origin/master", "master"):
        proc = _git(repo, "rev-parse", "--verify", candidate)
        if proc.returncode == 0:
            return candidate
    return None


def _split_nul(raw: str) -> list[str]:
    return [entry for entry in raw.split("\0") if entry]


def _collect_files(repo: Path, *, scan_all: bool, base_ref: str | None) -> tuple[list[str], str]:
    if scan_all:
        proc = _git(repo, "ls-files", "-z")
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "git ls-files failed")
        return sorted(set(_split_nul(proc.stdout))), "all"

    files: set[str] = set()
    if base_ref:
        diff_committed = _git(repo, "diff", "--name-only", "--diff-filter=ACMR", "-z", f"{base_ref}...HEAD")
        if diff_committed.returncode == 0:
            files.update(_split_nul(diff_committed.stdout))
    diff_staged = _git(repo, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    if diff_staged.returncode == 0:
        files.update(_split_nul(diff_staged.stdout))
    diff_work = _git(repo, "diff", "--name-only", "--diff-filter=ACMR", "-z")
    if diff_work.returncode == 0:
        files.update(_split_nul(diff_work.stdout))
    untracked = _git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    if untracked.returncode == 0:
        files.update(_split_nul(untracked.stdout))

    scope = f"outgoing({base_ref})" if base_ref else "working-tree"
    return sorted(files), scope


def _is_test_or_eval(rel: str) -> bool:
    parts = Path(rel).parts
    if any(p in {"tests", "test", "evals", "__tests__", "fixtures"} for p in parts):
        return True
    name = Path(rel).name.lower()
    return name.startswith("test_") or name.endswith("_test.py") or ".test." in name or ".spec." in name


def _check_file(repo: Path, rel: str, findings: list[dict[str, Any]]) -> None:
    path = (repo / rel).resolve()
    try:
        path.relative_to(repo)
    except ValueError:
        return
    if not path.is_file() or (repo / rel).is_symlink():
        return

    name = path.name.lower()
    is_test = _is_test_or_eval(rel)

    # 1. Sensitive filenames
    if (name == ".env" or name.startswith(".env.")) and name not in ALLOWED_ENV_TEMPLATES:
        findings.append({
            "rule": "OW-SECRET-FILE",
            "severity": "critical",
            "category": "SEC",
            "location": rel,
            "message": "Environment file may contain secrets; remove from push and add to .gitignore.",
        })
    elif name in SENSITIVE_BASENAMES or name.endswith(SENSITIVE_SUFFIXES):
        findings.append({
            "rule": "OW-KEY-FILE",
            "severity": "critical",
            "category": "SEC",
            "location": rel,
            "message": "Private key or credential file should not be committed or pushed.",
        })
    elif name.endswith(DB_SUFFIXES) and not is_test:
        findings.append({
            "rule": "OW-DB-FILE",
            "severity": "high",
            "category": "DB",
            "location": rel,
            "message": "Database snapshot file outside tests/evals may leak user data.",
        })

    # 2. Large accidental files
    size = path.stat().st_size
    if size >= HIGH_BYTES:
        findings.append({
            "rule": "OW-LARGE-FILE",
            "severity": "high",
            "category": "HYGIENE",
            "location": rel,
            "message": f"File is {size / (1024 * 1024):.1f} MB (>= 10 MB); confirm it belongs in Git.",
        })
    elif size >= MEDIUM_BYTES:
        findings.append({
            "rule": "OW-LARGE-FILE",
            "severity": "medium",
            "category": "HYGIENE",
            "location": rel,
            "message": f"File is {size / (1024 * 1024):.1f} MB (>= 2 MB); consider Git LFS or release assets.",
        })

    # 3. Text scans (conflict markers & debug leftovers)
    if path.suffix.lower() not in TEXT_SUFFIXES and name not in {"dockerfile", "makefile"}:
        return
    if size > HIGH_BYTES:
        return
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return

    lines = text.splitlines()
    for lineno, line in enumerate(lines, start=1):
        if CONFLICT_RE.match(line) and not (is_test and path.suffix.lower() == ".md"):
            findings.append({
                "rule": "OW-CONFLICT-MARKER",
                "severity": "high",
                "category": "CODE",
                "location": f"{rel}:{lineno}",
                "message": "Unresolved Git merge conflict marker.",
            })
            break

    if path.suffix.lower() == ".py" and not is_test:
        for lineno, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            if DEBUG_PY_RE.search(line):
                findings.append({
                    "rule": "OW-DEBUG-BREAKPOINT",
                    "severity": "medium",
                    "category": "CODE",
                    "location": f"{rel}:{lineno}",
                    "message": "Interactive debugger breakpoint left in non-test Python source.",
                })


def _normalize_location(raw: str, repo: Path, fallback: str) -> str:
    if not raw:
        return fallback
    candidate = Path(raw)
    if candidate.is_absolute():
        try:
            return candidate.resolve().relative_to(repo).as_posix()
        except ValueError:
            return raw
    # When check_security.py scans one file path, it may report only the basename.
    if "/" not in raw and fallback and Path(fallback).name == raw:
        return fallback
    return raw


def _run_security_scanner(
    repo: Path, files: list[str], *, scan_all: bool, findings: list[dict[str, Any]]
) -> tuple[bool, int, int, bool]:
    if not SECURITY_SCANNER.is_file():
        return False, 0, 0, True

    changed_set = set(files)
    eligible = [
        rel for rel in files
        if (repo / rel).is_file()
        and ((repo / rel).suffix.lower() in SEC_SCAN_SUFFIXES or (repo / rel).name.lower() == "dockerfile")
    ]
    if not scan_all and not eligible:
        return True, 0, 0, False

    # Avoid O(N) Python subprocess startup overhead on large pushes:
    # scan the repo once when --all or more than SCOPED_SUBPROCESS_LIMIT files changed.
    use_repo_scan = scan_all or len(eligible) > SCOPED_SUBPROCESS_LIMIT
    targets = [(str(repo), "")] if use_repo_scan else [(str(repo / rel), rel) for rel in eligible]

    total_scanned = 0
    generic_only_count = 0
    scanner_error = False
    all_ok = True
    for target, rel_hint in targets:
        try:
            proc = subprocess.run(
                [sys.executable, str(SECURITY_SCANNER), target, "--json"],
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
                timeout=60,
            )
        except subprocess.TimeoutExpired:
            all_ok = False
            scanner_error = True
            continue
        if proc.returncode not in (0, 1, 2) or not proc.stdout.strip():
            all_ok = False
            scanner_error = True
            continue
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            all_ok = False
            scanner_error = True
            continue

        skipped = payload.get("skipped") if isinstance(payload.get("skipped"), dict) else {}
        file_generic = int(skipped.get("generic_only_files", 0))
        files_scanned = int(payload.get("files_scanned", payload.get("scanned_files", 0)))
        generic_only_count += file_generic
        real_error_keys = (
            "unreadable_directories",
            "unreadable_files",
            "oversized_files",
            "binary_files",
            "undecodable_files",
        )
        if proc.returncode == 2 or payload.get("coverage_incomplete"):
            all_ok = False
            if (
                files_scanned == 0
                or not file_generic
                or any(skipped.get(k) for k in real_error_keys)
            ):
                scanner_error = True

        for item in payload.get("findings", []):
            raw_loc = str(item.get("file", item.get("location", "")))
            loc = _normalize_location(raw_loc, repo, rel_hint)
            if use_repo_scan and not scan_all:
                loc_path = loc.split(":", 1)[0]
                if loc_path not in changed_set:
                    continue
            findings.append({
                "rule": item.get("rule_id") or item.get("rule") or "SEC-SCAN",
                "severity": str(item.get("severity", "medium")).lower(),
                "category": item.get("category", "SEC"),
                "location": loc,
                "message": item.get("message", "Security scanner finding."),
            })
        total_scanned += int(payload.get("files_scanned", payload.get("scanned_files", 0)))
    return all_ok, total_scanned, generic_only_count, scanner_error


def _check_missing_tests(files: list[str], scan_all: bool) -> list[str]:
    if scan_all or not files:
        return []
    touched_code = [
        rel for rel in files
        if Path(rel).suffix.lower() in CODE_SUFFIXES
        and not _is_test_or_eval(rel)
        and Path(rel).name != "check_prepush.py"
    ]
    if not touched_code:
        return []
    has_tests = any(_is_test_or_eval(rel) for rel in files)
    if has_tests:
        return []
    return [f"{len(touched_code)} source file(s) changed with no matching test updates."]


def _split_location(raw: str) -> tuple[str, int | None]:
    if ":" in raw:
        head, tail = raw.rsplit(":", 1)
        if tail.isdigit() and head:
            return head, int(tail)
    return raw, None


def _to_sarif(
    findings: list[dict[str, Any]],
    *,
    scanner_error: bool,
    generic_only_count: int,
) -> dict[str, Any]:
    rules_by_id: dict[str, dict[str, Any]] = {}
    results: list[dict[str, Any]] = []
    for item in findings:
        rule_id = str(item.get("rule", "OW-CHECK"))
        message = str(item.get("message", "Overwatch finding."))
        severity = str(item.get("severity", "medium")).lower()
        uri, line = _split_location(str(item.get("location", "")))
        rules_by_id.setdefault(
            rule_id,
            {"id": rule_id, "shortDescription": {"text": message}},
        )
        phys: dict[str, Any] = {"artifactLocation": {"uri": uri}}
        if line is not None and line >= 1:
            phys["region"] = {"startLine": line}
        results.append(
            {
                "ruleId": rule_id,
                "level": "error" if severity in {"critical", "high"} else "warning",
                "message": {"text": message},
                "locations": [{"physicalLocation": phys}],
            }
        )
    notifications: list[dict[str, Any]] = []
    if generic_only_count:
        notifications.append(
            {
                "level": "warning",
                "message": {
                    "text": (
                        f"Partial coverage: {generic_only_count} source file(s) checked for "
                        "secrets/credentials/markers only; language-specific security rules are not implemented."
                    )
                },
            }
        )
    if scanner_error:
        notifications.append(
            {
                "level": "error",
                "message": {"text": "check_security.py did not complete; security scan coverage is incomplete."},
            }
        )
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "caliper-overwatch",
                        "rules": [rules_by_id[k] for k in sorted(rules_by_id)],
                    }
                },
                "invocations": [
                    {
                        "executionSuccessful": not scanner_error,
                        "toolExecutionNotifications": notifications,
                    }
                ],
                "results": results,
            }
        ],
    }


def _format_human(report: dict[str, Any]) -> str:
    lines = [
        f"OVERWATCH: {report['verdict']} (scope: {report['scope']}, head: {report['head']})",
        f"Checked: {report['files_checked']} file(s) | Threshold: {report['fail_on']}",
    ]
    if report["findings"]:
        lines.append("Findings:")
        for item in report["findings"]:
            lines.append(
                f"  [{item['severity'].upper()}] {item['rule']} {item['location']}: {item['message']}"
            )
    if report["notes"]:
        lines.append("Notes:")
        for note in report["notes"]:
            lines.append(f"  - {note}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".", help="Path to Git repository (default: .)")
    parser.add_argument("--base", default=None, help="Base Git ref to diff against (default: upstream/main)")
    parser.add_argument("--all", action="store_true", dest="scan_all", help="Scan all tracked files")
    parser.add_argument("--fail-on", choices=("critical", "high", "medium"), default="high")
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Exit 0 with verdict PARTIAL when the only gap is generic-only language coverage (still fails on findings and real scan errors)",
    )
    fmt_group = parser.add_mutually_exclusive_group()
    fmt_group.add_argument("--json", action="store_true", help="Emit JSON report")
    fmt_group.add_argument("--sarif", action="store_true", help="Emit SARIF 2.1.0 report")
    args = parser.parse_args(argv[1:])

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Target directory not found: {repo}", file=sys.stderr)
        return 2

    inside = _git(repo, "rev-parse", "--is-inside-work-tree")
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        print(f"Not a Git repository: {repo}", file=sys.stderr)
        return 2

    head_proc = _git(repo, "rev-parse", "--short", "HEAD")
    head = head_proc.stdout.strip() if head_proc.returncode == 0 else "unborn"

    try:
        base_ref = None if args.scan_all else _resolve_base(repo, args.base)
        files, scope = _collect_files(repo, scan_all=args.scan_all, base_ref=base_ref)
    except (ValueError, RuntimeError) as exc:
        print(f"Overwatch setup error: {exc}", file=sys.stderr)
        return 2

    findings: list[dict[str, Any]] = []
    for rel in files:
        _check_file(repo, rel, findings)

    sec_ok, _, generic_only_count, scanner_error = _run_security_scanner(
        repo, files, scan_all=args.scan_all, findings=findings
    )
    notes = _check_missing_tests(files, args.scan_all)
    if generic_only_count:
        notes.append(
            f"{generic_only_count} source file(s) checked for secrets/credentials/markers only; "
            "language-specific security rules are not implemented for those extensions."
        )
    if scanner_error:
        notes.append("check_security.py did not complete; security scan coverage is incomplete.")

    threshold = SEVERITY_RANK[args.fail_on]
    blocking = [f for f in findings if SEVERITY_RANK.get(f["severity"], 0) >= threshold]

    if blocking:
        verdict = "BLOCKED"
        exit_code = 1
    elif scanner_error:
        verdict = "INCOMPLETE"
        exit_code = 2
    elif generic_only_count:
        if args.allow_partial:
            verdict = "PARTIAL"
            exit_code = 0
        else:
            verdict = "INCOMPLETE"
            exit_code = 2
    else:
        verdict = "PASS"
        exit_code = 0

    report = {
        "verdict": verdict,
        "scope": scope,
        "head": head,
        "fail_on": args.fail_on,
        "files_checked": len(files),
        "security_scan_ok": sec_ok,
        "partial_coverage": bool(generic_only_count),
        "partial_allowed": args.allow_partial,
        "blocking_count": len(blocking),
        "findings": findings,
        "notes": notes,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    elif args.sarif:
        print(json.dumps(_to_sarif(findings, scanner_error=scanner_error, generic_only_count=generic_only_count), indent=2))
    else:
        print(_format_human(report))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
