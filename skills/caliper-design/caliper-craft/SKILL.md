---
name: caliper-craft
description: Design, restyle, and polish interfaces with Apple HIG rigor, Liquid Glass material discipline, optical typography, and product-specific imagery. Use when building new screens, applying a visual redesign, reviewing a redesign for changes to links, forms or keyboard behavior, tuning spacing/color/icons/type, or removing generic vibecoded aesthetics.
---

# Caliper Craft

Turn generic or cluttered screens into deliberate, tactile, Apple-grade interfaces without turning them into lifeless templates.

## 1. Set Direction Before Editing

When creating or significantly redesigning a screen, write 5 short lines grounded in the actual product — never trends:
- **Product:** One plain sentence saying what it does and for whom.
- **Character:** 2–3 concrete adjectives (e.g., `calm, exact, tactile`). Ban `clean`, `modern`, `sleek`, `minimal`, `premium`.
- **World:** Physical material/environment the product belongs to (e.g., paper and ink, brushed aluminum instrument, sunlit ledger). Sets the neutral tint and accent.
- **Moments:** 1–2 places where richness lives (a chart, rendered card, or domain visual). Keep chrome quiet so moments carry color.
- **Signature:** One small, product-specific detail used consistently (e.g., keycaps, live status dot, optical tick marks).

Keep existing real brand assets (logo, brand color, intentional typeface). Purple-to-blue gradients, sparkles, and neon glows do not count as brand unless explicitly requested. Anchor every choice to Apple's four human needs: **safety/predictability, understanding, achievement, and joy**. If you need a starting neutral ramp, radius, density, or font character, pick one archetype from [`./inspiration.md`](./inspiration.md).

