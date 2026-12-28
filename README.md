<p align="center">
  <img src="assets/banner.svg" alt="Caliper — Precision design-engineering skills for AI coding agents" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/monall-patel/caliper/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/monall-patel/caliper/ci.yml?branch=main&style=flat-square&label=CI&color=0D6E67" alt="CI Status" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1E293B?style=flat-square" alt="MIT License" /></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.1.0-1E293B?style=flat-square" alt="Version 1.1.0" /></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/spec-Agent%20Skills-38BDF8?style=flat-square&labelColor=1E293B" alt="Agent Skills Spec" /></a>
  <img src="https://img.shields.io/badge/dependencies-0-1E293B?style=flat-square" alt="Zero Dependencies" />
</p>

<p align="center">
  <a href="#why-caliper">Why Caliper</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#modules">Modules</a> ·
  <a href="#reinforcement-loop">Reinforcement Loop</a> ·
  <a href="#cli-checker">CLI Checker</a> ·
  <a href="#contributing">Contributing</a>
</p>

---

**Caliper** is an open-source, lightweight **design-engineering plugin** for AI coding agents. It gives agents Apple HIG rigor, Liquid Glass material discipline, Dieter Rams critique, WCAG 2.2 accessibility, fluid 120fps motion, zero-fluff UX copy, React component-system patterns, and a continuous `DESIGN.md` reinforcement loop — without bloating your prompt context.

## Why Caliper

Installing dozens of overlapping UI skills causes trigger collisions, conflicting opinions, and silent context truncation.

| Typical Skill Pile | Caliper |
| :--- | :--- |
| 30–40 overlapping folders (`~8 MB`, 100k+ words) | **1 router + 6 focused modules (`< 200 KB`)** |
| Conflicting styling, copy, and motion advice | **Single coherent design-engineering standard** |
| Rules forgotten after every chat session | **`DESIGN.md` Learned Design Rules writeback loop** |
| Subjective contrast & sizing guesses | **`check_hig.py` exact WCAG math & CI validator** |
| No checks on broken links, BOMs, or bloat | **GitHub Actions validating every PR (Python 3.11 & 3.12)** |

---

## Install

### Antigravity — Global Plugin *(recommended)*

Active across every repository you open.

**macOS / Linux:**
```bash
git clone https://github.com/monall-patel/caliper.git ~/tools/caliper
mkdir -p ~/.gemini/config/plugins
ln -s ~/tools/caliper ~/.gemini/config/plugins/caliper
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/monall-patel/caliper.git "$HOME\tools\caliper"
New-Item -ItemType Directory -Force "$HOME\.gemini\config\plugins" | Out-Null
Copy-Item -Recurse "$HOME\tools\caliper" "$HOME\.gemini\config\plugins\caliper"
```

Open **Customizations → Plugins** in Antigravity and enable **Caliper**.

### Antigravity — Single Repository

```bash
mkdir -p .agents/plugins
cp -r ~/tools/caliper .agents/plugins/caliper
```

### Claude Code · Codex · Cursor · Gemini CLI

