<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg" />
    <img src="assets/banner.svg" alt="Caliper — Precision skills for AI coding agents: Design, Backend, Security" width="100%" />
  </picture>
</p>

<p align="center">
  <a href="https://github.com/monall-patel/caliper/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/monall-patel/caliper/ci.yml?branch=main&style=flat-square&label=CI&color=0D6E67" alt="CI" /></a>
  <a href="https://github.com/monall-patel/caliper/releases/latest"><img src="https://img.shields.io/github/v/release/monall-patel/caliper?style=flat-square&color=1E293B" alt="Latest release" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1E293B?style=flat-square" alt="MIT License" /></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/spec-Agent%20Skills-38BDF8?style=flat-square&labelColor=1E293B" alt="Agent Skills Spec" /></a>
  <img src="https://img.shields.io/badge/deps-0-1E293B?style=flat-square" alt="Zero Dependencies" />
</p>

<p align="center">
  <a href="#why-caliper">Why</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#modules">Modules</a> ·
  <a href="#reinforcement-loop">Reinforcement Loop</a> ·
  <a href="#cli-checker">CLI</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#contributing">Contributing</a>
</p>

---

**Caliper** is a lightweight, open-source **engineering plugin for AI coding agents** — built around one unified standard spanning **Design**, **Backend**, and **Security**.

Instead of dumping 40 overlapping skill folders into every repository, Caliper ships a tiny, conflict-free router (`< 200 KB`), executable WCAG verification, CI validation, and a `DESIGN.md` reinforcement loop that learns from every correction.

<p align="center">
  <img src="assets/logo.svg" alt="Caliper emblem — Design caliper beam, Security shield cavity, Backend modular stack" width="64" height="64" />
  <br />
  <sub><strong>Design</strong> (calibrated caliper beam) &nbsp;·&nbsp; <strong>Security</strong> (negative-space shield) &nbsp;·&nbsp; <strong>Backend</strong> (3-layer modular stack)</sub>
</p>

---

## Why Caliper

| Typical Skill Pile | Caliper |
| :--- | :--- |
| 30–40 overlapping folders (`~8 MB`, 100k+ words) | **1 router + 6 focused modules (`< 200 KB`)** |
| Conflicting styling, copy, and motion advice | **Single coherent design-engineering standard** |
| Mistakes repeated on every new chat | **`DESIGN.md` Learned Design Rules writeback loop** |
| Eyeballed contrast & touch-target guesses | **`check_hig.py` exact WCAG math & CI exit codes** |
| Broken links, BOMs, and silent truncation | **GitHub Actions validating every PR (Python 3.11 & 3.12)** |

---

## Install

<details open>
<summary><strong>Antigravity — Global Plugin (macOS / Linux, recommended)</strong></summary>

Active across every repository you open:

```bash
git clone https://github.com/monall-patel/caliper.git ~/tools/caliper
mkdir -p ~/.gemini/config/plugins
ln -s ~/tools/caliper ~/.gemini/config/plugins/caliper
```

Open **Customizations → Plugins** in Antigravity and enable **Caliper**.

</details>

<details>
<summary><strong>Antigravity — Global Plugin (Windows PowerShell)</strong></summary>

```powershell
git clone https://github.com/monall-patel/caliper.git "$HOME\tools\caliper"
New-Item -ItemType Directory -Force "$HOME\.gemini\config\plugins" | Out-Null
Copy-Item -Recurse "$HOME\tools\caliper" "$HOME\.gemini\config\plugins\caliper"
```

</details>

<details>
<summary><strong>Antigravity — Single Repository</strong></summary>

```bash
mkdir -p .agents/plugins
cp -r ~/tools/caliper .agents/plugins/caliper
```

</details>

<details>
<summary><strong>Claude Code · Codex · Cursor · Gemini CLI</strong></summary>

