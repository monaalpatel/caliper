# Platform Audit and Evidence

## Select the Surface

Record the target OS and supported versions, UI framework, relevant input modes and the artifact you inspected. A screenshot can support a layout observation. Live interaction, accessibility inspection or source evidence is needed for claims about behavior. Identify each surface separately when one app ships both a native shell and web content.

Use the smallest relevant subset of these checks. Open the linked source and cite the relevant heading for each finding. Label local design preferences and recommendations separately from observed violations.

| Surface | Checks to consider |
| :--- | :--- |
| iOS | Check navigation versus actions, layout near system chrome and the on-screen keyboard, text scaling, touch target size and alternatives to gestures. [Designing for iOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-ios) · [Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) |
| iPadOS | Resize from compact to wide. Check sidebar and detail continuity, focus and keyboard access, and reachability with touch and pointer. [Designing for iPadOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-ipados) · [Split views](https://developer.apple.com/design/human-interface-guidelines/split-views) |
| macOS | Test whether applicable commands are available in the native menu bar, whether standard shortcuts coexist with text entry and focus, and whether window resizing and window controls preserve the task. [The menu bar](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar) · [Keyboard shortcuts](https://developer.apple.com/design/human-interface-guidelines/keyboard-shortcuts) · [Windows](https://developer.apple.com/design/human-interface-guidelines/windows) |
| watchOS | Check glanceable primary information, reachable controls and relevant Digital Crown navigation. [Designing for watchOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-watchos) |
| tvOS | Drive the interface by remote focus. Verify the focus indicator and a path to and from each required action. [Designing for tvOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-tvos) · [Focus and selection](https://developer.apple.com/design/human-interface-guidelines/focus-and-selection) |
| visionOS | Check targeting with the supported input, including indirect selection, and test focus and readability in the intended environment. [Designing for visionOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-visionos) |
| Browser | Test actual keyboard and pointer behavior, touch geometry in CSS pixels, reflow, zoom and web accessibility. Apple guidance can inform the design, while native menu, window, and system behavior need the native host. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) |

For Flutter or React Native on Apple OSes, evaluate the host's actual hit regions and accessibility nodes. For Electron and Tauri, test web content and native shell commands at their own entry points. Name the framework's fix and inspect its current API before recommending it.

## Measure and Classify

- Review in five ordered lenses: **1. Accessibility** (`Critical` — contrast, targets, labels, keyboard, reduced motion/transparency, largest text scale), **2. Platform conventions** (`High` — navigation, menus, safe areas, non-hover access on touch), **3. Visual design & craft** (`High`/`Medium` — hierarchy, semantic light/dark color, Liquid Glass restraint), **4. Interaction** (`Medium` — loading, inline feedback, destructive warnings, undo), and **5. Copy** (`Medium` — verb clarity, consistent terms, recovery errors). Use observed impact to assign final severity.
- In source code, also watch for common blockers: hand-drawn Apple Pay buttons or altered marks (App Store rejection risk — use `PayWithApplePayButton`, `PKPaymentButton`, or `<apple-pay-button>`), essential controls hidden solely behind hover on touch-capable targets, fixed-width layouts breaking split/resizable windows, and custom blur/glass missing `prefers-reduced-transparency` / `accessibilityReduceTransparency` fallbacks.
- Use [Apple Accessibility, Mobility](https://developer.apple.com/design/human-interface-guidelines/accessibility) for the platform's default and minimum control sizes. Select a profile in [check_hig.py](../check_hig.py) with `target W H --platform ios|ipados|macos|watchos|tvos|visionos`. Pass measured hit bounds in points. `below-target` on a native profile means the result missed the default size while meeting the listed minimum. `below-minimum` identifies a separate shortfall. Both return exit 1 against the recommended target.
- Select `--platform web` for Caliper's 44 CSS px touch target. Assess [WCAG 2.2 SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) with its own thresholds, spacing and exceptions. Ratios from `contrast` use [WCAG SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) thresholds. Sample the actual foreground and composited background for each relevant state. Resolve text scale, opacity and blending before the calculation.
- Use `batch audit.json --details` for measurements and source links per check. A result from a touch-capable browser viewport covers the sampled web controls. Record Apple device, simulator, system settings and assistive technology separately when those checks are run.

## Report a Finding

Record the severity and result, platform and input mode, observed control and state, reproduction steps, measured and expected behavior, user impact, and a proposed fix in the current framework. Cite the primary title, section and URL. Attach a screenshot, trace or source location as evidence. Label the evidence as live behavior, measurement, source observation or unverified. A gap in access stays unverified.

List exercised checks that passed alongside concrete findings. Calibrate the summary to the tested screens and devices. See the [rendered save flow audit](https://github.com/monaalpatel/caliper/blob/main/evals/caliper-verify/save-hig.md) for a before-and-after example.
