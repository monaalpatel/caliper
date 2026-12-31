---
name: caliper-audit
description: Audit interfaces for Apple HIG guidance, accessibility, visual regression, and layout resilience. Use for keyboard and screen-reader checks, contrast and target measurements, and diagnosing unexpected shifts or calculating CLS from live pages or layout-shift traces. Use for deterministic web UI scans, named anti-pattern rules, and suppression review.
---

# Caliper Audit

Catch the bugs demos and fast laptops hide — before users hit them.

For an Apple-platform or cross-platform review, load the [platform audit and evidence workflow](./references/platform-audit.md). Select the intended OS, UI framework and input modes before applying checks. On the web, use CSS measurements and the relevant web criteria. Record where Apple guidance informs a design judgment.

For an existing web surface, use the [UI detector workflow](./references/ui-detector.md) to scan changed markup and styles, review named findings and waivers, and confirm the priority issues on the rendered task.

## 1. HIG Contrast, Target & Accessibility Scorecard

Run exact checks whenever auditing a screen (or compute programmatically):
- **Normal text contrast:** `>= 4.5:1` (WCAG AA). **Large text** (>= 24px or bold >= 19px) & essential UI icons/borders: `>= 3:1`.
  - Classic trap: `#8E8E93` on `#FFFFFF` is only `3.26:1` (fails normal text — use `#6E6E73` or darker).
- **Touch / hit targets:** Measure the interactive region. Use the selected Apple platform's default size and published minimum, in platform points. For touch web UI, Caliper targets `44×44` CSS px. Assess [WCAG 2.2 SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) separately with its `24×24` CSS px criterion and exceptions.
- **Dynamic backgrounds:** Re-test contrast over translucent chrome against the **busiest** region beneath it and with `prefers-reduced-transparency: reduce`.
- **Keyboard & screen readers (WCAG 2.2 A/AA — Scan → Fix → Verify):** Never use clickable `<div onClick>` — use native `<button>`/`<a>`. Every `<img>` needs meaningful `alt` (or `alt=""` if decorative). Every icon-only control has an accessible name, focus order matches visual order, `focus-visible` ring is clear, dialogs trap and restore focus on Escape, and real forms link `<label htmlFor>` to inputs. Classify findings as **Critical** (blocks access / ship-blocker), **Major** (significant barrier), or **Minor** (friction).
- **Visual-proof posture:** Assume a UI fix has **not** succeeded until confirmed on rendered pixels (screenshots across desktop/mobile, light/dark, and empty/loading/error/focus/disabled states) — code review alone misses clipped labels, broken contrast over glass, and awkward alignment.
- **Scorecard rubric:** Start at `100` after running at least one check and subtract `10` per measurable failure. Use the score to prioritize fixes and record the actual violations. Tag each finding as **verified in code/tool** or **needs device test**. Run [`./check_hig.py`](./check_hig.py) (`contrast`, `target`, or `batch audit.json`) for the measured checks. Batch input requires a nonempty `checks` array.
- **Source-backed results:** Use `target W H --platform <profile>` for platform measurements or `batch audit.json --details` for a per-check record. Review the observed behavior, rule and scope together. A measured geometry or contrast result covers that check only.

### Accessibility Verification

1. **Scan the rendered flow.** Use the project's accessibility scanner, such as [Playwright with axe](https://playwright.dev/docs/accessibility-testing) (`@axe-core/playwright`), wherever available. Drive into each changed interactive state (open overlays, form validation errors, empty/loaded states, dark mode) *before* calling `new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze()` — scanning only the initial page misses most defects, and automated scans still require keyboard and screen-reader checks.
2. **Complete the flow with a keyboard.** Try Tab and Shift+Tab, activation, Escape and focus return where relevant. Confirm sticky headers and overlays leave the focused control visible. For drag interactions, try a single-pointer alternative such as move buttons.
3. **Repeat with a supported screen reader.** Use an available pairing such as VoiceOver with Safari or NVDA with Firefox. Verify meaningful names, roles and states, field errors, and announcements for dynamic results or status. Record the pairing and flows tested. Mark any unavailable manual checks as unverified.
4. **Fix and retest.** Record the affected flow, steps, expected and observed behavior, severity, and the WCAG criterion where applicable. Retest the original steps and report coverage for each method. A contrast score or automated scan covers only the checks it ran.

### Visual Regression