Every `SKILL.md` obeys the open [Agent Skills](https://agentskills.io) format (clean YAML frontmatter, zero BOM, `<= 500` lines):

```bash
mkdir -p .agents/skills
cp -r ~/tools/caliper/skills/caliper-design .agents/skills/caliper-design
```

Reference `skills/caliper-design/SKILL.md` (and optionally `rules/AGENTS.md`) from `AGENTS.md`, `CLAUDE.md`, or `.cursor/rules/`.

</details>

<details>
<summary><strong>Updating</strong></summary>

```bash
cd ~/tools/caliper && git pull
```

If you copied instead of symlinking, re-copy into your plugin or `.agents/skills/` folder.

</details>

---

## Quick Start

1. **Drop the 1-page design contract** into your project root:
   ```bash
   cp ~/tools/caliper/skills/caliper-design/templates/DESIGN.md ./DESIGN.md
   ```
2. **Set your direction in 6 short lines** — product, archetype (from [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md)), character, world, moments, signature, and single accent color.
3. **Prompt your agent** using one of the recipes below. It reads `DESIGN.md`, loads only the narrow module needed, verifies contrast and layout, and writes new lessons back.

### Prompt Recipes

| Goal | Copy-Paste Prompt | Modules |
| :--- | :--- | :--- |
| **Build a screen** | `Use caliper-design to build the billing view following DESIGN.md.` | `craft` → `copy` → `systems` |
| **Remove AI slop** | `Run caliper-craft on this page and fix spacing, neutrals, type, and icons.` | `craft` + `copy` |
| **Tune or cut motion** | `Use caliper-motion to refine this modal and sidebar. Cut unnecessary motion.` | `motion` |
| **Tighten UX copy** | `Run a quantified caliper-copy audit on src/pages/ as Before -> After.` | `copy` |
| **Ship-readiness audit** | `Audit this view with caliper-audit: check_hig.py, worst-case data, CLS, mobile.` | `audit` |
| **Rams critique** | `Score this UI against Dieter Rams (0-3 each) with a NEW/REFINE/REDESIGN verdict.` | `audit` |
| **Complex React UI** | `Design this searchable data grid and form with caliper-systems and Mantine MCP.` | `systems` |
| **Explore options** | `Use caliper-prototype to build 3 distinct layouts behind a dev-only switcher.` | `prototype` |

---

## Modules

All design modules live inside [`skills/caliper-design/`](skills/caliper-design/) behind one lightweight router so your agent reads only what the task requires.

| Module | What It Enforces |
| :--- | :--- |
| **[`caliper-craft`](skills/caliper-design/caliper-craft/SKILL.md)** | Direction setting, 4px grid, quiet tinted neutrals, 3 text roles, chrome-only Liquid Glass (+ reduced-transparency fallback), optical typography, RTL logical properties, anti-slop ban list, and **7 AA-verified aesthetic archetypes** in [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md). |
| **[`caliper-motion`](skills/caliper-design/caliper-motion/SKILL.md)** | Usage-frequency gate (zero animation on 100+/day keyboard actions), compositor-only properties (`transform`, `opacity`), damped springs, velocity handoff, 1:1 gestures, interruptibility, choreography, frame-budget diagnostics, and subtraction audits. |
| **[`caliper-copy`](skills/caliper-design/caliper-copy/SKILL.md)** | Strip explanatory sentences, specific verb + object actions, empty/error/destructive/permission formulas, 8–12 word scannability, quantified Before → After audits, and live hook/token guardrails (`placeholder=" "`, `{tokens}`). |
| **[`caliper-audit`](skills/caliper-design/caliper-audit/SKILL.md)** | WCAG 2.2 Level A/AA `Scan → Fix → Verify`, severity tiers, Dieter Rams 0–3 critique, visual-proof posture, realistic worst-case data stress testing, CLS prevention, mobile-native capability queries, field-tested production lessons, and [`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py). |
| **[`caliper-systems`](skills/caliper-design/caliper-systems/SKILL.md)** | Cross-project Mantine MCP reference workflow, `project > global > defaults` token precedence, explicit `z-index` ladder (`1` → `1200`), compound components, forms, comboboxes, virtualized grids, calendars, toasts, and RTL testing. |
| **[`caliper-prototype`](skills/caliper-design/caliper-prototype/SKILL.md)** | Pre-build UI research, 2–3 genuinely distinct live variants behind a dev-only switcher, plus optional React Native/Expo and Swift 6 platform rules. |

---

## Reinforcement Loop

Every project gets sharper over time instead of repeating the same design mistakes:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/loop-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/loop-light.svg" />
    <img src="assets/loop-dark.svg" alt="Caliper reinforcement loop: Read DESIGN.md, Build with caliper-design, Audit + check_hig.py, Write back rule" width="100%" />
  </picture>
</p>

Rules in `DESIGN.md` stay sharp by policy: **max 10 priority-sorted rules per category**, superseded items pruned, repeated mechanical rules promoted into lint checks or shared tokens.

---

## CLI Checker

[`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py) is a zero-dependency Python 3 tool for measurable WCAG contrast and HIG touch-target verification. Exits `0` on pass, `1` on any failure.

```bash
# Normal text contrast (WCAG AA >= 4.5:1)
python3 skills/caliper-design/caliper-audit/check_hig.py contrast "#0D6E67" "#FAF8F5"
# Contrast Ratio: 5.75:1 (min 4.5:1) [PASS]

# Large text / UI icons (>= 3.0:1)
python3 skills/caliper-design/caliper-audit/check_hig.py contrast "#D4534A" "#FAF8F5" --large
# Contrast Ratio: 3.86:1 (min 3.0:1) [PASS]

# Touch target (HIG >= 44x44)
python3 skills/caliper-design/caliper-audit/check_hig.py target 32 32
# Tap Target: 32x32 (min 44x44) [FAIL]

# Batch scorecard (starts at 100, -10 per violation)
python3 skills/caliper-design/caliper-audit/check_hig.py batch audit.json
```

<details>
<summary><strong>Sample <code>audit.json</code></strong></summary>

```json
{
  "checks": [
    { "type": "contrast", "name": "body-light", "fg": "#111318", "bg": "#FFFFFF" },
    { "type": "contrast", "name": "heading-large", "fg": "#4B5563", "bg": "#FFFFFF", "large": true },
    { "type": "target", "name": "primary-cta", "w": 160, "h": 44 }
  ]
}
```

</details>

---

## Automated Quality Gates

Every push and pull request runs [`scripts/validate.py`](scripts/validate.py) and [`tests/test_check_hig.py`](tests/test_check_hig.py) across **Python 3.11 & 3.12** via [GitHub Actions](.github/workflows/ci.yml) (`permissions: contents: read`):

- **Manifest & assets:** strict `plugin.json` schema, extension checks, XML validation for every SVG in `assets/`.
- **Agent Skills spec:** zero BOM, valid frontmatter, `name == folder`, `[a-z0-9-]`, length caps, `<= 500` lines.
- **Link & leak hygiene:** every relative Markdown link resolves inside the repo; zero secrets or local paths.
- **Design math:** `DESIGN.md` 10-rule cap enforced; **16 default light/dark/warm-ledger color pairs** pass WCAG AA (`>= 4.5:1`); `check_hig.py` CLI and unit tests pass.

Run locally before opening a PR:

```bash
python3 scripts/validate.py && python3 -m unittest discover -s tests -v
```

---

## Repository Structure

```text
caliper/
├── .github/                  # CI workflow, Dependabot, Issue & PR templates
├── assets/                   # Unified logo + animated dark/light banner & loop SVGs
├── rules/AGENTS.md           # Always-on invariants while plugin is enabled
├── scripts/validate.py       # Spec, link, leak, SVG, token & cap validator
├── skills/caliper-design/    # Router, 6 modules, DESIGN.md template & check_hig.py
├── tests/test_check_hig.py   # Unit tests for check_hig.py
├── plugin.json               # Antigravity plugin manifest
├── LICENSE                   # MIT License
├── THIRD_PARTY_NOTICES.md    # CC BY 4.0 & MIT attributions
├── CONTRIBUTING.md · CODE_OF_CONDUCT.md · SECURITY.md · CHANGELOG.md
```

---

## Roadmap

Caliper is built so sibling engineering packs drop cleanly into `skills/`:

| Pack | Status | Scope |
| :--- | :--- | :--- |
| **`caliper-design`** | **Shipped (`v1.2.0`)** | Apple HIG, Liquid Glass, 120fps motion, UX copy, WCAG/CLS audit, React systems |
| **`caliper-backend`** | Planned | API contracts, migrations, RBAC boundaries, idempotency, verification workflows |
| **`caliper-security`** | Planned | Secure-by-default coding, crypto/auth hygiene, triage & remediation loops |

---

## Contributing & License

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). Report security or prompt-injection issues privately via [`SECURITY.md`](SECURITY.md).

- Code, scripts, manifests, and original structure: **[MIT License](LICENSE)**.
- Third-party design-engineering influences (including `unslop` under **CC BY 4.0** and `apple-hig-expert` under **MIT**, plus Apple HIG, Dieter Rams, W3C WCAG 2.2, Emil Kowalski, and Mantine): **[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)**.
