# Caliper Inspiration — Aesthetic Archetypes & Token Starting Points

Pick **one archetype** that matches the product's real world — never blend all six, and never default to generic purple-gradient SaaS. Adjust the single accent to the product's brand color.

| Archetype | Best For | Neutral Ramp | Surface & Border | Accent Direction | Density & Radius | Type Character |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Financial Ledger** | Accounting, real estate, billing, banking, ops | Crisp cool graphite (`#F8F9FA` → `#111318`) | Pure white / `#16181D` opaque tables; hairlines `#00000014` / `#FFFFFF14` | Deep emerald, slate teal, or restrained navy (`>= 4.5:1`) | High clarity; `8–12px` card radius, `6–8px` controls; `tabular-nums` everywhere | Humanist sans + mono figures; `400/500` weight, calm hierarchy |
| **Trust & Roots (Warm Ledger)** | Real estate, wealth, builder ops, high-trust B2B | Warm cream (`#FAF8F5` → `#F5F0E8`, text `#35302A` / `#6D675F` / muted `#767068`) / warm dark (`#1C1917`, text `#F5F0E8` / `#B8B0A4`) | Opaque off-white cards (`#FEFCF9`), soft warm borders (`#E0D9CF`), warm shadows (`rgba(31,27,24,0.08)`) | Deep teal (`#0D6E67`, `5.75:1` on cream, `#FFFFFF` CTA `6.10:1`) + terracotta (`#9C4F24` text `5.57:1`; `#D17F50` decorative dots/borders only) + status text (`#065F46` green `7.25:1`, `#991B1B` red `7.84:1`) | Calm enterprise; `8px` controls, `12px` cards; `z-index` ladder (`100`→`1200`) | SF/Inter/Manrope UI + optional Playfair Display + JetBrains Mono figures |
| **Precision Instrument** | Analytics, monitoring, hardware, CAD, desktop tools | Tinted slate-zinc (`#0B0D10` dark / `#F4F5F7` light) | Stepped surfaces (`#111419` → `#181C23` → `#20252E`); hairline borders | Signal cyan, amber, or cobalt — used sparingly for active states | Compact-balanced; `6–10px` radius; crisp tick marks & aligned columns | Technical sans + crisp mono for telemetry & shortcuts |
| **Glass Utility** | macOS/iOS-style apps, launchers, media, calculators, widgets | Neutral stone/pearl (`#F5F5F7` / `#000000`) | **Chrome only** frosted glass (`blur 16–20px`); opaque content sheets | System blue or muted brand tint; off-white CTA option in dark mode | Airy; `14–22px` outer radius (nested: `outer - padding`) | SF-style optical sans; tight display tracking (`-0.02em`) |
| **Warm Editorial** | Docs, legal/agreement editors, knowledge bases, publishing | Warm paper (`#FAF9F6` / `#181614`) | Soft off-white sheets, subtle ink borders (`#1A18161A`) | Ink charcoal primary + muted terracotta or forest accent | Generous reading measure (`60–72ch`); `6–12px` radius | Refined serif or humanist sans; generous `1.55–1.65` line height |
| **Developer Workbench** | CLIs, API consoles, code review, CI/CD, security tools | Cool carbon (`#0D0F12` / `#F6F8FA`) | Flat stepped panes, crisp `1px` dividers, zero decorative shadows | Single semantic hue + quiet green/amber/red status dots | High density (`32–36px` nav rows, `4px` grid); `6px` radius | Clean grotesque sans + ligature-friendly mono |
| **Calm Consumer** | Booking, travel, wellness, personal finance, utilities | Soft sand or cool mist (`#F7F7F5` / `#141413`) | Opaque elevated cards with gentle neutral shadows (`4–8%` alpha) | One warm/organic accent drawn from the domain | Spacious (`24–32px` section gaps); `12–20px` radius | Friendly geometric/humanist sans; sentence case throughout |

## How to Derive Your Real Direction (Avoid Template Look)

1. Pick the closest archetype above as your **structural base** (surfaces, density, radius, type rhythm).
2. Name **one product-specific moment** where richness belongs (e.g., an interactive floor/unit grid, live cashflow chart, paper-accurate PDF preview, or tactile card).
3. Name **one signature detail** unique to the domain (e.g., monospaced receipt stamps, keycap hints, hairline ledger totals, or crisp status pills) — **one**, not five.
4. Keep **all remaining chrome quiet** so the user's actual work is the brightest thing on screen.
5. Check contrast in **both** light and dark themes with `caliper-audit/check_hig.py` before locking the palette.

## Dashboard & Marketing Layout Patterns

- **KPI Dashboard Hierarchy** *(for operational/financial apps)*:
  1. **Executive summary:** `4–6` headline KPIs max, each with value (`tabular-nums`), delta + comparison baseline, and crisp status indicator.
  2. **Department / view breakdown:** Focused charts or segmented summaries aligned to user tasks — never pack 12 competing widgets on one screen.
  3. **Actionable drilldowns:** Click any KPI to jump straight to the filtered ledger/list behind it.
- **2.5D Scroll Depth** *(marketing/landing pages ONLY — never dashboards)*:
  - Establish one clear size hierarchy: **hero (`50–80vw`, depth-3)**, **companions (`15–25%` of hero, depth-2 hugging edges)**, **subtle accents (`1–5vw`)**, **full-bleed backdrop (depth-0)**.
  - Inspect image backgrounds before using them: remove solid backgrounds only on floating cutout objects; keep backgrounds on screenshots, photos, and full-bleed art.
  - Pair scroll parallax/clip-path reveals strictly with compositor properties (`transform`, `opacity`, `clip-path`) and honor `prefers-reduced-motion`.

## Visual Anti-Patterns (Replace Immediately)

- Multi-color hero gradients, glowing orbs, or neon borders behind text
- Identical nested rounded boxes (`card → bordered card → tinted card`)
- Saturated background washes filling dashboards where users work for hours
- Thick `700–900` headings compensating for weak spacing or contrast
- Decorative emojis standing in for consistent `1.5px` stroke line icons
