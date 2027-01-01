# Changelog

All notable changes to Caliper follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [2.11.0] - 2027-01-01

### Added
- feat: fix Marketplace README, Overwatch Go coverage, init.py, SARIF & reusable CI (#36)

## [2.10.0] - 2026-12-31

### Added
- feat(vscode): add .github/plugin/marketplace.json for Copilot Customizations (#34)

## [2.9.0] - 2026-12-31

### Added
- feat(assets): add animated dark SVGs/PNGs and full dark/light README switching (#32)

### Changed
- fix(vscode): render current banner and loop SVGs as Marketplace PNGs (#31)
- fix(ci): harden publish-vscode.yml workflow_run trigger and tag guard (#29)

## [2.8.1] - 2026-12-31

### Changed
- fix(vscode): pin vsce 4.1.1 and add Marketplace badge to README (#27)

## [2.8.0] - 2026-12-31

### Added
- feat(ci,evals): pin CI actions & install.sh, harden ZIP inventory, add trigger evals (#23)

### Changed
- fix(install): fix CALIPER_REF=main switch, pin install.ps1, label coverage check (#25)

## [2.7.0] - 2026-12-31

### Added
- feat: workflow evidence tools, stack-agnostic skills & standalone-install fixes (#21)

## [2.6.0] - 2026-12-31

### Added
- feat(assets): update hero banner, loop SVGs, and why-caliper animation (#15)
- feat(seo): add GitHub search heading, animated social preview, and Pages site (#12)

### Changed
- fix(docs): fix mobile overflow, add mobile diagram, and match white palette (#17)

## [2.5.0] - 2026-12-29

### Added
- feat: add pre-push overwatch, DESIGN.md tokens, Impeccable detector, HIG profiles, UX copy, motion/CLS, delayed-AI guards, and SkillsBench evals (#10)

## [2.4.0] - 2026-12-29

### Added
- feat(backend): adapt pstack verification, blast-radius, routing, and model-checking workflows (#8)

## [2.3.0] - 2026-12-28

### Added
- **6-host `SessionStart` update hooks** powered by one shared zero-dep engine (`scripts/session_update_hook.py --host antigravity|claude|vscode|devin|cursor|codex`):
  - Auto-active Antigravity root `hooks.json` with inline `metadata.user_markdown` **Yes / No** prompt.
  - Ready-to-drop host adapters under `hooks/claude/hooks.json`, `hooks/vscode/caliper-update.json` (incl. Windows `python` override), `hooks/devin/hooks.v1.json`, `hooks/cursor/hooks.json`, and `hooks/codex/hooks.json`.
- **Safe explicit-consent updater & 24h snooze** (`scripts/update.py`): `--yes` (`git pull --ff-only origin main` on clean `main` checkouts matching `plugin.json` repo only), `--dry-run`, and `--snooze --version X.Y.Z` (newer releases still break through).
- **Universal cross-OS daily + login/boot notifier** (`scripts/notify_update.py`): Linux `cron` (`0 10 * * *` + `@reboot`), macOS `launchd` (`RunAtLoad`), and Windows Task Scheduler (`DAILY` + `ONLOGON`), with notify-only default, `--interactive` clickable Yes/No desktop prompt (injection-safe arg lists / `on run argv` / env vars), and opt-in `--auto-update`.
- **Offline unit tests** (`tests/test_session_update_hook.py`, `tests/test_update.py`, `tests/test_notify_update.py` — suite now **40/40 tests**) and `hooks.json` / all-host validation in `scripts/validate.py`.

### Fixed
- `scripts/check_update.py`: preserve existing `snoozed_version` and `snoozed_until_ts` cache keys when refreshing release metadata for the same repository.

### Changed
- Polished `README.md` with updated module tables, 6-host hook matrix, universal OS notifier docs, complete repository tree, and accurate CI/test counts.

## [2.2.0] - 2026-12-28

### Added
- **Opt-in update checker** (`scripts/check_update.py`, `tests/test_check_update.py`): zero-dependency stdlib checker comparing `plugin.json` against GitHub's latest stable release with strict HTTPS/TLS, redirect host allowlisting (`api.github.com`), 256 KiB cap, 3s timeout, atomic 24h OS cache + `ETag` (`304 Not Modified`), `CALIPER_NO_UPDATE_CHECK=1` / `NO_UPDATE_NOTIFIER=1` / `CI=true` opt-outs, and clean offline fallbacks.
- **Updates & Notifications** section in `README.md` covering GitHub Releases Watch + Atom feed, `check_update.py`, and upgrade commands for every install method.

## [2.1.0] - 2026-12-28

### Added
- **Automated SemVer release workflow** (`.github/workflows/release.yml`, `scripts/release_version.py`, `tests/test_release_version.py`): on merges to `main`, automatically tags and publishes a GitHub Release when `plugin.json` is bumped — or opens/updates a `chore(release): vX.Y.Z` PR from Conventional Commits without bypassing `main` branch protection.
- **Cross-pillar handoffs:** connected `caliper-copy` to Backend mutation states (`pending` / `durable` / `uncertain`) and restore/retention policies; extended `caliper-threat` authorization regression checks to operation-status and replay endpoints; linked `caliper-preprod` Ship Gate to `caliper-audit` (accessibility/visual) and `caliper-verify` (compatibility/migration/durability) evidence tied to the exact release revision/digest.

### Changed
- **Unified Ship Gate verdict policy** across `rules/AGENTS.md` and `caliper-preprod` (`PASS` / `INCOMPLETE` / `BLOCKED` on Critical/High or unresolved blockers) with stage-appropriate migration recovery paths (rollback before cutover; restore/forward fix after).
- **Privacy-aligned audit logging** in `caliper-threat`: allowlisted structured fields by default; sensitive metadata (IP, before/after diffs) only under explicit purpose, access control, and retention policy.
- **HTTP precondition accuracy** in `caliper-api` and `templates/SPEC.md`: distinguished `409 Conflict` (body/app version) from `412 Precondition Failed` (`If-Match`, RFC 9110).
- **Read-only review clarity** in `caliper-review`: read-only audits propose `.caliper/RUNBOOK.md` entries rather than modifying files.

## [2.0.0] - 2026-12-28

### Added
- **`caliper-security`** umbrella router + 6 original synthesized modules (`caliper-secure-code`, `caliper-crypto`, `caliper-threat`, `caliper-pentest`, `caliper-hardening`, `caliper-preprod`) uniting OWASP Top 10:2025, OWASP API Security Top 10 (2023), JWT/OAuth 2.1/CSRF, XSS/`postMessage`/prototype pollution, XXE/uploads/CRLF log safety, CodeGuard, Rust memory safety (`#![forbid(unsafe_code)]`, `clippy`/`rustfmt`/fuzzing), modern cryptography & key zeroization, dual-copy/anti-rollback state hygiene, STRIDE, AI/LLM & agent security (OWASP LLM / MITRE ATLAS), compliance pointers (SOC 2 / ISO 27001 / PCI / GDPR), authorized pentest triage/fix loops (Strix/Shannon), Kubernetes/mTLS/OIDC/SBOM/mobile hardening, Counter-REA/BLA, and the 8-category Ship Gate.
- Zero-dependency static security & pre-production scanner (`skills/caliper-security/caliper-preprod/check_security.py`) scanning Python, JS/TS, Rust, SQL, YAML, Shell, Dockerfile, and `.env` files (secrets, SQLi, shell wrappers, XSS/`insertAdjacentHTML`/`javascript:`, `postMessage` origin, JWT `alg: none`/disabled verify, XXE, K8s privileged containers, Rust `unsafe` without `// SAFETY:` & non-test `.unwrap()`) with JSON output, `--fail-on` thresholds, and explicit `caliper-ignore:` suppressions.
- Unit test suite (`tests/test_check_security.py`) covering clean fixtures, Python/JS/Rust rules, `.env`/`.gitignore`, Dockerfile non-root checks, inline suppressions, and CLI exit codes.
- Starter `skills/caliper-security/templates/SECURITY.md` threat-model & Learned Security Rules template (`.caliper/SECURITY.md`, max 10 rules/category).
- Always-on security & pre-production invariants in `rules/AGENTS.md` and `validate_security_template_and_scanner` checks in `scripts/validate.py`.

### Changed
- Bumped `plugin.json` to `2.0.0` with updated description and 3 suggested prompts spanning Design, Backend, and Security.
- Updated animated hero banners (`Design · Backend · Security live`, version-free), `README.md`, and `THIRD_PARTY_NOTICES.md`.

## [1.3.0] - 2026-12-28

### Added
- **`caliper-backend`** umbrella router + 6 original synthesized modules (`caliper-spec`, `caliper-api`, `caliper-data`, `caliper-runtime`, `caliper-verify`, `caliper-review`) covering spec-driven planning, REST/FastAPI/Pydantic v2 contracts, SQL/ORM/soft-delete/single-snapshot/migration hygiene, lean YAGNI runtime & async safety, evidence-backed verification, and senior code/repo review with the runbook reinforcement loop.
- Starter `skills/caliper-backend/templates/SPEC.md` feature/API/migration contract and `templates/RUNBOOK.md` backend memory template.
- Standardized per-project `.caliper/` folder layout (`.caliper/DESIGN.md`, `.caliper/RUNBOOK.md`, `.caliper/specs/`) to keep repository roots clean.
- Always-on backend invariants in `rules/AGENTS.md` and validation entries in `scripts/validate.py`.
- Opt-in `mantine` MCP copy-paste config snippet in `README.md` (keeps Caliper zero-dependency).

### Changed
- Updated `plugin.json` to `1.3.0`, hero banners (`Design & Backend live`, version number removed), `README.md`, and `THIRD_PARTY_NOTICES.md`.

## [1.2.0] - 2026-12-28

### Added
- Unified **Caliper** geometric emblem (`assets/logo.svg`) uniting all three pillars — Design caliper beam, Security shield cavity, and Backend modular stack.
- Animated, reduced-motion-safe dark/light hero banners (`assets/banner-dark.svg`, `assets/banner-light.svg`, `assets/banner.svg`) and animated reinforcement-loop diagrams (`assets/loop-dark.svg`, `assets/loop-light.svg`).

### Changed
- Redesigned `README.md` with GitHub theme-aware `<picture>` media, compact badges, 3-pillar roadmap overview, collapsible multi-agent install tabs, and crisp developer-tool presentation.
- Updated `plugin.json` to `1.2.0`.

## [1.1.0] - 2026-12-28

### Added
- Automated CI pipeline (`.github/workflows/ci.yml`) testing Python 3.11 & 3.12 with least-privilege permissions.
- Repository validator (`scripts/validate.py`) enforcing `plugin.json` schema, Agent Skills frontmatter rules, progressive-disclosure length, relative links, zero leaks, required OSS files, AA contrast checks, and `DESIGN.md` reinforcement-rule cap.
- Unit test suite (`tests/test_check_hig.py`) covering `check_hig.py` hex parsing, luminance math, `--large`, touch targets, and batch scorecards.
- Open-source community files: `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`, GitHub Issue templates, PR template, and Dependabot config.
- Custom vector banner (`assets/banner.svg`) and redesigned README with badges, quick install for every major agent, prompt recipes, and Mermaid reinforcement-loop diagram.

### Changed
- Updated `plugin.json` to `1.1.0` with `author`, `homepage`, and `repository` metadata.

## [1.0.0] - 2026-12-28

### Added
- Initial standalone release of the **Caliper** design-engineering plugin (`caliper-design` router + 6 original modules: `caliper-craft`, `caliper-motion`, `caliper-copy`, `caliper-audit`, `caliper-systems`, `caliper-prototype`).
- Zero-dependency WCAG contrast & 44×44 tap-target checker (`check_hig.py`).
- Curated aesthetic archetypes (`inspiration.md`), including AA-verified dark and warm-ledger palettes.
- Starter `templates/DESIGN.md` contract with the priority-sorted **Learned Design Rules** reinforcement loop.
- Always-on plugin invariants (`rules/AGENTS.md`) and geometric `assets/logo.svg` mark.
