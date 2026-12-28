# Caliper

A lean, standalone **design-engineering plugin** for AI coding agents — built once, reused across every project.

Instead of dragging dozens of overlapping third-party skill folders into every repository, **Caliper** distills Apple HIG, Liquid Glass, Dieter Rams design critique, WCAG 2.2 accessibility, fluid 120fps motion, anti-slop craft, zero-fluff UX copy, SaaS dashboard & form patterns, and a continuous `DESIGN.md` reinforcement loop into **one lightweight plugin** (`~140 KB`).

---

## Repository Structure

```text
caliper/
├── plugin.json                     # Antigravity plugin manifest
├── LICENSE                         # MIT License
├── .gitignore
├── README.md
├── assets/
│   └── logo.svg                    # Precision-caliper mark (light & dark themes)
├── rules/
│   └── AGENTS.md                   # Always-on design invariants while enabled
└── skills/
    └── caliper-design/             # Auto-discovered umbrella router
        ├── SKILL.md                # Entry point, routing table & reinforcement loop
        ├── templates/
        │   └── DESIGN.md           # 1-page project contract + Learned Design Rules
        ├── caliper-craft/
        │   ├── SKILL.md            # Apple HIG, Liquid Glass, anti-slop, type & RTL
        │   └── inspiration.md      # 7 AA-verified aesthetic archetypes & KPI/2.5D rules
        ├── caliper-motion/
        │   └── SKILL.md            # Motion gate, springs, choreography, gestures & 120fps
        ├── caliper-copy/
        │   └── SKILL.md            # Action verbs, error/empty/destructive formulas & guardrails
        ├── caliper-audit/
        │   ├── SKILL.md            # WCAG 2.2, Rams 0–3 audit, CLS, break-UI & prod lessons
        │   └── check_hig.py        # Zero-dependency WCAG contrast & 44×44 target scorer
        ├── caliper-systems/
        │   └── SKILL.md            # React primitives, tokens, z-index ladder & Mantine MCP
        └── caliper-prototype/
            └── SKILL.md            # Pre-build UI research, live variants, Expo & Swift 6
```

---

## Installation

### 1. Antigravity — Global Plugin *(recommended: active in every project)*
Clone once and symlink (or copy) into `~/.gemini/config/plugins/caliper`:

```bash
git clone https://github.com/<your-username>/caliper.git ~/tools/caliper
mkdir -p ~/.gemini/config/plugins
ln -s ~/tools/caliper ~/.gemini/config/plugins/caliper
```

On Windows (PowerShell, copy instead of symlink if Developer Mode is off):
```powershell
git clone https://github.com/<your-username>/caliper.git "$HOME\tools\caliper"
Copy-Item -Recurse "$HOME\tools\caliper" "$HOME\.gemini\config\plugins\caliper"
```

After adding the directory, open **Customizations / Plugins** in Antigravity and enable **Caliper**.

### 2. Antigravity — Single Repository *(versioned with one project)*
```bash
mkdir -p .agents/plugins
cp -r ~/tools/caliper .agents/plugins/caliper
```

### 3. Other AI Coding Agents *(Claude Code, Codex, Cursor, Gemini CLI)*
Point your agent's instruction file (`AGENTS.md`, `CLAUDE.md`, or `.cursor/rules/`) at `skills/caliper-design/SKILL.md` and `rules/AGENTS.md`:

```bash
# Example: copy the skill pack into a project's local skills directory
mkdir -p .agents/skills
cp -r ~/tools/caliper/skills/caliper-design .agents/skills/caliper-design
```

---

## Quick Start in Any Project

1. **Copy the 1-page design contract** into your project root:
   ```bash
   cp ~/tools/caliper/skills/caliper-design/templates/DESIGN.md ./DESIGN.md
   ```
2. **Fill in 6 short lines** (product, archetype from `inspiration.md`, character, world, moments, signature, and your single brand accent).
3. **Ask your agent to use `caliper-design`** — it loads only the narrowest module needed.

---

## How to Use — Prompt Recipes

| Goal | Copy-Paste Prompt | Module Loaded |
| :--- | :--- | :--- |
| **Build a new screen** | *"Use `caliper-design` to design the billing dashboard following `DESIGN.md`."* | `caliper-craft` + `caliper-copy` + `caliper-systems` |
| **Remove AI slop / polish** | *"Audit this page with `caliper-craft` and fix spacing, neutrals, typography, and icons."* | `caliper-craft` + `caliper-copy` |
| **Add or fix motion** | *"Use `caliper-motion` to tune this modal and sidebar — drop any unnecessary animation."* | `caliper-motion` |
| **Tighten UI wording** | *"Run a quantified `caliper-copy` pass on `src/pages/` and give me Before → After."* | `caliper-copy` |
| **Ship-readiness audit** | *"Audit this view with `caliper-audit` (run `check_hig.py`, worst-case data, CLS, mobile)."* | `caliper-audit` |
| **Deep design critique** | *"Score this screen against Dieter Rams (0–3 per principle) and give a NEW/REFINE/REDESIGN verdict."* | `caliper-audit` |
| **Complex React widgets** | *"Design this searchable data grid and form using `caliper-systems` (check Mantine MCP for API patterns)."* | `caliper-systems` |
| **Explore options first** | *"Use `caliper-prototype` to build 3 distinct layout variants behind a dev-only switcher."* | `caliper-prototype` |

