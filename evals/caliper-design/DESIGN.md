# Notes Fixture Design Contract

Applies to the [Notes browser fixture](notes.html). The rules below come from observed regressions in the baseline. They describe behavior this fixture needs to preserve.

## Learned Design Rules

### Motion & Interaction

- **[2026-12-29] Reverse the shortcut panel from its visible position.**
  Why: Reversing the baseline entrance jumped the panel to its fully open pose before closing.
  Do instead: Keep one mounted disclosure and change its open state immediately. Transition its current opacity and transform to the new state. Test both directions during motion, the final state after rapid toggles, and Escape focus return. [Regression](motion-layout.md#motion)

### Visual & Layout

- **[2026-12-29] Reserve status space before a response arrives.**
  Why: An empty row gained height when workspace or save status arrived and moved an actionable control by 32 CSS px at both tested widths.
  Do instead: Keep sufficient space for the expected status message at ready and pending. Verify the space against the longest supported message and verify neighboring actions stay put on delayed responses. [Regression](motion-layout.md#layout)
