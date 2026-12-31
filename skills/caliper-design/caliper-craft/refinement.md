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

## Verify a redesign preserves the product behavior

When a visual change rewrites markup or moves controls across components, capture the live baseline before editing. Record the primary route, actions and destinations, form submission and validation, keyboard and focus behavior, and selectors used by code or tests. Include the content, brand and layout constraints the brief makes part of the contract. Use a screenshot for visual comparison and an interaction check for wiring.

After the change, replay the affected journeys with the same data, viewport and input method. Check the destination or resulting state as well as what renders. For example, tab through a restyled settings form, submit it and confirm the intended values reach the existing save action. In the review, give the expected and actual value or destination for each regression. For a keyboard check, name the resulting focus target when observed. Record intentional changes and any checks that could not run.

### Compare behavior snapshots

Use project browser tests or recorded journeys to capture the baseline and candidate. Include stable check names for link destinations, form payload and persisted state, keyboard focus and test hooks when relevant. Group values that change together into a single observed object. Normalize only deliberate transient values and remove credentials or personal data before storing an observation.

Pass a JSON file to `python3 compare_interactions.py <file>` or pipe JSON to the same script:

```json
{
  "before": {"scope": "settings / desktop / test account", "checks": {
    "cancel destination": {"observed": "/account"},
    "escape focus": {"observed": "timezone-trigger"}
  }},
  "after": {"scope": "settings / desktop / test account", "checks": {
    "cancel destination": {"observed": "/dashboard"},
    "escape focus": {"observed": "timezone-trigger"}
  }}
}
```

Use `{"gap":"screen reader run unavailable"}` for an unobserved check. Exit `0` means all supplied observations match, `1` means a changed observation needs review, and `2` means incomplete coverage or invalid input. Read the structured rows even when the exit is nonzero. Explain intentional changes with their scope and rationale. The comparison covers the supplied checks. Exercise the UI to establish evidence for additional claims.

## Craft Floor Checks

When refining or finishing a surface, catch these common default-slop habits unless the project brief explicitly calls for them:

- **Elevation & borders:** declare elevation once (border *or* shadow, never a 1px border under a wide soft shadow); avoid zero-offset colored glow halos and one-sided colored accent bars on rounded boxes (use a full border, subtle tint, or leading icon/label).
- **Scaffolds & decoration:** avoid identical icon+heading+text card grids, nested cards, hero-metric templates, kicker/eyebrow labels on every section, and decorative `01`/`02`/`03` numbering when content isn't sequential.
- **Typography & rhythm:** keep body measure at `65–75ch`, display tracking at or above `-0.04em` (`-0.02em` to `-0.03em` usually reads better), and more space above a heading than below it. Reserve monospace for code, data, or measurements.
- **Browser surfaces:** theme text selection, caret, scrollbars, focus rings, underline offset, and tabular numerals from the palette rather than shipping raw browser defaults.
