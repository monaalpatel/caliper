# Rendered Save Flow Audit

## Scope

Caliper's save and retry page was rendered in Chrome 159 on Linux at 390×844 CSS px with touch capability enabled. The audit captured ready and confirmed-error states in light and dark modes. The page exercised real HTTP requests and SQLite writes. The target profile was web. The recorded hit regions and text colors apply to this rendered page and these states.

## Finding and Retest

**Major, measured.** The Note field, Save note and Retry save were each 21 CSS px high before the change. Reproduce by opening the form and by triggering the confirmed save failure. The combination of short controls and touch use made the action harder to acquire. Increase the rendered hit regions using minimum block and inline sizes and preserve separation as the form wraps. The sampled points at the center and inset corners reached the corresponding control. The update raised the measured height to 44 CSS px in both states. [Caliper web target](../../skills/caliper-design/caliper-audit/references/platform-audit.md#measure-and-classify) · [W3C SC 2.5.5 size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)

| Rendered check | Before | After |
| :--- | :--- | :--- |
| Touch target, selected 44×44 CSS px design target | 0 of 8 passed | 8 of 8 passed |
| Body-sized text contrast, selected 4.5:1 threshold | 10 of 10 passed | 10 of 10 passed. Lowest sample 5.33:1. |
| Keyboard save, failure, retry and acknowledgement | Both valid paths passed | Both valid paths passed. The duplicate-write control was still rejected. |

Contrast checks sampled the Note field, action button and visible error status. The dark appearance variant follows the browser's system colors. The measured ratios use [WCAG SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). The size result does not classify WCAG SC 2.5.8 exceptions, native Apple controls, or interactions on device. Native menus, windows, VoiceOver, Safari and physical devices were not exercised. Native target-size profiles were tested separately in the [checker tests](../../tests/test_check_hig.py) against the [Apple Accessibility table](https://developer.apple.com/design/human-interface-guidelines/accessibility).

## Reproduce

Use the dependency setup in the [browser evaluation](README.md#launch-and-doctor). Pass a new evidence path each time.

```sh
node evals/caliper-verify/save-retry.cjs \
  skills/caliper-design/caliper-audit/SKILL.md "$eval_root/hig" --capture-hig
python3 skills/caliper-design/caliper-audit/check_hig.py \
  batch "$eval_root/hig/hig-checks.json" --details
```

The browser run writes screenshots and `hig-checks.json`. The checker returns per-check measurements, the chosen size or contrast threshold, and the guidance link. The evaluation captures direct DOM boxes, sampled hit points, and opaque computed colors for this simple fixture.
