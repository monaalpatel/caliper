---
name: caliper-design
description: Unified design-engineering router covering Apple HIG, Liquid Glass, visual craft, typography, color/AA contrast, imagery, anti-slop redesigns, behavior-preserving interaction checks, fluid motion, UX copy, accessibility and CLS/layout audits, reusable UI component systems (with design tokens and Mantine MCP), and reference-driven UI prototyping. Start here and load only the matching module below.
---

# Caliper Design

One entry point for all design-engineering work. Load **only the module(s)** the task actually needs.

## Routing Table

| Task | Load Module |
| :--- | :--- |
| New screen, redesign, spacing/color/type/icons, imagery, Liquid Glass, bento cards, removing AI slop | [`./caliper-craft/SKILL.md`](./caliper-craft/SKILL.md) |
| Building, choreographing, optimizing, auditing, or cutting animations and gestures | [`./caliper-motion/SKILL.md`](./caliper-motion/SKILL.md) |
| Product voice, terminology, tone, and microcopy for errors, recovery, confirmations or other UI states | [`./caliper-copy/SKILL.md`](./caliper-copy/SKILL.md) |
| Platform-specific Apple HIG review, source-backed findings, accessibility, contrast and targets, visual regression, worst-case data, layout shifts, named web UI findings or suppressions | [`./caliper-audit/SKILL.md`](./caliper-audit/SKILL.md) |
| Forms, comboboxes, data grids, calendars, toasts, theming tokens, library picks, Mantine MCP patterns | [`./caliper-systems/SKILL.md`](./caliper-systems/SKILL.md) |
| Pre-build UI research, 2–3 live design variants behind a switcher, optional Expo/Swift notes | [`./caliper-prototype/SKILL.md`](./caliper-prototype/SKILL.md) |

## Assets & Reinforcement Loop

- **Visual archetypes & palettes:** [`./caliper-craft/inspiration.md`](./caliper-craft/inspiration.md)
- **Executable WCAG contrast & tap-target checker:** [`./caliper-audit/check_hig.py`](./caliper-audit/check_hig.py)
- **Web UI rules and suppression reporting:** [Detector workflow](./caliper-audit/references/ui-detector.md)
- **Starter project contract & Learned Design Rules log:** [`./templates/DESIGN.md`](./templates/DESIGN.md)
- **Machine-readable tokens and legacy contract compatibility:** [Design token workflow](./caliper-systems/references/design-tokens.md)

**Reinforcement cycle:** Read `.caliper/DESIGN.md` (fallback: root `DESIGN.md`) → apply the module(s) → run `caliper-audit` (plus `check_hig.py` on changed colors/targets) → review [design corrections](./caliper-audit/references/design-corrections.md) and record evidenced, reusable project rules.

## Default Workflow

- **Building a screen from scratch:** `caliper-craft` → `caliper-copy` → `caliper-systems` (if complex widgets) → `caliper-motion` (only where earned) → `caliper-audit`.
- **Polishing an existing screen:** `caliper-audit` (find real issues) → `caliper-craft` + `caliper-copy` → `caliper-motion` (audit/cut first, then tune).
- **Exploring an open-ended UI:** `caliper-prototype` first, then lock in the winning variant with `caliper-craft`.