When refining an existing interface, use [Product-led critique and refinement](./refinement.md). For a visual-only redesign with before/after observations, compare them using [`compare_interactions.py`](./compare_interactions.py) and its [snapshot format](./refinement.md#compare-behavior-snapshots). Carry changed, unverified and relevant preserved rows into the handoff, including the observed focus target for a keyboard check.

## 2. The Redline Pass Order

Apply passes in order — spacing changes how everything else reads, and copy length sets type size and layout:
1. **Spacing:** Strict **4px grid** (2px micro-nudges only inside small controls). Equal heights and paddings for sibling items. Space *within* groups < space *between* groups. Align icons in one column, labels on one baseline, numbers right-aligned. Density guides: sidebars/compact panels `16px`, cards `20–24px`, page edges `24–32px`, nav rows `32–36px` tall (`2–4px` gap). Replace one-off values (`mt-[13px]`, `py-[11px]`).
2. **Color:** Build from **one neutral ramp** subtly tinted toward the world (graphite/warm/ink), stepping cleanly across `background → raised → floating` surfaces. Keep app and dashboard backgrounds neutral so people can read them for hours. Three text roles only: `primary`, `secondary`, `muted`. **One accent** in chrome (primary action, active selection, or key metric). Hairline borders = ramp text color at `6–10%` opacity. No multi-hue surface gradients, gradient text, neon borders, glowing blobs, or colored shadows. In dark mode, communicate depth via surface elevation steps and hairlines — not heavy drop shadows — and consider an **off-white primary button with dark text** while keeping the accent for selection or a key figure.
3. **Icons:** One line-icon set (project's own, else `lucide-react`), one size (`16px` or `18px`), one stroke (`1.5`), colored by the text role (`secondary`/`muted`), inside a fixed-width box with a consistent `8–10px` gap. Replace decorative emojis with icons or drop them; use quiet colored dots for categories.
4. **Copy:** Delegate visible text tightening to `caliper-copy`.
5. **Typography:** One UI family (plus at most one partner: mono for figures/IDs, or display for large headlines). Use `tabular-nums` for changing numbers, financial figures, timers, and table columns. Weights: `400` and `500` (`600` rarely; avoid loud `700–900` headings). Build hierarchy with size and color, not heavy weight. Use **sentence case** everywhere — avoid `ALL CAPS` wide-tracked section labels. Respect optical tracking: slightly tighter on large display headings (`-0.02em` to `-0.03em`), neutral on body (`0`), slightly open only on micro labels.
6. **Layout & Surfaces:** Favor calm whitespace, clear reading order, and consistent corner radii (nested radius formula: `innerRadius = outerRadius - padding`). Bento grids work when each tile has one clear job and balanced density — never stuff unrelated controls into decorative cards.
7. **Micro-details:** Layered semi-transparent shadows (never solid border-as-shadow). Instant `:active` feedback (`scale(0.97)` on buttons). Crisp focus-visible rings for keyboard users. Consistent `transform-origin` on anchored popovers.
8. **Imagery:** Choose a visual that serves the product direction and the user's task. Use the guidance below where imagery earns space.
9. **Polish & Motion:** Delegate interactive motion to `caliper-motion` and verification to `caliper-audit`.

### Imagery & Art Direction

- **Start with the job.** Identify what the visual should demonstrate or help someone recognize. For a landing page, show a real product interaction, result, or relevant scene. For onboarding or an empty state, use an illustration when it clarifies what to expect or do next.
- **Use product material first.** Prefer existing approved photography, a preview built from the product's components with realistic data, or the chart or document people came to use. If commissioning or generating an image, specify the subject, viewpoint, lighting, crop, and space needed for nearby text. Use previews and imagery that accurately represent the product.
- **Check placement in the real layout.** Preserve the subject at narrow and wide crops, reserve image dimensions to prevent layout shift, and check text contrast against the busiest part of the crop. Give informative images a text alternative and use empty alt text for decorative images. Keep critical instructions and labels as selectable text.

## 3. Liquid Glass & Material Rules

**Glass is floating chrome, never a content wrapper.**

| Apply Liquid Glass To | Keep Opaque |
| :--- | :--- |
| Nav bars, toolbars, tab bars, floating pills, modals, sheets, popovers, menus, segmented controls | Table rows, ledger grids, list cells, scrollable reading cards, forms, full-screen backgrounds |

```css
/* Light frosted chrome */
.caliper-glass-light {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(16px) saturate(180%) brightness(1.06);
  -webkit-backdrop-filter: blur(16px) saturate(180%) brightness(1.06);
  border: 1px solid rgba(255, 255, 255, 0.45);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.70),
    0 8px 24px rgba(0, 0, 0, 0.08),
    0 0 0 1px rgba(0, 0, 0, 0.04);
}

/* Dark frosted chrome */
.caliper-glass-dark {
  background: rgba(28, 28, 30, 0.78);
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  border: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.12),
    0 12px 32px rgba(0, 0, 0, 0.35);
}

/* Always provide a solid fallback for accessibility */
@media (prefers-reduced-transparency: reduce) {
  .caliper-glass-light { background: #FFFFFF; backdrop-filter: none; }
  .caliper-glass-dark  { background: #1C1C1E; backdrop-filter: none; }
}
```

Re-check text contrast against the **busiest** content scrolling beneath any translucent layer.

For **Apple-style inputs**, default to a flat translucent fill (`1.5px solid transparent`, zero idle shadow) and transition cleanly to a crisp surface + `focus-visible` ring on focus. For **RTL interfaces** (Arabic, Hebrew, Persian, Urdu), use CSS logical properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`) and mirror directional icons only.

## 4. Anti-Slop Ban List

Flag and eliminate on sight:
- Purple/indigo/violet hero gradients, gradient text, glowing orbs, glossy blobs, neon borders
- Emoji prefixes on labels, headings, or nav items (`"New ✨"`, `"Beta 🚀"`)
- Pulsing decorative dots, gratuitous skeletons or shimmer on fast content
- Uneven margins, mixed icon strokes/sizes, or stacked card-inside-card-inside-card borders
- One primary accent smeared across every button, badge, icon, and background (reserve **one** primary filled action per view)

## 5. Self-Check Before Finishing

- Every value aligns to the 4px grid; no stray magic pixels.
- Foreground text and accent-on-surface meet WCAG **>= 4.5:1** (`3:1` for large text >= 24px or bold >= 19px).
- Liquid Glass sits only on floating chrome and honors `prefers-reduced-transparency`.
- Light and dark themes both read crisply with zero unstyled flash or broken borders.
- If a screen already has zero slop, say so plainly and suggest at most 2–3 targeted refinements instead of redesigning for the sake of change.
