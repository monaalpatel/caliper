#!/usr/bin/env python3
"""Zero-dependency static security & pre-production scanner for Caliper.

Scans Python, JS/TS, Rust, SQL, YAML, Shell, Dockerfile, and .env files for
high-signal security and ship-readiness blockers.

Usage:
    check_security.py <path> [--json] [--fail-on critical|high|medium]

Exit codes:
    0  Scan completed with no findings at or above --fail-on (default: high)
    1  One or more findings at or above the threshold
    2  Invalid arguments or target, or incomplete scan coverage
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path

SEVERITY_RANK = {"critical": 3, "high": 2, "medium": 1}

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "target",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".next",
    ".turbo",
    "coverage",
}

MAX_FILE_BYTES = 2 * 1024 * 1024
REAL_SCAN_ERRORS = {
    "unreadable_directories",
    "unreadable_files",
    "oversized_files",
    "binary_files",
    "undecodable_files",
}
SCAN_ERRORS = REAL_SCAN_ERRORS | {"generic_only_files"}

GENERIC_CODE_EXTS = {
    ".go",
    ".java",
    ".kt",
    ".rb",
    ".php",
    ".cs",
    ".c",
    ".h",
    ".cpp",
    ".hpp",
}

CODE_EXTS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".rs",
    ".sql",
    ".sh",
    ".bash",
    ".yml",
    ".yaml",
    ".toml",
    ".json",
    ".env",
} | GENERIC_CODE_EXTS

TEST_DIR_NAMES = {"tests", "test", "__tests__", "spec", "benches", "fixtures"}

IGNORE_RE = re.compile(r"caliper-ignore:\s*([A-Z0-9,\s-]+)")

# Patterns constructed to avoid self-matching secret scanners on this file.
_PK_START = "BEGIN " + "(?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?" + "PRIVATE " + "KEY"
_GHP = r"\bgh" + r"p_[A-Za-z0-9]{20,}\b"
_GH_PAT = r"\bgithub_" + r"pat_[A-Za-z0-9_]{22,}\b"
_SK_KEY = r"\bsk" + r"-[A-Za-z0-9_-]{20,}\b"
_AWS_KEY = r"\bAK" + r"IA[0-9A-Z]{16}\b"

_PLACEHOLDER_WORDS = re.compile(
    r"(?:example|changeme|change_me|placeholder|dummy|your[_-]|<[^>]+>|"
    r"xxx+|\*{3,}|TODO|replace[_-]?me|not[_-]?a[_-]?secret|sample|mock|fake|env\.)",
    re.I,
)

CRITICAL_TOKEN_PATTERNS = [
    ("SEC001", "SEC", "Hardcoded private key block", re.compile(_PK_START)),
    ("SEC002", "SEC", "Possible hardcoded API token", re.compile(f"(?:{_GHP}|{_GH_PAT}|{_SK_KEY}|{_AWS_KEY})")),
]

CRED_ASSIGN_RE = re.compile(
    r"""(?ix)
    \b(?:password|passwd|secret|secret_key|api_key|apikey|access_token|auth_token|private_key)\b
    \s*[:=]\s*
    (["'])([^"'\r\n]{8,})\1
    """
)
DB_URL_CRED_RE = re.compile(
    r"""(?i)\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?|amqps?)://"""
    r"""[^/\s:@"'`]*:([^/\s@"'`]{4,})@[^/\s"'`]+"""
)

PY_EXTS = {".py"}
JS_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
RS_EXTS = {".rs"}
SHELL_EXTS = {".sh", ".bash"}
YAML_EXTS = {".yml", ".yaml"}

SQL_INTERP_PATTERNS = [
    (PY_EXTS, re.compile(r"""\.execute\(\s*f["'].{0,80}\b(?:SELECT|INSERT|UPDATE|DELETE|WHERE)\b""", re.I)),
    (PY_EXTS, re.compile(r"""\.execute\(\s*["'].{0,80}\b(?:SELECT|INSERT|UPDATE|DELETE)\b.{0,80}["']\s*(?:\+|%\s|\.format\()""", re.I)),
    (RS_EXTS, re.compile(r"""sqlx::query(?:_as)?\(\s*&?\s*format!\(""", re.I)),
    (JS_EXTS, re.compile(r"""\.(?:query|execute)\(\s*`[^`]*\b(?:SELECT|INSERT|UPDATE|DELETE)\b[^`]*\$\{""", re.I)),
]