---

## Modules at a Glance

| Module | What It Owns |
| :--- | :--- |
| **`caliper-craft`** | Direction setting, 4px grid, quiet tinted neutrals, 3 text roles, Liquid Glass (chrome only + reduced-transparency fallback), optical typography, RTL logical properties, anti-slop ban list, and 7 AA-verified aesthetic archetypes (`inspiration.md`). |
| **`caliper-motion`** | Frequency gate (zero animation on 100+/day keyboard actions), compositor-only properties (`transform`/`opacity`), springs, velocity handoff, 1:1 gestures, interruptibility, choreography, performance diagnostics, and subtraction audits. |
| **`caliper-copy`** | Strip explanatory sentences, specific verb + object actions, empty/error/destructive/permission formulas, 8–12 word scannability, quantified Before → After audits, and hook/token safety guardrails. |
| **`caliper-audit`** | WCAG 2.2 A/AA `Scan → Fix → Verify`, severity SLAs, Dieter Rams 0–3 critique, visual-proof posture, worst-case realistic data stress testing, CLS fixes, mobile-native capability queries, field-tested prod lessons, and `check_hig.py`. |
| **`caliper-systems`** | Mantine MCP as a cross-project React API reference, `project > global > defaults` token precedence, explicit `z-index` ladder (`1`→`1200`), compound components, forms, comboboxes, virtualized grids, calendars, toasts, and RTL testing. |
| **`caliper-prototype`** | Pre-build UI research, 2–3 genuinely distinct live variants behind a dev switcher, plus optional React Native/Expo and Swift 6 platform rules. |

---

## Contrast & Tap-Target Checker (`check_hig.py`)

Zero-dependency Python 3 script (stdlib only). Exits `0` on pass, `1` on any failure (CI-ready):

```bash
# Single contrast check (WCAG AA: 4.5:1 normal text, add --large for 3.0:1)
python3 skills/caliper-design/caliper-audit/check_hig.py contrast "#0D6E67" "#FAF8F5"
# -> Contrast Ratio: 5.75:1 (min 4.5:1) [PASS]

# Single touch-target check (HIG minimum: 44×44)
python3 skills/caliper-design/caliper-audit/check_hig.py target 32 32
# -> Tap Target: 32x32 (min 44x44) [FAIL]

# Batch scorecard (starts at 100, -10 per violation)
python3 skills/caliper-design/caliper-audit/check_hig.py batch audit.json
```

Batch `audit.json` format:
```json
{
  "checks": [
    { "type": "contrast", "name": "body-light", "fg": "#111318", "bg": "#FFFFFF" },
    { "type": "contrast", "name": "display-heading", "fg": "#4B5563", "bg": "#FFFFFF", "large": true },
    { "type": "target", "name": "primary-cta", "w": 160, "h": 44 }
  ]
}
```

---

## The Reinforcement Loop (`DESIGN.md`)

Caliper turns every project review into permanent memory instead of repeating the same mistake twice:

```text
Read DESIGN.md  →  Build with caliper-design  →  Verify pixels & check_hig.py
       ▲                                                      │
       └──  Write back [YYYY-MM-DD] + Why + Do instead  ◄─────┘
```

- Keep **at most 10 priority-sorted rules per category** in `DESIGN.md`.
- Prune superseded rules and promote repeated mechanical rules into lint checks or shared tokens.

---

## Extending Caliper

`caliper/skills/` is structured so sibling packs drop in cleanly alongside `caliper-design/`:

```text
caliper/skills/
├── caliper-design/      # Included (v1.0.0)
├── caliper-security/    # Optional future pack
├── caliper-build/       # Optional future pack
└── caliper-plan/        # Optional future pack
```

Keep frontmatter clean (no UTF-8 BOM before `---`), match each `SKILL.md`'s `name` to its folder name, and add zero project secrets or local machine paths.

---

## Publishing This Folder as a Standalone GitHub Repo

If `caliper/` is currently staged inside another repository, **move it outside** before running `git init` (avoid nested `.git/` directories):

```bash
mv /path/to/caliper ~/tools/caliper
cd ~/tools/caliper
git init -b main
git add .
git commit -m "feat: initialize caliper design-engineering plugin v1.0.0"
git remote add origin https://github.com/<your-username>/caliper.git
git push -u origin main
```

---

## Updating

```bash
cd ~/tools/caliper
git pull
```

---

## License & Design Influences

Released under the [MIT License](LICENSE).

Original synthesis informed by public design-engineering principles including:
- **Apple Human Interface Guidelines** & WWDC *Designing Fluid Interfaces* (Liquid Glass, materials, springs, accessibility).
- **Dieter Rams** — *Ten Principles for Good Design*.
- **W3C WCAG 2.2** Level A/AA contrast, semantics, and keyboard accessibility standards.
- **Emil Kowalski** — web animation, gesture, and design-engineering craft.
- **Damir Sokolovsky** — `unslop` (CC BY 4.0) anti-slop direction and redline-pass discipline.
- **Alireza Rezvani** — `apple-hig-expert` (MIT) measurable contrast/target audit pattern.
- **Mantine** — component API, theming, and accessibility documentation patterns.
