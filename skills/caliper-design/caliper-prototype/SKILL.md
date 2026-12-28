---
name: caliper-prototype
description: Research best-in-class UI patterns before building, create 2–3 genuinely distinct live UI variants behind a switcher to compare visually, and apply optional native platform conventions (React Native/Expo motion or Swift 6) when targeting non-web platforms. Use when a visual/UX direction is open-ended or exploring unfamiliar interaction patterns.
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
