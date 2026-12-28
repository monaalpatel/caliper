---
name: caliper-motion
description: Design, build, choreograph, optimize, audit, or remove web animations and gesture-driven interactions. Enforces Apple fluid-interface springs, 120fps compositor-only properties, interruptibility, reduced-motion, and frequency gates. Use for transitions, modals, drawers, sheets, drags, staggers, janky animations, or motion reviews.
---

# Caliper Motion

Motion earns its place only when it clarifies interaction, spatial origin, or state. Every transition must feel instant, interruptible, and locked to the frame budget (**8ms on 120Hz**, 16.7ms on 60Hz).

## 1. The Gate — Should This Animate?

| Usage Frequency | Decision |
| :--- | :--- |
| **100+ times/day** (keyboard shortcuts, command palette toggle, rapid table navigation) | **No animation. Ever.** Instant state change is craft. |
| **Tens of times/day** (hover, active row, list selection) | Near-imperceptible (`100–150ms`) or none |
| **Occasional** (modals, drawers, popovers, toasts) | Standard fluid transition (`160–280ms` or critically damped spring) |
| **Rare / first-time** (onboarding, empty-to-filled, completion milestone) | Expressive delight budget lives here |

Name the purpose in **one word** before writing code: **Feedback**, **Spatial**, **State**, **Bridge**, **Explanation**, or **Delight**. If you can't name it — don't animate it. Never decorate data the user is trying to read or act on.

## 2. Pick the Cheapest Tool That Works

1. **CSS `transition`** — hover, press, color, simple state toggle.
2. **CSS `@starting-style`** — entry-only mount animation without JS state.
3. **CSS `@keyframes` / WAAPI** — predetermined motion that must stay smooth off the main thread while loading/navigating.
4. **Motion / Framer Motion** — springs, `layout` shifts, exit choreography (`AnimatePresence`), and gesture-driven values.

## 3. Properties & Hard Rules

- **Animate `transform` and `opacity` only.** (`clip-path` is an allowed third for reveals/masks; `height` only for accordions with no transform equivalent.)
- **Never `transition: all`.** Always list exact properties (`transition-property: transform, opacity`).
- **Never `scale(0)`.** Enter from `scale(0.92–0.97)` + `opacity: 0`.
- **Never use `ease-in` for entrances or `ease-out` for exits.** Enter decelerating, exit accelerating (or faster fade/scale-down).
- **Set `transform-origin` at the trigger** for popovers, dropdowns, menus, and tooltips. Modals stay centered.
- **Percentages in `translate()`** adapt cleanly to dynamic element size (`translateY(100%)` over magic pixels).
- **Drive per-frame drag/scroll motion via `ref.current.style` or motion values** — never React state, never inherited CSS variables on a large parent.
- **Keep animated `blur()` <= 20px** (large animated blurs drop frames in Safari/WebView).
- **Ship `@media (prefers-reduced-motion: reduce)` and hover gating together with the animation**, never as a follow-up.

## 4. Curves & Spring Presets

Default to **critically damped** (no overshoot). Reserve slight bounce (`bounce: 0.15–0.2`) **only** when preceded by physical user momentum (flick, throw, drag release).

| Interaction | CSS / Motion Spec |
| :--- | :--- |
| Instant press feedback | `transform: scale(0.97)` on `:active`, `100ms ease-out` |
| Fast UI settle | `cubic-bezier(0.16, 1, 0.3, 1)`, `180ms` |
| Deliberate shift | `cubic-bezier(0.25, 0.46, 0.45, 0.94)`, `240–280ms` |
| Standard spring (no bounce) | `{ type: "spring", bounce: 0, duration: 0.35 }` (or `stiffness: 450, damping: 34`) |
| Momentum / sheet spring | `{ type: "spring", bounce: 0.18, duration: 0.38 }` (or `stiffness: 420, damping: 28, mass: 0.8`) |
| Modal / alert enter & exit | Enter: `scale 0.94→1, y 10→0, opacity 0→1`; Exit: `scale 1→0.96, opacity 1→0` (faster than enter) |
| Staggered group | `30–45ms` delay per item, cap total stagger at `~250ms` so long lists never feel slow |

### Choreography & Quick Vocabulary

- **Together by default:** Related elements inside one container move together unless sequencing clarifies hierarchy. Never make a modal wait for inner items to exit before closing.
- **Motion vocabulary:** *Pop in* (subtle scale `0.94→1` + fade from trigger origin), *Crossfade* (overlapping opacity swap at shared footprint), *Shared-element morph* (continuous geometry/layout transition between states), *Rubber-banding* (non-linear boundary resistance), *Stagger* (capped cascading delay), *Spring settle* (critically damped rest with zero overshoot).

## 5. Direct Manipulation, Gestures & Interruptibility

- **Respond on `pointerdown`, not `click`.**
- **1:1 tracking:** Capture pointer with `setPointerCapture`, preserve the exact grab offset (`clientY - rect.top`), never snap to element center.
- **Always interruptible:** Start new transitions from the **current live presentation value**, never a reset start point. Never lock out input during transitions. Avoid CSS `@keyframes` for anything a user can grab mid-flight.
- **Velocity handoff & momentum:** Track recent pointer deltas + timestamps. On release, pass release velocity into the spring (or normalize `gestureVelocity / remainingDistance` if the API expects relative velocity). Decompose 2D drags into independent X and Y springs.
- **Rubber-banding at limits:** Attenuate drag past boundaries non-linearly instead of hard-clamping.
- **Prevent scroll hijack:** Set `touch-action: pan-y` on horizontal carousels and `touch-action: none` only on dedicated drag handles.

## 6. Performance Diagnostic Table

| Symptom | Root Cause & Fix |
| :--- | :--- |
| Stuttering drawer/sidebar | Animating `width`/`margin`/`left` → swap to `translateX()` |
| Choppy shadow pulse | Animating `box-shadow` → swap to opacity on a pseudo-element or `filter: drop-shadow()` |
| Jank during route load | JS `rAF` animation blocked by main thread → move to CSS or WAAPI |
| Drag lags on long list | Updating React state or parent CSS var → write `transform` directly on the moved node |
| 1px snap at start/end | Add `will-change: transform` **only** after observing the shift; remove when idle |

## 7. Audit & Subtract Mode

When reviewing or cleaning up existing motion:
1. Classify each animation by **frequency** and **purpose**.
2. **Delete first** — remove motion on keyboard actions, high-frequency tables, redundant wrappers, and purely decorative loops.
3. **Flag violations** of `transform`/`opacity` only, `transition: all`, `scale(0)`, non-interruptible flows, missing `prefers-reduced-motion`, or excessive stagger duration.
4. State whether each finding was **verified in code** or **needs real-device timing** (never assume a fast laptop represents mid-range phones or 120Hz displays).
