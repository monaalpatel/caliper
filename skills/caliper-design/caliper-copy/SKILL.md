---
name: caliper-copy
description: Write, edit, and audit interface copy (buttons, headings, empty states, errors, destructive confirmations, permission prompts, toggles, helper text) using Apple HIG clarity and zero-fluff microcopy rules. Use whenever creating or tightening any visible UI string.
---

# Caliper Copy

Every word in an interface competes for attention. An interface shows what the user can do — it does not narrate itself.

## 1. Strip Explanatory Copy

- **Don't describe the feature.** Name the action instead (`+ Connect repository`, not `"No projects yet. Choose a GitHub repo and we'll deploy on every push. + New"`).
- **Don't explain backend mechanics.** Where data is stored, synced, or logged stays out of the UI unless the user must decide based on it.
- **Don't explain undo when the same control undoes it.** A toggle that turns something off turns it back on.
- **Don't restate the page title or empty visuals.** On a `Settings` page, drop `"Manage your settings here."`
- **Keep only the critical consequence.** Irreversible loss, money movement, security locks, or external notifications always stay — everything implied goes.
- **Show how to enable, don't lecture.** Render the `[Upgrade]` or `[Enable]` button instead of writing a paragraph explaining where to go.
- **Exception for invisible rules:** Keep one crisp line (with an icon if helpful) when a user would otherwise try an action and hit a confusing block (e.g., role restriction or format requirement).

## 2. Exact Microcopy Formulas

| Surface | Formula | Weak | Strong |
| :--- | :--- | :--- | :--- |
| **Buttons** | Specific verb + object (1–3 words) | `OK`, `Submit`, `Yes`, `Process`, `Continue` | `Save Changes`, `Delete Payment`, `Send Invite`, `Export PDF` |
| **Empty states** | Context/value + single first action | `No data found.` | `No bookings yet.` + `New Booking` |
| **Errors** | Plain-language cause + calm recovery step (never blame, zero raw codes/jargon, no `Oops!`) | `Invalid input (403). Auth failed.` | `That password doesn't match. Try again or reset it below.` |
| **Destructive dialogs** | `[Action + Object]?` + permanent consequence + explicit buttons | `Are you sure you want to delete this?` `[Yes] [No]` | `Delete "Q4 Roadmap"? All tasks and files inside will be removed permanently.` `[Delete Project] [Cancel]` |
| **Permissions** | User benefit first, then request | `App wants notification access.` | `Get notified when your export finishes. Allow notifications.` |
| **Changes / deltas** | Include comparison baseline | `+12%` | `+12% vs last month` |
| **Placeholders** | Short realistic example or empty — never repeat the label | `Enter your email address here...` | `name@company.com` |

## 3. Voice, Case & Consistency

- **Case:** Sentence case for inline page UI, labels, headings, and captions. Title Case only where native dialog conventions call for it.
- **Punctuation:** No trailing periods on headlines, labels, buttons, captions, or single-line items. Periods only on multi-sentence prose. Zero exclamation marks in app UI.
- **Drop filler:** Cut `please`, `successfully`, `in order to`, `click here`, `welcome back 👋`, `My Settings` → `Settings`, `we`/`I` → focus on the user's work.
- **Positive framing:** `"Use letters only"` instead of `"Don't use numbers or symbols"`.
- **One word per concept:** Lock domain nouns globally — never mix `Workspace` / `Team` / `Organization` for the same entity.
- **Ban AI & marketing clichés:** `seamlessly`, `effortlessly`, `unlock`, `supercharge`, `empower`, `delve`, `elevate`, `game-changing`, `AI-powered`, `magic`.
- **Accessible labels:** Every icon-only button gets a crisp `aria-label` matching its action verb + object (`Close dialog`, `Delete row`).
- **Scannable length:** Aim for **~8–12 words** per hint, error, or confirmation line in plain everyday language (skip idioms and nested clauses).

## 4. Review Output & Self-Audit

When auditing existing UI strings, **quantify defects before rewriting** (counts of filler phrases, overly long strings, `ALL CAPS` leaks, blaming/jargon errors, vague verbs, and weak destructive dialogs) and present changes as a compact **Before → After** list with the rule applied.

**Guardrails — never break during copy cleanups:**
- Preserve dynamic template tokens (`{unit_no}`, `{customer_name}`, etc.) verbatim.
- Never delete `placeholder=" "` (single space) when floating labels depend on `:not(:placeholder-shown) ~ .floating-label` CSS selectors.
- Keep high-stakes financial/destructive confirmation dialogs minimal (entity, amount, mode, date + explicit verb buttons — no fluff paragraphs).
- **Match Backend mutation states & retention policies:** map [`caliper-api`](../../caliper-backend/caliper-api/SKILL.md) outcomes directly to UI copy — **pending/accepted** (`"Saving…"` / `"Check status"`), **durably completed** (`"Saved"` only after the promised storage guarantee is met), and **uncertain** (`"Status unknown. Check status before trying again."`, never imply safe blind resubmission). Match **Delete** (permanent) vs **Archive / Remove** (recoverable) wording strictly to the real restore and retention policy.

Before finalizing any string:
1. Understood in **< 2 seconds**?
2. Trimmed at least **30%** of filler words?
3. Does every error state a **next step**?
4. Do all buttons name the **exact outcome** on click?
