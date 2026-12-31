---
name: caliper-prototype
description: Research unfamiliar UI patterns, turn observed reference interactions into testable prototype and QA handoffs, and compare distinct live UI variants. Use for open-ended visual direction, reference-based interaction design, or reproducing an observed interaction with the project's own design system.
---

# Caliper Prototype

Explore deliberately before locking into the wrong layout.

## 1. Pre-Build UI Research

When designing an unfamiliar flow or complex widget, study 3–5 strong real-world references and open-source implementations first. Record concrete, reusable specifics — never vague praise:
- **States:** empty, loading, populated, error, disabled, hover/focus/active, selected.
- **Keyboard:** entry shortcut, arrow movement, confirm, dismiss, focus restoration.
- **Motion:** what moves, what stays instant, spring/duration feel.
- **Copy:** exact verb choices, density, label length.
- **Output:** One crisp recommendation with exact tokens/values tailored to this project — or a compact handoff spec.

When a reference informs implementation or QA, turn the useful behavior into project-specific acceptance cases. For each case give the starting state, user action and expected visible result. Label the source observation separately from the acceptance result. Reserve a passing result for a check that actually ran on the prototype. Include changes that should be absent, such as leaving the saved selection intact after `Escape`. Record unseen states as gaps or proposed checks. Use the project's own components, content and visual direction.

For reference-driven implementation, use [Reference acceptance and replay](./reference-replay.md) to carry observations through an original build and check the result.

## 2. Live Variant Prototyping

When the user wants options or a direction isn't settled, build **2–3 genuinely different variants** — never 3 slightly recolored copies of the same card:
- Vary **layout structure, hierarchy, density, or interaction model** across variants.
- Render all variants behind a small, neutral, dev-only floating switcher (e.g., `Variant A / B / C`, persisted in URL query param `?variant=a`, zero animation on swap).
- Use realistic domain data (never lorem ipsum).
- Keep prototype code isolated from production paths; once a variant wins, promote it cleanly and delete the switcher and rejected variants.

## 3. Optional Native Platform Notes (Non-Web Only)

Skip this section on pure web/desktop-web apps.

- **React Native / Expo:** Run gesture-driven motion on the **UI thread** (Reanimated worklets + Gesture Handler, never JS-thread `Animated` for drags). Drive haptic feedback (`expo-haptics`) sparingly on physical detents/confirmations, never on every scroll tick. Respect Dynamic Type, Reduce Motion, and safe areas.
- **Swift 6 / Apple Platforms:** Model UI state with value types (`struct`, `enum`). Stay **single-threaded (`@MainActor`) until profiling proves a bottleneck**; use actors only for truly shared mutable state and watch for **actor reentrancy across `await`**. Use `some` over `any` on hot paths unless heterogeneous storage is required. Prefer SwiftUI semantic colors (`.label`, `.secondaryLabel`), `.glassEffect` only on floating controls/navigation, and verify VoiceOver + Dynamic Type at accessibility sizes.
