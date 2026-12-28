# Changelog

All notable changes to Caliper follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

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
