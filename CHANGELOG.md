# Changelog

All notable changes to Caliper follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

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