SUBPROCESS_SHELL_RE = re.compile(r"""subprocess\.\w+\([^)]*shell\s*=\s*True""")
OS_SYSTEM_RE = re.compile(r"""\bos\.system\s*\(""")
EVAL_EXEC_PY_RE = re.compile(r"""(?<![.\w])(?:eval|exec)\s*\(""")
EVAL_JS_RE = re.compile(r"""(?<![.\w])(?:eval|new\s+Function)\s*\(""")
NODE_CHILD_PROC_RE = re.compile(r"""\bchild_process\.(?:exec|execSync)\s*\(""")
NODE_EXEC_CALL_RE = re.compile(r"""(?<![.\w])(?:exec|execSync)\s*\(""")
PICKLE_LOAD_RE = re.compile(r"""\b(?:pickle|marshal|cPickle)\.loads?\s*\(""")
XSS_SINK_RE = re.compile(r"""(?:dangerouslySetInnerHTML|\.innerHTML\s*=|\.outerHTML\s*=|document\.write\s*\()""")
JS_URI_SINK_RE = re.compile(r"""(?:insertAdjacentHTML\s*\(|["']javascript:\s*[^"']*["'])""", re.I)
RS_SHELL_CMD_RE = re.compile(r"""Command::new\s*\(\s*["'](?:sh|bash|zsh|dash|cmd|cmd\.exe|powershell)["']\s*\)""")
TLS_DISABLE_RE = re.compile(r"""(?:verify\s*=\s*False|danger_accept_invalid_certs\s*\(\s*true\s*\)|rejectUnauthorized\s*:\s*false)""")
JWT_INSECURE_RE = re.compile(r"""(?:verify_signature["']?\s*[:=]\s*False|algorithms\s*=\s*\[[^\]]*["']none["']|insecure_disable_signature_validation)""", re.I)
XXE_PARSE_RE = re.compile(r"""\b(?:ET|ElementTree|lxml\.etree|etree)\.(?:parse|fromstring)\s*\(""")
K8S_PRIV_RE = re.compile(r"""^\s*(?:privileged\s*:\s*true|allowPrivilegeEscalation\s*:\s*true|runAsUser\s*:\s*0)\b""", re.I)
POSTMESSAGE_LISTENER_RE = re.compile(r"""addEventListener\s*\(\s*["']message["']""")

WEAK_CRYPTO_RE = re.compile(r"""(?:\bhashlib\.(?:md5|sha1)\s*\(|\b(?:MD5|SHA1|DES|ARC4|RC4)\.new\s*\(|\bcreateHash\s*\(\s*["'](?:md5|sha1)["'])""", re.I)
YAML_LOAD_RE = re.compile(r"""\byaml\.load\s*\(""")
YAML_SAFE_RE = re.compile(r"""(?:SafeLoader|CSafeLoader|BaseLoader|safe_load)""")
RS_UNSAFE_RE = re.compile(r"""\bunsafe\s*\{""")
RS_SAFETY_RE = re.compile(r"""//\s*SAFETY\s*:""")
RS_UNWRAP_RE = re.compile(r"""\.(?:unwrap|expect)\s*\(""")
MARKER_RE = re.compile(r"""(?:(?:#|//|/\*)\s*)(TODO|FIXME|HACK|XXX)\b""")
PRNG_RE = re.compile(r"""(?:Math\.random\s*\(|\brandom\.(?:random|randint|choice|choices|randrange)\s*\()""")
PRNG_SENSITIVE_RE = re.compile(r"""\b(?:token|secret|password|passwd|otp|nonce|salt|key|session|csrf|auth|pin|code)\b""", re.I)
HTTP_URL_RE = re.compile(r"""\bhttp://(?!(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\]|www\.w3\.org|schemas\.|example\.com|example\.org|xml\.org|apache\.org|xmlns))([A-Za-z0-9.-]+)""", re.I)
CORS_WILDCARD_RE = re.compile(r"""(?:allow_origins\s*=\s*\[\s*["']\*["']\s*\]|origin\s*:\s*["']\*["'])""")
CORS_CREDS_RE = re.compile(r"""(?:allow_credentials\s*=\s*True|credentials\s*:\s*true)""")


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    category: str
    file: str
    line: int
    message: str


