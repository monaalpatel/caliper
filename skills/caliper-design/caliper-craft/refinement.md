# Product-led critique and refinement

Name the surface, audience, primary job, constraints and intended effect before editing. Use the project's product brief and design contract when available. For working product screens optimize repeated use, comprehension and recovery. For editorial or marketing surfaces find a strong visual idea grounded in real product material and a clear next action. For reading surfaces protect legibility, orientation and continuity.

Evaluate the experience in use. Walk the primary task and one realistic failure or first-use path. Ask where people lose track of system state, face competing actions, have to remember an earlier screen, or cannot recover. Record evidence, user consequence and the smallest correction that would address it. Review technical accessibility and implementation separately with [Caliper Audit](../caliper-audit/SKILL.md).

| Intent | Apply |
| --- | --- |
| Polish and simplify | Fix blocked paths and missing states first. Remove duplicate copy, wrappers and competing actions. Preserve intentional visual cues and exercise the affected interactions again. |
| Make bolder or quieter | Change emphasis with hierarchy, scale, space or composition. Add richness at the moment where it reinforces the product. Tone down decorative chrome before diminishing navigation or control affordances. |
| Improve type, color or layout | Fix reading order and text measure before tuning scale, color or animation. Use semantic tokens, verify theme contrast, and reflow at narrow widths, zoom and long localized strings. |
| Improve first use or recovery | Let an empty state lead to a real first action. Keep entered data and provide a recovery step for failures. Test slow responses, missing data, permission limits and retries. |
| Extract a repeatable pattern | Compare multiple uses, identify shared semantics and interaction states, then reuse or extend an existing component or token. Keep one-off exceptions local. |
| Explore a visual or interaction direction | Use [Caliper Prototype](../caliper-prototype/SKILL.md) for distinct alternatives on one named surface. Compare the same content, task and viewport. Carry the chosen direction into the existing design contract. |

Use [Caliper Copy](../caliper-copy/SKILL.md) for interface language, [Caliper Motion](../caliper-motion/SKILL.md) for feedback and transitions, and [Caliper Systems](../caliper-systems/SKILL.md) for shared primitives. Keep the scope of the correction at the affected component or shared system level justified by the evidence.

## Craft Floor Checks

When refining or finishing a surface, catch these common default-slop habits unless the project brief explicitly calls for them:

- **Elevation & borders:** declare elevation once (border *or* shadow, never a 1px border under a wide soft shadow); avoid zero-offset colored glow halos and one-sided colored accent bars on rounded boxes (use a full border, subtle tint, or leading icon/label).
- **Scaffolds & decoration:** avoid identical icon+heading+text card grids, nested cards, hero-metric templates, kicker/eyebrow labels on every section, and decorative `01`/`02`/`03` numbering when content isn't sequential.
- **Typography & rhythm:** keep body measure at `65–75ch`, display tracking at or above `-0.04em` (`-0.02em` to `-0.03em` usually reads better), and more space above a heading than below it. Reserve monospace for code, data, or measurements.
- **Browser surfaces:** theme text selection, caret, scrollbars, focus rings, underline offset, and tabular numerals from the palette rather than shipping raw browser defaults.
