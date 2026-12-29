# DESIGN.md — Project Design Contract & Learned Rules

> Store this 1-page contract at **`.caliper/DESIGN.md`** (keeps the repository root clean). Agents read it **before** editing UI and update **Learned Design Rules** immediately whenever a real design correction, visual bug, or user preference surfaces.

## 1. Product Direction

- **Product:** `<One plain sentence: what it does and for whom>`
- **Archetype:** `<Financial Ledger | Precision Instrument | Glass Utility | Warm Editorial | Developer Workbench | Calm Consumer>`
- **Character:** `<2–3 concrete adjectives — ban clean/modern/sleek/minimal/premium>`
- **World:** `<Material or environment that tints neutrals & accent>`
- **Moments:** `<1–2 places where rich color/material lives>`
- **Signature:** `<1 small product-specific detail used consistently>`

## 2. Core Tokens

| Token | Light | Dark | Notes |
| :--- | :--- | :--- | :--- |
| `--bg` | `#F8F9FA` | `#0F1115` | App canvas (stay neutral) |
| `--surface` | `#FFFFFF` | `#161920` | Opaque cards, tables, forms |
| `--surface-raised` | `#FFFFFF` | `#1E222B` | Popovers, active rows, sheets |
| `--border` | `rgba(17,19,24,0.08)` | `rgba(255,255,255,0.09)` | Quiet hairline |
| `--text-primary` | `#111318` | `#F4F5F7` | Contrast >= 4.5:1 |
| `--text-secondary` | `#4B5563` | `#A1A8B3` | Contrast >= 4.5:1 |
| `--text-muted` | `#6B7280` | `#7F8794` | Verify on `--surface` before shipping |
| `--accent` | `<#HEX>` | `<#HEX>` | One chrome accent only |

- **UI font:** `<font>` | **Partner (optional):** `<mono for figures/IDs>`
- **Radius:** outer `<12–20px>`, inner `<outer - padding>`, controls `<6–10px>`
- **Grid:** `4px` base spacing; `tabular-nums` for dynamic/financial figures

## 3. Product Voice and Glossary

Keep this section brief. If the product already has a voice guide or term base, link to it and record only project-specific decisions here.

| Voice principle | How it reads | Use | Avoid |
| :--- | :--- | :--- | :--- |
| `<value the product should express>` | `<specific writing behavior>` | `<actual example>` | `<counterexample>` |

| Concept | Use | Avoid | Meaning or exception |
| :--- | :--- | :--- | :--- |
| `<entity, action, or outcome>` | `<canonical term>` | `<retired aliases>` | `<when this term applies, including locale if relevant>` |

| Situation | User need and stakes | Tone | Example |
| :--- | :--- | :--- | :--- |
| `<first use, routine task, error, uncertain result, or success>` | `<what the user needs to know or do>` | `<specific shift in register>` | `<example from the flow>` |

## 4. Learned Design Rules (Reinforcement Loop)

> **Curation rules:** Max **10** active rules per category, priority-sorted (highest impact first). Never log one-off typos. Every rule records **Date**, **Why**, and **Do instead**. Prune superseded rules when updating.

### Visual & Layout
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke or what the user corrected>`
  Do instead: `<exact repeatable action>`

### Motion & Interaction
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke>`
  Do instead: `<exact repeatable action>`

### Copy & Terminology
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke>`
  Do instead: `<exact repeatable action>`

### Resilience & Hooks (Do Not Break)
- **[YYYY-MM-DD] Short rule**
  Why: `<CSS hook, template token, Shadow DOM, or keyboard handler dependency>`
  Do instead: `<exact guardrail>`