@dataclass
class ScanCoverage:
    files_scanned: int = 0
    skipped: Counter[str] = field(default_factory=Counter)

    @property
    def has_real_errors(self) -> bool:
        return self.files_scanned == 0 or bool(REAL_SCAN_ERRORS.intersection(self.skipped))

    @property
    def has_generic_only(self) -> bool:
        return bool(self.skipped.get("generic_only_files"))

    @property
    def incomplete(self) -> bool:
        return self.has_real_errors or self.has_generic_only


def _is_test_path(rel_path: Path) -> bool:
    parts_lower = {p.lower() for p in rel_path.parts}
    if parts_lower & TEST_DIR_NAMES:
        return True
    name = rel_path.name.lower()
    return (
        name.startswith("test_")
        or name.endswith(("_test.py", "_test.rs", "_test.go", ".test.js", ".test.ts", ".test.tsx", ".spec.js", ".spec.ts", ".spec.tsx"))
    )


def _line_ignored(line: str, rule_id: str) -> bool:
    match = IGNORE_RE.search(line)
    if not match:
        return False
    ids = {token.strip() for token in match.group(1).split(",") if token.strip()}
    return "ALL" in ids or rule_id in ids


def _is_comment_line(line: str, ext: str) -> bool:
    stripped = line.lstrip()
    if ext in PY_EXTS or ext in SHELL_EXTS or ext in YAML_EXTS or ext in {".toml", ".rb"}:
        return stripped.startswith("#")
    if ext == ".php":
        return stripped.startswith(("//", "/*", "*", "#"))
    if ext in JS_EXTS or ext in RS_EXTS or ext in GENERIC_CODE_EXTS:
        return stripped.startswith(("//", "/*", "*"))
    if ext == ".sql":
        return stripped.startswith("--")
    return False


def _is_dockerfile(path: Path) -> bool:
    name = path.name
    return name == "Dockerfile" or name.startswith("Dockerfile.") or name.endswith(".Dockerfile")


def _should_scan_file(path: Path) -> bool:
    if _is_dockerfile(path):
        return True
    if path.name.startswith(".env"):
        return path.name not in {".env.example", ".env.sample", ".env.template"}
    return path.suffix.lower() in CODE_EXTS


def _iter_files(target: Path, coverage: ScanCoverage) -> Iterator[Path]:
    if target.is_file():
        yield target
        return
    for directory, subdirs, filenames in os.walk(
        target, onerror=lambda _error: coverage.skipped.update(["unreadable_directories"])
    ):
        excluded = SKIP_DIRS.intersection(subdirs)
        if excluded:
            coverage.skipped["excluded_directories"] += len(excluded)
        subdirs[:] = sorted(name for name in subdirs if name not in excluded)
        for name in sorted(filenames):
            path = Path(directory) / name
            if not _should_scan_file(path):
                coverage.skipped["unsupported_files"] += 1
                continue
            try:
                if not stat.S_ISREG(path.stat().st_mode):
                    coverage.skipped["unsupported_files"] += 1
                    continue
            except OSError:
                coverage.skipped["unreadable_files"] += 1
                continue
            yield path


def _read_text(path: Path, coverage: ScanCoverage) -> str | None:
    try:
        with path.open("rb") as source:
            raw = source.read(MAX_FILE_BYTES + 1)
    except OSError:
        coverage.skipped["unreadable_files"] += 1
        return None
    if len(raw) > MAX_FILE_BYTES:
        coverage.skipped["oversized_files"] += 1
        return None
    if b"\x00" in raw:
        coverage.skipped["binary_files"] += 1
        return None
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        coverage.skipped["undecodable_files"] += 1
        return None


