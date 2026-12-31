---
name: caliper-systems
description: Architect reusable UI components, design tokens, forms, comboboxes, data grids, calendars, toasts, and component tests across any frontend stack (React, Vue, Svelte, Angular, Web Components, plain HTML/CSS, Tailwind, or native). Uses Mantine MCP as a live component-API reference even in non-Mantine apps. Use when choosing a UI library, building compound components, structuring themes/tokens, or designing complex data-entry/table UIs.
---

# Caliper Systems

Build complex interactive UI from proven accessible primitives and clean API contracts — never reinvent keyboard navigation, focus trapping, portals, or virtualization from scratch.

For machine-readable design tokens or a DESIGN.md migration, use the [design token workflow](./references/design-tokens.md). Preserve the project's theme entry point and existing public token names during adoption.

## 1. Using Mantine MCP as a Cross-Project Reference

Even in projects that **don't install Mantine or React** (e.g., Tailwind + Radix, Vue, Svelte, Angular, or Web Components), query `mantine` MCP (`list_items`, `get_item_doc`, `get_item_props`, `search_docs`, `get_api`) to check best-in-class prop design, accessibility semantics, slots, and state patterns before designing your own component API.

When a project *does* use Mantine:
- Match exact prop names and sub-components from Mantine MCP.
- Prefer **one `filled` primary action per view**; keep secondary actions `default`.
- Use Mantine theme tokens and `createVarsResolver` instead of scattered inline overrides.
- Check mobile layout at `390px` width (no horizontal page scroll).

## 2. Architecture Patterns by Surface

| Surface | Design Pattern & Guardrails |
| :--- | :--- |
| **Tokens & Theming** | Separate **primitive ramps** → **semantic tokens** (`bg`, `surface`, `border`, `text-primary/secondary/muted`, `accent`) → **component slots**. Support light/dark via CSS custom properties, never duplicated JS style trees. Resolve overrides with **`project > global > defaults`** precedence and refuse saving unreadable palettes (`< 4.5:1` body/link contrast). Keep one explicit **z-index ladder** (`base: 1`, `dropdown: 100`, `sticky: 200`, `overlay: 900`, `modal: 1000`, `toast: 1100`, `tooltip: 1200`). |
| **Compound Components** | Share state via React Context, expose clear sub-components (`Root`, `Trigger`, `Content`, `Item`), forward refs, merge `className` and event handlers, and support both controlled (`value` + `onChange`) and uncontrolled (`defaultValue`) modes. |
| **Forms** | Keep draft state typed and validated with a schema (Zod/Valibot/Pydantic parity). Track `dirty` and `touched` explicitly; compare normalized drafts against an immutable baseline before submitting no-op edits. Disable submit + show inline status while in flight to prevent double-submits. |
| **Combobox / Select / Tags** | Full ARIA combobox roles, keyboard arrow/Enter/Escape/Home/End navigation, debounced async search with abortable requests, explicit loading/empty/error states, and clear selected-value removal. |
| **Data Grids (1k+ rows)** | Separate headless table state (sorting, filtering, pagination, selection — e.g. TanStack Table) from rendering. Virtualize large row sets (`react-window` / TanStack Virtual) to keep DOM lean, pin key columns intentionally, use `tabular-nums`, and keep bulk actions explicit in a contextual bar. |
| **Calendars & Schedules** | Keep timezone/locale math explicit and pure. Distinguish unavailable/blocked dates with both visual state and accessible reason text. Enforce range invariants (no crossing blocked days) in one shared helper. |
| **Toasts / Feedback** | Mount a single root toaster with theme sync and proper `z-index` above modals/drawers. Deduplicate rapid repeated toasts with stable `id`s, support promise/loading transitions, and keep copy crisp via `caliper-copy`. Never trap critical errors solely inside auto-dismissing toasts. |
| **Component Testing** | Test through user-facing queries (role, label, text) via React Testing Library + `user-event`. Stub missing jsdom APIs (`ResizeObserver`, `matchMedia`, `scrollIntoView`) once in setup. Verify portals, Escape/focus restoration, validation errors, and fake-timer async states. |

## 3. Picking Frontend Libraries (Bias to Lean)

Before adding any dependency, check:
1. Can native HTML/CSS (`<dialog>`, `popover`, CSS `@layer`, container queries, `:has()`) or an already-installed dependency solve it cleanly?
2. Is it accessible out of the box (focus, keyboard, ARIA)?
3. Is it actively maintained, tree-shakeable, and compatible with the project's React/TS version?
4. **Never** add a library for a few lines of code; **always** prefer battle-tested primitives for dialogs, popovers, comboboxes, drawers, command palettes, date pickers, OTP inputs, and list virtualization.

**Proven defaults (check against installed deps first):** Radix / Base UI (accessible primitives), Sonner (toasts), Vaul (drawers/sheets), `cmdk` (command menus), TanStack Table + TanStack Virtual or `react-window` (large grids), Recharts (charts), `motion` / `framer-motion` (springs & exits).