1. **Use the project's screenshot tooling** for changed shared components and critical flows. Reuse its comparison workflow when available. Otherwise capture before-and-after screenshots for manual review.
2. **Make captures reproducible.** Match the browser, viewport, device scale, theme, locale, and realistic fixtures. Freeze changing timestamps and data where possible, wait for fonts and assets to load, and capture a stable state. Inspect motion separately when motion is the behavior under review.
3. **Review the relevant state matrix.** Pick the smallest set that covers changed states, such as narrow and wide layouts, light and dark, empty/error, or focus. Inspect the expected image, actual image, and diff. Update baselines only after reviewing the intentional changes. Record evidence and any untested browser or state.

### Dieter Rams Holistic Design Review (0–3 Per Principle)

When asked for a deep design critique leading to a plan, score each principle **0–3** with concrete evidence (`file:line`, measured value, or screenshot region) and emit one verdict — **`NEW`**, **`REFINE`**, or **`REDESIGN`**:
1. **Innovative** · 2. **Useful** · 3. **Aesthetic** · 4. **Understandable** · 5. **Unobtrusive** · 6. **Honest** (no dark patterns / inflated claims) · 7. **Long-lasting** · 8. **Thorough down to the last detail** (all states + focus + motion) · 9. **Resource-light** (bundle weight, cognitive load, idle animations) · 10. **As little design as possible**.

## 2. Worst-Case Data Stress Test

Never trust demo data (`Jane Doe`, `jane@acme.com`, `12 members`). Build a realistic, schema-backed worst-case fixture (never random `"aaaa..."` junk) and test through the **same data boundary**:

| Category | Realistic Worst Cases |
| :--- | :--- |
| **Text** | Long hyphenated name (`Aleksandra Wiśniewska-Kowalczyk`), 1-letter name (`Jo`), non-Latin/CJK/RTL, emoji |
| **Identifiers** | Unbreakable long email (`bartholomew.fitzgerald@northwind-industries-holdings.example.com`), long SKU/URL |
| **Optionality** | Missing avatar, null subtitle/role, blank phone/address (watch for orphaned dashes/commas) |
| **Numbers** | `0`, `1` (pluralization: `"1 item"` not `"1 items"`), `9 → 10` width shift, `1,284,992.50`, negative currency |
| **Collections** | Empty (`0` rows), single (`1` row), realistic upper bound (`1,000+` rows for unpaginated perf) |
| **Viewports** | Actual container width, `320–390px` narrow, widest desktop, `200%` browser zoom, dark mode, RTL if supported |

Mix failures across the first visible rows. Put any `Demo / Worst case` toggle strictly behind a dev-only flag/route — **never** hand-edit markup or CSS to fake a break. **Report before editing** when truncation vs wrapping vs hiding is a design decision.

## 3. Layout Shift (CLS) Hunting & Fixes