def _scan_dockerfile(rel_str: str, text: str, findings: list[Finding]) -> None:
    last_user: str | None = None
    last_user_line = 1
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if re.match(r"^USER\s+", stripped, re.I):
            last_user = stripped.split(None, 1)[1].strip()
            last_user_line = lineno
    if last_user is None and not _line_ignored(text, "DEP101"):
        findings.append(
            Finding("DEP101", "high", "DEPLOY", rel_str, 1, "Dockerfile has no non-root USER instruction")
        )
    elif last_user and last_user.split(":", 1)[0].lower() in {"root", "0"}:
        findings.append(
            Finding("DEP101", "high", "DEPLOY", rel_str, last_user_line, "Dockerfile final USER runs as root")
        )


def _check_env_gitignore(target: Path, findings: list[Finding], coverage: ScanCoverage) -> None:
    if not target.is_dir():
        return
    if not (target / ".env").is_file():
        return
    gitignore = target / ".gitignore"
    ignored = False
    if gitignore.is_file():
        text = _read_text(gitignore, coverage)
        if text is None:
            return
        for raw_line in text.splitlines():
            entry = raw_line.strip()
            if entry in {".env", ".env*", "*.env", "/.env"}:
                ignored = True
                break
    if not ignored:
        findings.append(
            Finding(
                "SEC105",
                "high",
                "SEC",
                ".env",
                1,
                ".env file exists in root without a matching .gitignore rule",
            )
        )


def _add(
    findings: list[Finding],
    line: str,
    rule_id: str,
    severity: str,
    category: str,
    rel_str: str,
    lineno: int,
    message: str,
) -> None:
    if _line_ignored(line, rule_id):
        return
    findings.append(Finding(rule_id, severity, category, rel_str, lineno, message))