Every `SKILL.md` conforms to the open [Agent Skills](https://agentskills.io) format (clean YAML frontmatter, progressive disclosure, zero BOM):

```bash
# Drop the skill pack into any project's skill directory
mkdir -p .agents/skills
cp -r ~/tools/caliper/skills/caliper-design .agents/skills/caliper-design
```

Reference `skills/caliper-design/SKILL.md` (and optionally `rules/AGENTS.md`) from your repo's `AGENTS.md`, `CLAUDE.md`, or `.cursor/rules/`.

<details>
<summary><strong>Updating</strong></summary>

```bash
cd ~/tools/caliper && git pull
```

If you copied instead of symlinking on Windows, re-copy into `$HOME\.gemini\config\plugins\caliper`.

</details>

---

## Quick Start

1. **Copy the 1-page design contract** into your project root:
   ```bash
   cp ~/tools/caliper/skills/caliper-design/templates/DESIGN.md ./DESIGN.md
   ```
2. **Define your direction in 6 short lines** — product, archetype (from [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md)), character, world, moments, signature, and single accent color.
3. **Ask your agent to apply `caliper-design`.** It reads `DESIGN.md`, loads only the narrow module needed, verifies contrast/targets, and writes recurring lessons back.

### Prompt Recipes

| Task | Prompt | Modules Loaded |
| :--- | :--- | :--- |
| **Build a new screen** | `Use caliper-design to build the billing view following DESIGN.md.` | `craft` → `copy` → `systems` |
| **Polish / remove AI slop** | `Run caliper-craft on this page and fix spacing, neutrals, type, and icons.` | `craft` + `copy` |
| **Tune or cut motion** | `Use caliper-motion to refine this modal and sidebar. Remove unnecessary motion.` | `motion` |
| **Tighten UX copy** | `Run a quantified caliper-copy audit on src/pages/ as Before -> After.` | `copy` |
| **Ship-readiness audit** | `Audit this view with caliper-audit: check_hig.py, worst-case data, CLS, mobile.` | `audit` |
| **Holistic design critique** | `Score this UI against Dieter Rams (0-3 each) with a NEW/REFINE/REDESIGN verdict.` | `audit` |
| **Complex React widgets** | `Design this searchable data grid and form with caliper-systems and Mantine MCP.` | `systems` |
| **Explore directions** | `Use caliper-prototype to build 3 distinct layouts behind a dev-only switcher.` | `prototype` |

---

## Modules

All modules live under [`skills/caliper-design/`](skills/caliper-design/) behind one lightweight router so your agent loads only what the task requires.

| Module | Focus |
| :--- | :--- |
| **[`caliper-craft`](skills/caliper-design/caliper-craft/SKILL.md)** | Direction setting, 4px grid, quiet tinted neutrals, 3 text roles, Liquid Glass (floating chrome only + reduced-transparency fallback), optical typography, RTL logical properties, anti-slop ban list, and 7 AA-verified aesthetic archetypes in [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md). |
| **[`caliper-motion`](skills/caliper-design/caliper-motion/SKILL.md)** | Usage-frequency gate (zero animation on 100+/day keyboard actions), compositor-only properties (`transform`, `opacity`), damped springs, velocity handoff, 1:1 gestures, interruptibility, choreography, frame-budget diagnostics, and subtraction audits. |
| **[`caliper-copy`](skills/caliper-design/caliper-copy/SKILL.md)** | Strip explanatory sentences, specific verb + object actions, empty/error/destructive/permission formulas, 8–12 word scannability, quantified Before → After audits, and live hook/token guardrails (`placeholder=" "`, `{tokens}`). |
| **[`caliper-audit`](skills/caliper-design/caliper-audit/SKILL.md)** | WCAG 2.2 Level A/AA `Scan → Fix → Verify`, severity tiers, Dieter Rams 0–3 critique, visual-proof posture, realistic worst-case data stress testing, CLS prevention, mobile-native capability queries, field-tested production lessons, and [`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py). |
| **[`caliper-systems`](skills/caliper-design/caliper-systems/SKILL.md)** | Cross-project Mantine MCP reference workflow, `project > global > defaults` token precedence, explicit `z-index` ladder (`1` → `1200`), compound components, forms, comboboxes, virtualized grids, calendars, toasts, and RTL testing. |
| **[`caliper-prototype`](skills/caliper-design/caliper-prototype/SKILL.md)** | Pre-build UI research, 2–3 genuinely distinct live variants behind a dev-only switcher, plus optional React Native/Expo and Swift 6 platform rules. |

---

## Reinforcement Loop

Every project gets sharper over time instead of repeating the same design mistakes:

```mermaid
flowchart LR
    A["Read DESIGN.md"] --> B["Build with caliper-design"]
    B --> C["Verify pixels & check_hig.py"]
    C --> D{"Correction or bug?"}
    D -- "Yes" --> E["Log rule in DESIGN.md\n(date, Why, Do instead)"]
    E --> A
    D -- "No" --> F["Ship"]
```

Rules inside `DESIGN.md` stay sharp by policy: **max 10 priority-sorted rules per category**, superseded items pruned, repeated mechanical rules promoted into lint checks or tokens.

---

## CLI Checker

[`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py) is a zero-dependency Python 3 utility for measurable WCAG contrast and HIG touch-target checks. It exits `0` on pass and `1` on any violation, making it CI-ready.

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

## Repository Layout

```text
caliper/
├── .github/
│   ├── workflows/ci.yml            # Python 3.11 & 3.12 validation + unit tests
│   ├── ISSUE_TEMPLATE/             # Bug report & skill proposal forms
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml              # Weekly GitHub Actions updates
├── assets/
│   ├── banner.svg                  # README hero banner
│   └── logo.svg                    # Plugin icon (light & dark compatible)
├── rules/
│   └── AGENTS.md                   # Always-on invariants when plugin is enabled
├── scripts/
│   └── validate.py                 # Repo, spec, link, leak, token & cap validator
├── skills/
│   └── caliper-design/             # Unified router, 6 modules, templates & check_hig.py
├── tests/
│   └── test_check_hig.py           # Unit tests for check_hig.py
├── plugin.json                     # Antigravity plugin manifest
├── LICENSE                         # MIT License
├── THIRD_PARTY_NOTICES.md          # CC BY 4.0 & MIT attributions
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── CHANGELOG.md
```

---

## Automated Quality Gates (CI)

Every push and pull request runs [`scripts/validate.py`](scripts/validate.py) and [`tests/test_check_hig.py`](tests/test_check_hig.py) across Python 3.11 and 3.12 with least-privilege permissions (`contents: read`):

- Validates `plugin.json` against the strict Antigravity schema and checks asset extensions.
- Validates every `SKILL.md` against the Agent Skills spec (zero BOM, valid frontmatter, `name == folder`, `[a-z0-9-]`, length caps, `<= 500` lines).
- Verifies all relative Markdown links resolve inside the repository and SVGs parse as valid XML.
- Scans for accidental secrets or absolute local machine paths.
- Verifies `DESIGN.md`'s 10-rule-per-category cap and checks **16 default light, dark, and warm-ledger color pairs** pass WCAG AA (`>= 4.5:1`).
- Runs `check_hig.py` unit tests and CLI smoke checks.

Run locally before opening a PR:

```bash
python3 scripts/validate.py && python3 -m unittest discover -s tests -v
```

---

## Roadmap

Caliper is structured so sibling packs drop cleanly into `skills/` without cluttering `caliper-design`:

- **`caliper-design`** — Shipped (`v1.1.0`).
- **`caliper-security`** — Planned (secure coding, auth/RBAC boundaries, triage loop).
- **`caliper-build`** — Planned (lean diffs, evidence-backed verification, runbook loop).
- **`caliper-plan`** — Planned (specs, data contracts, failure matrices, SaaS invariants).

---

## Contributing

Contributions are welcome — read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) before opening a PR. Report security or prompt-injection concerns privately via [`SECURITY.md`](SECURITY.md).

## License & Attribution

- Code, scripts, manifests, and original structure are licensed under the **[MIT License](LICENSE)**.
- Third-party design-engineering influences (including `unslop` under **CC BY 4.0** and `apple-hig-expert` under **MIT**, plus Apple HIG, Dieter Rams, W3C WCAG 2.2, Emil Kowalski, and Mantine) are documented in **[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)**.