Test cold (cache disabled), throttled (Slow 4G + 4x CPU on mobile), at **390×844** and **1440×900** — and check **post-interaction** shifts, not just initial load:
- **Fix the cause, never hide the jump.** Never mask shifts with delayed fades or `min-height: 100vh`.
- Reserve explicit dimensions (`aspect-ratio`, `width`/`height`, skeleton matching final row height).
- Apply `font-variant-numeric: tabular-nums` on dynamic counters, timers, and numeric columns.
- Give swapping button labels (`Copy` → `Copied`) a stable width or overlay so neighboring controls don't shift.
- Reserve inline validation message space or render non-shifting feedback so submit buttons don't jump away mid-click.
- Match fallback font metrics (`size-adjust` / `ascent-override`) to avoid font-swap reflow.
- Measure CLS via `PerformanceObserver({ type: "layout-shift", buffered: true })` (largest session window of non-input shifts < 1s apart, max 5s window). Record before/after evidence when a browser is available.
- For an exported trace, sort entries by event time and exclude recent-input entries before grouping. Use the maximum eligible session-window sum across the flow, rather than summing the whole trace or resetting at a phase label. Keep exact timestamps and unrounded scores until reporting, and name the contributing events.
- Install the observer before page code runs and use the same harness, viewport, throttling, data and actions before and after the change. Capture the shifted elements' identifiers and old/new rectangles. Keep shifts with recent input visible in the diagnostic report even when they are excluded from CLS. Judge whether the movement was an expected response to the user's action.
- Drive a slow response after an input as well as late content on first load. Track the position of the affected control directly to catch changes that a single aggregate score can hide. Classify each shift as **Mis-tap** (interactive control moves while tappable), **Jump** (visible unrequested move), or **Jitter** (small repeated width/border shift). Report the viewport, trigger, shift value, affected element, pixel movement and coverage. Record before/after screenshots or video when they establish the finding. See the [layout regression example](https://github.com/monaalpatel/caliper/blob/main/evals/caliper-design/motion-layout.md) and [CLS measurement guidance](https://web.dev/articles/cls).

## 4. Mobile-Native Web Checklist

Use CSS platform capabilities and media queries — **never** user-agent sniffing or `useIsTouchDevice()`:

| Symptom | Fix |
| :--- | :--- |
| Hover sticks after tap | `@media (hover: hover) and (pointer: fine) { ... }` |
| Gray/blue flash on tap | `html { -webkit-tap-highlight-color: transparent; }` + explicit `:active` feedback |
| Wrong full-screen height | `100dvh` (app shell) or `100svh` (hero) instead of `100vh` |
| iOS zooms on input focus | Minimum `font-size: 16px` on inputs (**never** disable pinch zoom!) |
| Laggy tap response | `:active` feedback on press + `touch-action: manipulation` |
| Pull-to-refresh hijacks scroll | `overscroll-behavior: none` on shell/scroll container (where appropriate) |
| Notch/home-bar clipping | `viewport-fit=cover` + `env(safe-area-inset-*)` |
| Long-press selects button text | `user-select: none` on buttons/chrome only (never body text) |
| Horizontal carousel scrolls vertically | `touch-action: pan-y` on the track |
| Status bar mismatch | `<meta name="theme-color" media="(prefers-color-scheme: ...)">` |

Always state what still requires **real phone hardware** verification (sticky hover, safe areas, virtual keyboard, rubber-banding).

## 5. Field-Tested Production UI Lessons

Real regressions caught in production apps — check these automatically on complex screens:
- **Rich-text editor ↔ Print/PDF parity:** CSS resets (e.g., Tailwind v4 Preflight) strip `ul`/`ol`/`h1–h4`/`blockquote`/`b`/`i`/`u`/`s`/`sup`/`sub`/`hr`, and `:root { font-synthesis: none }` disables bold/italic on faces lacking explicit weights. Restore WYSIWYG defaults and `font-synthesis: weight style` inside the editor, flush editor values before export, and embed local print fonts conditionally (only when referenced) so bulk exports stay fast.
- **Document & preview chrome:** Keep review/action toolbars **outside** the scrollable paper/canvas pane so controls stay reachable while scrolling long drafts or panning narrow screens. If previews render in Shadow DOM, inspect and assert through `.shadowRoot`.
- **120fps split-pane scroll sync:** Never call `getBoundingClientRect()` on every scroll tick. Debounce per page, force `scroll-behavior: auto !important` inside synced panes, and guard against feedback loops with an `ignoreUntil` timestamp lock.
- **Keyboard-handler collisions:** Global Enter-to-next-field handlers hijack custom `[role="dialog"]` pickers and filters. Give those dialogs an explicit opt-out attribute (e.g., `data-native-submit="true"`).
- **StrictMode & no-op saves:** Defer effect-started fetches until cleanup can mark the first mount inactive, abort stale requests on selection change, and compare normalized form drafts to an immutable baseline so opening/reverting/re-saving sends zero API requests.
- **Role-scoped chrome:** Reserve internal role labels and administrative metadata for admin views — keep standard users' sidebar and personal profile focused on identity and day-to-day actions.
- **Muted-text & weight traps:** Soft warm grays (e.g., `#A8A199` on `#FAF8F5`) look refined but fail `4.5:1` contrast — always run `check_hig.py` on muted/caption tokens in **both** light and dark themes. Avoid compensating for weak spacing with heavy `700–900` weights, and avoid hardcoding `100vh` on app shells (`100dvh` avoids mobile chrome clipping).

## 6. Continuous Reinforcement Loop (Taste & Mistake Memory)

Record lessons that will help on the next relevant screen:
1. **Before editing:** Read `.caliper/DESIGN.md` (fallback: root `DESIGN.md`; copy starter from [`../templates/DESIGN.md`](../templates/DESIGN.md) into `.caliper/DESIGN.md` if missing).
2. **After a design correction or verified regression:** Use [Design corrections](./references/design-corrections.md) to decide whether to narrow an existing rule, add a project rule, propose a check, or leave the correction scoped to one screen. Distinguish verified behavior from a user preference.
3. **Stay lean:** Priority-sort, cap at **10 rules per category**, and prune superseded rules. Preserve the evidence and reason with each retained rule.