def scan_path(target: Path, coverage: ScanCoverage | None = None) -> list[Finding]:
    if coverage is None:
        coverage = ScanCoverage()
    findings: list[Finding] = []
    base = target if target.is_dir() else target.parent
    _check_env_gitignore(target, findings, coverage)

    for path in _iter_files(target, coverage):
        rel = path.relative_to(base)
        rel_str = rel.as_posix()
        text = _read_text(path, coverage)
        if text is None:
            continue
        if not text.strip():
            coverage.skipped["empty_files"] += 1
            continue
        coverage.files_scanned += 1

        if _is_dockerfile(path):
            _scan_dockerfile(rel_str, text, findings)
            continue

        ext = path.suffix.lower()
        if ext in GENERIC_CODE_EXTS:
            # Generic rules run (secrets, credentials, markers), but language-specific rules do not.
            coverage.skipped["generic_only_files"] += 1
        is_test = _is_test_path(rel)
        is_self = path.resolve() == Path(__file__).resolve()
        lines = text.splitlines()

        # File-level CORS wildcard + credentials check
        if not is_test and not is_self and (ext in PY_EXTS or ext in JS_EXTS):
            if CORS_WILDCARD_RE.search(text) and CORS_CREDS_RE.search(text):
                for idx, ln in enumerate(lines, start=1):
                    if CORS_WILDCARD_RE.search(ln):
                        _add(findings, ln, "SEC103", "high", "SEC", rel_str, idx, "CORS wildcard origin combined with credentials enabled")
                        break

        # File-level postMessage origin check in JS/TS
        if not is_test and not is_self and ext in JS_EXTS:
            if POSTMESSAGE_LISTENER_RE.search(text) and ".origin" not in text:
                for idx, ln in enumerate(lines, start=1):
                    if POSTMESSAGE_LISTENER_RE.search(ln):
                        _add(findings, ln, "SEC203", "medium", "SEC", rel_str, idx, "postMessage listener missing event.origin validation")
                        break

        in_rust_cfg_test = False
        for lineno, line in enumerate(lines, start=1):
            # Secrets & tokens apply to all scanned files (skip self)
            if not is_self:
                for rule_id, category, msg, regex in CRITICAL_TOKEN_PATTERNS:
                    if regex.search(line):
                        _add(findings, line, rule_id, "critical", category, rel_str, lineno, msg)

            if ext in RS_EXTS and re.match(r"\s*#\[cfg\(test\)\]", line):
                in_rust_cfg_test = True

            # Skip rule checks on pure comment lines except ship-blocker markers
            if _is_comment_line(line, ext):
                if not is_test and not is_self and MARKER_RE.search(line):
                    _add(findings, line, "CODE202", "medium", "CODE", rel_str, lineno, "Unresolved TODO/FIXME/HACK/XXX marker in production code")
                continue

            if is_self:
                continue

            # Hardcoded credential string assignments (skip tests & .env.example)
            if not is_test and ext not in {".md"}:
                cred_match = CRED_ASSIGN_RE.search(line)
                if cred_match:
                    val = cred_match.group(2)
                    if not _PLACEHOLDER_WORDS.search(val) and not val.startswith(("$", "{", "os.", "env")):
                        _add(findings, line, "SEC003", "critical", "SEC", rel_str, lineno, "Possible hardcoded credential or secret assignment")
                db_match = DB_URL_CRED_RE.search(line)
                if db_match:
                    pwd = db_match.group(1)
                    if not _PLACEHOLDER_WORDS.search(pwd) and not pwd.startswith(("$", "{", "%", "<")):
                        _add(findings, line, "SEC011", "critical", "SEC", rel_str, lineno, "Possible hardcoded credentials in connection URL")

            # SQL string formatting / interpolation
            for exts, sql_re in SQL_INTERP_PATTERNS:
                if ext in exts and sql_re.search(line):
                    _add(findings, line, "SEC004", "critical", "SEC", rel_str, lineno, "Potential SQL injection via dynamic string construction")

            # Python checks
            if ext in PY_EXTS:
                if SUBPROCESS_SHELL_RE.search(line) or OS_SYSTEM_RE.search(line):
                    _add(findings, line, "SEC005", "critical", "SEC", rel_str, lineno, "Shell command execution risk (use argument list with shell=False)")
                if not is_test and EVAL_EXEC_PY_RE.search(line):
                    _add(findings, line, "SEC006", "critical", "SEC", rel_str, lineno, "Dynamic code execution via eval()/exec()")
                if PICKLE_LOAD_RE.search(line):
                    _add(findings, line, "SEC006", "critical", "SEC", rel_str, lineno, "Unsafe deserialization via pickle/marshal")
                if YAML_LOAD_RE.search(line) and not YAML_SAFE_RE.search(line):
                    _add(findings, line, "SEC102", "high", "SEC", rel_str, lineno, "yaml.load() without SafeLoader")
                if XXE_PARSE_RE.search(line) and "defusedxml" not in text and "resolve_entities=False" not in line:
                    _add(findings, line, "SEC107", "high", "SEC", rel_str, lineno, "Unsafe XML parsing (use defusedxml or disable entity resolution)")

            # JS/TS checks
            if ext in JS_EXTS:
                if XSS_SINK_RE.search(line):
                    _add(findings, line, "SEC007", "critical", "SEC", rel_str, lineno, "DOM XSS sink (sanitize or use safe text rendering)")
                if JS_URI_SINK_RE.search(line):
                    _add(findings, line, "SEC009", "critical", "SEC", rel_str, lineno, "insertAdjacentHTML or javascript: URI XSS sink")
                if not is_test and EVAL_JS_RE.search(line):
                    _add(findings, line, "SEC006", "critical", "SEC", rel_str, lineno, "Dynamic code execution via eval()/new Function()")
                if NODE_CHILD_PROC_RE.search(line) or ("child_process" in text and NODE_EXEC_CALL_RE.search(line)):
                    _add(findings, line, "SEC005", "critical", "SEC", rel_str, lineno, "Shell command execution via child_process exec/execSync (use execFile/spawn with argument array)")

            # Rust checks
            if ext in RS_EXTS:
                if RS_SHELL_CMD_RE.search(line):
                    _add(findings, line, "SEC010", "critical", "SEC", rel_str, lineno, "Shell wrapper Command::new() risk (invoke target binary directly with .arg())")
                if RS_UNSAFE_RE.search(line):
                    window = "\n".join(lines[max(0, lineno - 4) : lineno])
                    if not RS_SAFETY_RE.search(window):
                        _add(findings, line, "SEC104", "high", "SEC", rel_str, lineno, "Rust unsafe block missing nearby '// SAFETY:' justification")
                if not is_test and not in_rust_cfg_test and RS_UNWRAP_RE.search(line):
                    _add(findings, line, "CODE201", "medium", "CODE", rel_str, lineno, "Rust .unwrap()/.expect() in non-test code (prefer '?' or explicit error handling)")

            # JWT signature verification disabled (Python, JS/TS, Rust)
            if ext in (PY_EXTS | JS_EXTS | RS_EXTS) and JWT_INSECURE_RE.search(line):
                _add(findings, line, "SEC106", "high", "SEC", rel_str, lineno, "JWT signature verification disabled or 'none' algorithm allowed")

            # Kubernetes privileged container / root UID in YAML
            if ext in YAML_EXTS and K8S_PRIV_RE.search(line):
                _add(findings, line, "SEC108", "high", "DEPLOY", rel_str, lineno, "Privileged container, privilege escalation, or root UID in YAML manifest")

            # TLS verification disabled (Python, JS/TS, Rust)
            if ext in (PY_EXTS | JS_EXTS | RS_EXTS) and TLS_DISABLE_RE.search(line):
                _add(findings, line, "SEC008", "critical", "SEC", rel_str, lineno, "TLS certificate verification disabled")

            # Weak crypto / hashing
            if ext in (PY_EXTS | JS_EXTS) and WEAK_CRYPTO_RE.search(line):
                _add(findings, line, "SEC101", "high", "SEC", rel_str, lineno, "Weak hash or cipher (use SHA-256/SHA-3, Argon2id, or AES-256-GCM)")

            # Weak PRNG near security-sensitive identifiers
            if not is_test and ext in (PY_EXTS | JS_EXTS) and PRNG_RE.search(line) and PRNG_SENSITIVE_RE.search(line):
                _add(findings, line, "SEC201", "medium", "SEC", rel_str, lineno, "Non-cryptographic PRNG used near security-sensitive variable (use secrets/crypto)")

            # Plaintext non-loopback HTTP URLs in non-test code
            if not is_test and ext in (PY_EXTS | JS_EXTS | RS_EXTS | YAML_EXTS):
                if HTTP_URL_RE.search(line):
                    _add(findings, line, "SEC202", "medium", "SEC", rel_str, lineno, "Plaintext http:// endpoint detected (prefer https://)")

            # Inline trailing ship-blocker marker
            if not is_test and MARKER_RE.search(line):
                _add(findings, line, "CODE202", "medium", "CODE", rel_str, lineno, "Unresolved TODO/FIXME/HACK/XXX marker in production code")

    findings.sort(key=lambda f: (-SEVERITY_RANK[f.severity], f.file, f.line, f.rule_id))
    return findings


