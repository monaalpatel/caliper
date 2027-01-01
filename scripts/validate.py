#!/usr/bin/env python3
"""Zero-dependency validator for the Caliper plugin & Agent Skills repository.

Checks:
  1. Required open-source community & legal files exist.
  2. plugin.json strictly matches the Antigravity plugin schema.
  3. SVG assets parse cleanly as well-formed XML.
  4. rules/AGENTS.md has no YAML frontmatter.
  5. Every SKILL.md obeys the Agent Skills spec:
     - UTF-8 without BOM, valid YAML frontmatter block
     - name: lowercase [a-z0-9-], <= 64 chars, matches parent directory
     - description: present, <= 1,024 chars
     - concise progressive-disclosure length (<= 500 lines)
  6. All relative Markdown links resolve to existing files inside the repo.
  7. No accidental local paths or hardcoded secret markers.
  8. templates/DESIGN.md reinforcement cap (<= 10 rules per category) and
     AA contrast (>= 4.5:1) for its default light & dark text tokens.
  9. check_hig.py CLI runs cleanly (pass, fail, --large, target, batch).
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_PLUGIN_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

REQUIRED_FILES = [
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CHANGELOG.md",
    ".gitignore",
    "plugin.json",
    ".github/plugin/marketplace.json",
    "assets/logo.svg",
    "assets/banner.svg",
    "rules/AGENTS.md",
    "hooks.json",
    "hooks/claude/hooks.json",
    "hooks/vscode/caliper-update.json",
    "hooks/devin/hooks.v1.json",
    "hooks/cursor/hooks.json",
    "hooks/codex/hooks.json",
    "scripts/check_update.py",
    "scripts/notify_update.py",
    "scripts/release_version.py",
    "scripts/session_update_hook.py",
    "scripts/update.py",
    "skills/caliper-design/SKILL.md",
    "skills/caliper-design/init.py",
    "skills/caliper-design/templates/DESIGN.md",
    "skills/caliper-design/caliper-audit/check_hig.py",
    "skills/caliper-design/caliper-audit/check_ui.py",
    "skills/caliper-design/caliper-craft/compare_interactions.py",
    "skills/caliper-backend/SKILL.md",
    "skills/caliper-backend/caliper-spec/check_impact_trace.py",
    "skills/caliper-backend/templates/SPEC.md",
    "skills/caliper-backend/templates/RUNBOOK.md",
    "skills/caliper-security/SKILL.md",
    "skills/caliper-security/caliper-hardening/inspect_release_zip.py",
    "skills/caliper-security/templates/SECURITY.md",
    "skills/caliper-security/caliper-preprod/check_security.py",
]

# Simple leak/hygiene patterns (avoid triggering on this script itself)
FORBIDDEN_PATTERNS = [
    (re.compile(r"/home/[A-Za-z0-9_-]+/"), "absolute Linux home path"),
    (re.compile(r"/Users/[A-Za-z0-9_-]+/"), "absolute macOS home path"),
    (re.compile(r"\b[A-Za-z]:\\\\Users\\\\"), "absolute Windows user path"),
    (re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"), "GitHub personal access token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "API key pattern"),
    (re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"), "private key block"),
]

# Skip placeholder examples and this validator file when scanning
LEAK_SCAN_SKIP = {
    Path("scripts/validate.py"),
    Path("README.md"),  # contains generic ~/tools/caliper examples
}


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("missing opening '---' YAML frontmatter line")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("missing closing '---' YAML frontmatter line")
    raw_fm = text[4:end]
    body = text[end + 5 :]
    fields: dict[str, str] = {}
    current_key: str | None = None
    for line in raw_fm.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            key, val = line.split(":", 1)
            current_key = key.strip()
            fields[current_key] = val.strip().strip('"').strip("'")
        elif current_key and line.startswith((" ", "\t")):
            fields[current_key] = (fields[current_key] + " " + line.strip()).strip()
    return fields, body


def validate_required_files(errors: list[str]) -> None:
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required file: {rel}")


def validate_plugin_json(errors: list[str]) -> None:
    path = ROOT / "plugin.json"
    if not path.is_file():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"plugin.json invalid JSON: {exc}")
        return
    if not isinstance(data, dict):
        errors.append("plugin.json must be a JSON object")
        return

    extra = sorted(set(data.keys()) - ALLOWED_PLUGIN_FIELDS)
    if extra:
        errors.append(f"plugin.json has unsupported top-level fields: {extra}")

    name = data.get("name", "")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]+", name):
        errors.append(f"plugin.json 'name' must be lowercase kebab-case, got {name!r}")

    desc = data.get("description", "")
    if not isinstance(desc, str) or len(desc.strip()) < 10:
        errors.append("plugin.json 'description' must be at least 10 characters")

    version = data.get("version", "")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        errors.append(f"plugin.json 'version' should be semver x.y.z, got {version!r}")

    logo = data.get("logo")
    if isinstance(logo, str):
        if logo.startswith(("http://", "https://", "/")):
            errors.append(f"plugin.json 'logo' must be a relative path, got {logo!r}")
        elif not (ROOT / logo).is_file():
            errors.append(f"plugin.json 'logo' target does not exist: {logo}")
        elif Path(logo).suffix.lower() not in {".svg", ".png", ".jpg", ".jpeg", ".webp"}:
            errors.append(f"plugin.json 'logo' has unsupported extension: {logo}")

    prompts = data.get("suggestedPrompts")
    if prompts is not None:
        if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3):
            errors.append("plugin.json 'suggestedPrompts' must contain 1 to 3 entries")
        elif any(not isinstance(p, str) or not p.strip() for p in prompts):
            errors.append("plugin.json 'suggestedPrompts' entries must be non-empty strings")

    mkt_path = ROOT / ".github" / "plugin" / "marketplace.json"
    if mkt_path.is_file():
        try:
            mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f".github/plugin/marketplace.json invalid JSON: {exc}")
        else:
            plugins = mkt.get("plugins")
            match = [p for p in plugins if isinstance(p, dict) and p.get("name") == name] if isinstance(plugins, list) else []
            if not match:
                errors.append(".github/plugin/marketplace.json missing entry for plugin 'caliper'")
            elif match[0].get("version") != version:
                errors.append(
                    f".github/plugin/marketplace.json version {match[0].get('version')!r} != plugin.json {version!r}"
                )


def validate_svgs(errors: list[str]) -> None:
    for svg in sorted((ROOT / "assets").glob("*.svg")):
        raw = svg.read_text(encoding="utf-8", errors="replace")
        if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", raw, re.I):
            errors.append(f"Forbidden DOCTYPE/ENTITY declaration in {svg.relative_to(ROOT)}")
            continue
        try:
            ET.fromstring(raw)  # caliper-ignore: SEC107
        except ET.ParseError as exc:
            errors.append(f"Invalid SVG XML in {svg.relative_to(ROOT)}: {exc}")


def validate_rules(errors: list[str]) -> None:
    rules = ROOT / "rules" / "AGENTS.md"
    if not rules.is_file():
        return
    raw = rules.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("rules/AGENTS.md contains a UTF-8 BOM")
    text = raw.decode("utf-8")
    if text.startswith("---"):
        errors.append("rules/AGENTS.md must not include YAML frontmatter")


def validate_skills(errors: list[str]) -> int:
    skills = sorted((ROOT / "skills").rglob("SKILL.md"))
    if not skills:
        errors.append("No SKILL.md files found under skills/")
        return 0

    for sk in skills:
        rel = sk.relative_to(ROOT)
        raw = sk.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel}: contains UTF-8 BOM")
            continue
        text = raw.decode("utf-8")
        try:
            fields, _ = _parse_frontmatter(text)
        except ValueError as exc:
            errors.append(f"{rel}: {exc}")
            continue

        name = fields.get("name", "")
        desc = fields.get("description", "")
        if not name:
            errors.append(f"{rel}: missing 'name' in frontmatter")
        else:
            if not re.fullmatch(r"[a-z0-9-]+", name):
                errors.append(f"{rel}: invalid skill name {name!r} (expected [a-z0-9-]+)")
            if len(name) > 64:
                errors.append(f"{rel}: skill name exceeds 64 chars ({len(name)})")
            if name != sk.parent.name:
                errors.append(f"{rel}: name {name!r} != directory name {sk.parent.name!r}")

        if not desc:
            errors.append(f"{rel}: missing 'description' in frontmatter")
        elif len(desc) > 1024:
            errors.append(f"{rel}: description exceeds 1,024 chars ({len(desc)})")

        line_count = len(text.splitlines())
        if line_count > 500:
            errors.append(f"{rel}: exceeds 500-line progressive-disclosure limit ({line_count})")

    return len(skills)


def validate_markdown_links(errors: list[str]) -> int:
    md_files = sorted(
        p for p in ROOT.rglob("*.md") if ".git" not in p.parts
    )
    link_re = re.compile(r"\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    for md in md_files:
        rel_md = md.relative_to(ROOT)
        text = md.read_text(encoding="utf-8")
        # Strip fenced code blocks before scanning links
        stripped = re.sub(r"```.*?```", "", text, flags=re.S)
        for target in link_re.findall(stripped):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0].split("?", 1)[0]
            if not target_path:
                continue
            resolved = (md.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"{rel_md}: broken relative link -> {target}")
            elif ROOT not in resolved.parents and resolved != ROOT:
                errors.append(f"{rel_md}: link escapes repository root -> {target}")
    return len(md_files)


def validate_no_leaks(errors: list[str]) -> None:
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT)
        if rel in LEAK_SCAN_SKIP:
            continue
        if path.suffix.lower() not in {".md", ".json", ".yml", ".yaml", ".py", ".svg", ".txt", ""}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for regex, label in FORBIDDEN_PATTERNS:
            if regex.search(text):
                errors.append(f"{rel}: detected {label}")


def validate_design_template_and_hig(errors: list[str]) -> None:
    design_md = ROOT / "skills" / "caliper-design" / "templates" / "DESIGN.md"
    documented_pairs = []
    if design_md.is_file():
        text = design_md.read_text(encoding="utf-8")
        # The bundled front matter uses JSON syntax within YAML so default
        # token validation remains available without the optional Google CLI.
        try:
            _, token_block, _ = text.split("---\n", 2)
            colors = json.loads(token_block)["colors"]
            for theme in ("light", "dark"):
                palette = colors[theme]
                for role in ("primary", "secondary", "muted"):
                    documented_pairs.append((f"{theme}-{role}", palette[f"text-{role}"], palette["surface"]))
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f"templates/DESIGN.md: invalid starter token front matter: {exc}")
        # Enforce max 10 bullet rules under each '### ' subsection of Learned Design Rules
        if "## 4. Learned Design Rules" in text:
            tail = text.split("## 4. Learned Design Rules", 1)[1]
            sections = re.split(r"\n###\s+", tail)[1:]
            for sec in sections:
                heading = sec.splitlines()[0].strip()
                bullets = re.findall(r"^- \*\*\[", sec, flags=re.M)
                if len(bullets) > 10:
                    errors.append(
                        f"templates/DESIGN.md '{heading}' exceeds 10-rule cap ({len(bullets)})"
                    )

    checker = ROOT / "skills" / "caliper-design" / "caliper-audit" / "check_hig.py"
    if not checker.is_file():
        return

    # Load module to verify default template token contrast directly
    spec = importlib.util.spec_from_file_location("check_hig", checker)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    default_pairs = documented_pairs + [
        ("warm-primary", "#35302A", "#FAF8F5"),
        ("warm-secondary", "#6D675F", "#FAF8F5"),
        ("warm-muted", "#767068", "#FAF8F5"),
        ("warm-teal-text", "#0D6E67", "#FAF8F5"),
        ("warm-teal-cta", "#FFFFFF", "#0D6E67"),
        ("warm-terracotta-text", "#9C4F24", "#FAF8F5"),
        ("warm-success-text", "#065F46", "#FAF8F5"),
        ("warm-danger-text", "#991B1B", "#FAF8F5"),
        ("warm-dark-primary", "#F5F0E8", "#1C1917"),
        ("warm-dark-secondary", "#B8B0A4", "#1C1917"),
    ]
    for label, fg, bg in default_pairs:
        try:
            ok, ratio, threshold = mod.check_contrast(fg, bg, large=False)
        except (AttributeError, ValueError) as exc:
            errors.append(f"Token pair '{label}' is invalid: {exc}")
            continue
        if not ok:
            errors.append(f"Token pair '{label}' ({fg} on {bg}) failed AA: {ratio:.2f}:1 < {threshold}:1")

    # CLI smoke checks (pass, fail, --large, target, batch)
    smoke = [
        ([sys.executable, str(checker), "contrast", "#0D6E67", "#FAF8F5"], 0),
        ([sys.executable, str(checker), "contrast", "#8E8E93", "#FFFFFF"], 1),
        ([sys.executable, str(checker), "contrast", "#D4534A", "#FAF8F5", "--large"], 0),
        ([sys.executable, str(checker), "target", "44", "44"], 0),
        ([sys.executable, str(checker), "target", "32", "32"], 1),
    ]
    for cmd, expected_rc in smoke:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != expected_rc:
            errors.append(f"check_hig.py {' '.join(cmd[2:])} exited {proc.returncode}, expected {expected_rc}")

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(
            {
                "checks": [
                    {"type": "contrast", "name": "ok", "fg": "#111318", "bg": "#FFFFFF"},
                    {"type": "target", "name": "small", "w": 32, "h": 32},
                ]
            },
            tmp,
        )
        tmp_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            [sys.executable, str(checker), "batch", str(tmp_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 1:
            errors.append(f"check_hig.py batch expected exit 1, got {proc.returncode}")
        payload = json.loads(proc.stdout)
        if payload.get("score") != 90:
            errors.append(f"check_hig.py batch expected score 90, got {payload}")
    finally:
        tmp_path.unlink(missing_ok=True)


def validate_security_template_and_scanner(errors: list[str]) -> None:
    sec_md = ROOT / "skills" / "caliper-security" / "templates" / "SECURITY.md"
    if sec_md.is_file():
        text = sec_md.read_text(encoding="utf-8")
        if "## 4. Learned Security Rules" in text:
            tail = text.split("## 4. Learned Security Rules", 1)[1]
            sections = re.split(r"\n###\s+", tail)[1:]
            for sec in sections:
                heading = sec.splitlines()[0].strip()
                bullets = re.findall(r"^- \*\*\[", sec, flags=re.M)
                if len(bullets) > 10:
                    errors.append(
                        f"templates/SECURITY.md '{heading}' exceeds 10-rule cap ({len(bullets)})"
                    )

    scanner = ROOT / "skills" / "caliper-security" / "caliper-preprod" / "check_security.py"
    if not scanner.is_file():
        return

    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        (tmp_root / "ok.py").write_text("VALUE = 42\n", encoding="utf-8")
        proc_ok = subprocess.run(
            [sys.executable, str(scanner), str(tmp_root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc_ok.returncode != 0:
            errors.append(f"check_security.py clean smoke check exited {proc_ok.returncode}")
        else:
            payload = json.loads(proc_ok.stdout)
            if payload.get("status") != "PASS":
                errors.append(f"check_security.py clean smoke check unexpected payload: {payload}")

        (tmp_root / "bad.py").write_text("import requests\nrequests.get('https://x', " + "verify=" + "False)\n", encoding="utf-8")
        proc_bad = subprocess.run(
            [sys.executable, str(scanner), str(tmp_root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc_bad.returncode != 1:
            errors.append(f"check_security.py finding smoke check exited {proc_bad.returncode}, expected 1")


def validate_hooks(errors: list[str]) -> None:
    hooks_path = ROOT / "hooks.json"
    if not hooks_path.is_file():
        return
    raw = hooks_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("hooks.json contains a UTF-8 BOM")
        return
    try:
        data = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"hooks.json invalid JSON: {exc}")
        return
    if not isinstance(data, dict) or not data:
        errors.append("hooks.json must be a non-empty JSON object")
        return
    for name, spec in data.items():
        if not isinstance(spec, dict):
            errors.append(f"hooks.json entry '{name}' must be an object")
            continue
        for event, handlers in spec.items():
            if event == "enabled":
                continue
            if not isinstance(handlers, list):
                errors.append(f"hooks.json '{name}.{event}' must be a list")
                continue
            for handler in handlers:
                if not isinstance(handler, dict) or not isinstance(handler.get("command"), str):
                    errors.append(f"hooks.json '{name}.{event}' handler missing string 'command'")
                timeout = handler.get("timeout") if isinstance(handler, dict) else None
                if timeout is not None and (not isinstance(timeout, int) or timeout <= 0 or timeout > 60):
                    errors.append(f"hooks.json '{name}.{event}' timeout must be 1..60s")

    # Validate optional host hook adapters (valid JSON, no BOM)
    for rel in (
        "hooks/claude/hooks.json",
        "hooks/vscode/caliper-update.json",
        "hooks/devin/hooks.v1.json",
        "hooks/cursor/hooks.json",
        "hooks/codex/hooks.json",
    ):
        hp = ROOT / rel
        if not hp.is_file():
            continue
        raw_h = hp.read_bytes()
        if raw_h.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel} contains a UTF-8 BOM")
            continue
        try:
            obj = json.loads(raw_h.decode("utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel} invalid JSON: {exc}")
            continue
        if rel == "hooks/devin/hooks.v1.json":
            if not isinstance(obj, dict) or not isinstance(obj.get("SessionStart"), list):
                errors.append(f"{rel} missing top-level 'SessionStart' list")
        elif not isinstance(obj, dict) or not isinstance(obj.get("hooks"), dict):
            errors.append(f"{rel} missing top-level 'hooks' object")

    hook_script = ROOT / "scripts" / "session_update_hook.py"
    if hook_script.is_file():
        env = {"PATH": "", "CALIPER_NO_UPDATE_CHECK": "1"}
        for host in ("antigravity", "claude", "vscode", "devin", "cursor", "codex"):
            proc = subprocess.run(
                [sys.executable, str(hook_script), "--host", host],
                input="{}",
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            if proc.returncode != 0:
                errors.append(f"session_update_hook.py --host {host} exited {proc.returncode}: {proc.stderr}")
            elif host != "codex":
                try:
                    payload = json.loads(proc.stdout)
                    if not isinstance(payload, dict):
                        errors.append(f"session_update_hook.py --host {host} stdout must be a JSON object")
                except json.JSONDecodeError as exc:
                    errors.append(f"session_update_hook.py --host {host} emitted invalid JSON: {exc}")


def main() -> int:
    errors: list[str] = []
    validate_required_files(errors)
    validate_plugin_json(errors)
    validate_svgs(errors)
    validate_rules(errors)
    validate_hooks(errors)
    skill_count = validate_skills(errors)
    md_count = validate_markdown_links(errors)
    validate_no_leaks(errors)
    validate_design_template_and_hig(errors)
    validate_security_template_and_scanner(errors)

    if errors:
        print("CALIPER VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"CALIPER VALIDATION PASSED: {skill_count} skills, {md_count} markdown files, "
        "plugin.json, SVGs, AA tokens, zero leaks, check_hig.py & check_security.py CLIs all OK."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
