# Notes Motion and Layout Regression

The [Notes workspace](notes.html) lets users open a shortcuts panel, edit and save a note, and open the saved list. The evaluation renders it in Chrome. The layout flow uses a loopback server with controlled workspace and save responses and an in-memory note list. The motion flow uses the same markup and deterministic route data. Both variants use the same driver and content.

## Reproduce

From the Caliper checkout, use Node.js 22 and Playwright Core. Set `CHROME_PATH` to Chrome or have the corresponding Playwright Chromium build installed.

```sh
eval_root="$(mktemp -d)"
npm install --prefix "$eval_root/tools" playwright-core@1.66.1
export NODE_PATH="$eval_root/tools/node_modules"
export CHROME_PATH="$(command -v google-chrome)"

baseline=0
node evals/caliper-design/motion-layout.cjs baseline "$eval_root/baseline" || baseline=$?
test "$baseline" -eq 1 &&
  node evals/caliper-design/motion-layout.cjs updated "$eval_root/updated"
```

Exit 1 means a regression assertion failed and exit 2 means the run could not finish. Each run writes a JSON report, plus before/after screenshots for the load and save states at each viewport.

## Motion

The baseline restarts separate entry and exit keyframes. The updated panel stays mounted and changes its semantic state immediately while a CSS transition interpolates the live transform and opacity. When closing, it releases focus and pointer interaction.

The probe pauses the opening animation at 30% and the closing animation at 70%, then drives a real click to reverse each. It samples the computed position and opacity on either side of the input and on the next two frames. The fixture allows under 1 CSS px of immediate movement and under 0.05 opacity change, and requires subsequent movement toward the new target. It also checks five rapid toggles, normal-speed Escape with focus return, a pointer click through the closing panel, and instant open/close with reduced motion. These observations cover behavior in Chrome, with no claim about gesture quality or device frame budgets.

## Layout

The observer is installed before navigation. It records shift values, recent-input flags, affected elements and old/new rectangles. The same run uses cold contexts at 390×844 and 1440×900, with cache disabled, simulated 563 ms network latency, 180,000 bytes/s down and 84,375 bytes/s up, and 4× CPU slowdown at the narrow width. The runner delays the save response until more than 550 ms after activation so the post-response shift is visible beyond Chrome's recent-input exclusion window.

The baseline allowed empty status rows to expand when content arrived. The update reserves room for a status line up front. The regression measures the Save note button during initial load and the Show recent notes button after save. It also computes the largest eligible layout-shift session window for the run. [CLS measurement guidance](https://web.dev/articles/cls)

| Test | Baseline | Updated |
| :--- | :--- | :--- |
| Close at 30% of opening | Visible position and opacity jumped | Immediate samples stayed continuous |
| Reopen at 70% of closing | Opacity jumped | Immediate samples stayed continuous |
| Late status on load and save, both widths | Each tracked control moved 32 CSS px | Both tracked controls moved 0 CSS px |
| CLS at 390 px | Approximately 0.0097 | 0 |
| CLS at 1440 px | Approximately 0.0022 | 0 |

## Retain the Corrections

The [fixture design contract](DESIGN.md) records two verified regressions as scoped rules, each backed by a failing baseline and passing updated run. Vague visual preferences and other product-specific design choices stay outside those rules. Reuse the tests or take a fresh baseline when changing widths, response copy or animation mechanics.