def _summarize(findings: list[Finding]) -> dict[str, int]:
    counts = {"critical": 0, "high": 0, "medium": 0}
    for f in findings:
        counts[f.severity] += 1
    return counts


def _to_sarif(findings: list[Finding], coverage: ScanCoverage) -> dict[str, object]:
    rules_by_id: dict[str, dict[str, object]] = {}
    results: list[dict[str, object]] = []
    for f in findings:
        rules_by_id.setdefault(
            f.rule_id,
            {"id": f.rule_id, "shortDescription": {"text": f.message}},
        )
        results.append(
            {
                "ruleId": f.rule_id,
                "level": "error" if f.severity in {"critical", "high"} else "warning",
                "message": {"text": f.message},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": f.file},
                            "region": {"startLine": max(1, f.line)},
                        }
                    }
                ],
            }
        )
    notifications: list[dict[str, object]] = []
    if coverage.has_generic_only:
        notifications.append(
            {
                "level": "warning",
                "message": {
                    "text": (
                        f"Partial coverage: {coverage.skipped['generic_only_files']} file(s) checked for "
                        "secrets, credentials, and markers only; language-specific rules are not implemented."
                    )
                },
            }
        )
    if coverage.has_real_errors:
        detail = ", ".join(
            f"{k}={coverage.skipped[k]}" for k in sorted(REAL_SCAN_ERRORS) if coverage.skipped.get(k)
        )
        text = (
            f"Scan incomplete ({detail})."
            if detail
            else "Scan incomplete: no nonempty source files scanned."
        )
        notifications.append({"level": "error", "message": {"text": text}})
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "caliper-security",
                        "rules": [rules_by_id[k] for k in sorted(rules_by_id)],
                    }
                },
                "invocations": [
                    {
                        "executionSuccessful": not coverage.has_real_errors,
                        "toolExecutionNotifications": notifications,
                    }
                ],
                "results": results,
            }
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Caliper zero-dependency static security & pre-production scanner."
    )
    parser.add_argument("path", help="File or directory to scan")
    fmt_group = parser.add_mutually_exclusive_group()
    fmt_group.add_argument("--json", action="store_true", help="Emit JSON output")
    fmt_group.add_argument("--sarif", action="store_true", help="Emit SARIF 2.1.0 output")
    parser.add_argument(
        "--fail-on",
        choices=("critical", "high", "medium"),
        default="high",
        help="Minimum severity that triggers exit code 1 (default: high)",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Exit 0 with status PARTIAL when the only gap is generic-only language coverage (still fails on findings and real scan errors)",
    )
    args = parser.parse_args(argv)

    target = Path(args.path).expanduser().resolve()
    if not target.exists():
        print(f"ERROR: path does not exist: {target}", file=sys.stderr)
        return 2
    if not (target.is_file() or target.is_dir()):
        print("ERROR: target must be a regular file or directory", file=sys.stderr)
        return 2

    coverage = ScanCoverage()
    findings = scan_path(target, coverage)
    counts = _summarize(findings)
    threshold = SEVERITY_RANK[args.fail_on]
    blocking = [f for f in findings if SEVERITY_RANK[f.severity] >= threshold]
    if blocking:
        status, exit_code = "BLOCKED", 1
    elif coverage.has_real_errors:
        status, exit_code = "INCOMPLETE", 2
    elif coverage.has_generic_only:
        if args.allow_partial:
            status, exit_code = "PARTIAL", 0
        else:
            status, exit_code = "INCOMPLETE", 2
    else:
        status, exit_code = "PASS", 0

    if args.json:
        payload = {
            "target": target.name,
            "fail_on": args.fail_on,
            "summary": counts,
            "blocking": len(blocking),
            "status": status,
            "files_scanned": coverage.files_scanned,
            "skipped": dict(coverage.skipped),
            "coverage_incomplete": coverage.incomplete,
            "partial_allowed": args.allow_partial,
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
        return exit_code
    if args.sarif:
        print(json.dumps(_to_sarif(findings, coverage), indent=2))
        return exit_code

    print(
        f"Caliper Security Scan: {target.name} | "
        f"critical={counts['critical']} high={counts['high']} medium={counts['medium']} | "
        f"fail-on={args.fail_on} | files_scanned={coverage.files_scanned}"
    )
    if coverage.skipped:
        print("Skipped: " + ", ".join(f"{reason}={count}" for reason, count in sorted(coverage.skipped.items())))
    if coverage.has_generic_only:
        print(
            f"Partial coverage: {coverage.skipped['generic_only_files']} file(s) checked for "
            "secrets/credentials/markers only (no language-specific rules)."
        )
    if coverage.has_real_errors:
        print("Coverage incomplete: no nonempty source files scanned or some selected inputs could not be scanned.")
    if findings:
        for f in findings:
            print(f"  [{f.severity.upper():8s}] {f.rule_id} {f.file}:{f.line} — {f.message}")
    print(f"RESULT: {status}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
