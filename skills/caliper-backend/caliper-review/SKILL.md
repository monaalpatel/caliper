---
name: caliper-review
description: Review diffs, PRs and repos, test blast-radius assumptions through real code, triage issue reports, and maintain debt ledgers and runbooks. Use for "review this", "what could this break", "prove this change is safe", issue triage, or technical debt. Reviews are read-only unless fixes are requested.
---

# Caliper Review

Review code like the senior engineer who gets paged when it breaks. Priority order: **correct → safe → holds under load → tested → fast → lean**.

## 1. Understand Before Judging

- **Diff/PR review:** read the diff **plus** connected callers, callees, tests, and config. Grep every caller when a signature, return value, or behavior changes.
- **Whole-repo audit:** read README, build/deploy config, dependencies, entry points, and tests first; trace main flows (input, auth, money, writes, background jobs) end-to-end.
- **State assumed load** (single-user desktop vs concurrent multi-user service) so scale findings stay calibrated.

For a refactor, pick one rule that callers must currently enforce (such as write order or retry semantics). List the call sites that must know it and ask where that rule would move if the proposed abstraction were removed. A useful shared interface owns the rule and lets callers and tests exercise it through the public contract. If the same decisions still live in every caller, simplify the design before adding another layer. Keep independently useful boundaries such as authorization, adapters for real dependencies, and transaction ownership.

For a proposal spanning several callers, apply the [shared interface review](./interface-review.md) before recommending a new layer.

## 2. Six Check Categories (Plus Surgical Diff Gate)

1. **Bug:** wrong result, crash, missed edge case (empty, zero, rounding, time zones, last item), broken caller, partial fix.
2. **Risk:** missing auth/input check, injection, weak randomness, leaked secret, swallowed error, wrong write order, missing transaction/rollback.
3. **Scale:** check-then-write races, N+1 queries, unbounded lists/memory, `O(n^2)` hot paths, per-process state that should be shared.
4. **Missing test:** risky new branch, parser, money math, auth, or data write with no test that fails when it breaks.
5. **Speed:** real slowdowns or repeated work in hot loops.
6. **Lean & Surgical (YAGNI / complexity check):** dead code, unused flags, duplicate helpers (name existing path), speculative abstractions, functions mixing unrelated jobs, comment/whitespace noise, drive-by refactors, hidden assumptions.

**Hard filter:** Every finding requires a **concrete failure case** (*"this input/state produces this wrong result"*). No style taste, no vague `"consider"`, no guessing unused code without grepping the whole tree (incl. dynamic/string refs). Respect marked `shortcut: <limit>, <when to upgrade>` comments unless current load crosses the limit.

## 3. Plain-English Output Format

Start with **`What this change does:`** (or `What this repo does:` + assumed load) in 2–3 crisp sentences.

Group findings numbered across groups (skip empty groups):
- **Must fix:** bug, security, data loss, breaks at expected load.
- **Should fix:** risky untested code, real slowness, duplication, mixed jobs, bloat.
- **Nice to have:** small speed-ups, shorter forms.

For each finding give: **What / Problem / Fix / If skipped**. End with:
- `Verdict: Ship.` or `Verdict: fix <numbers> first.`
- `Lean: -<N> lines possible.` (and `-<M> deps` for repo audits)
- `Not checked:` anything skipped or unverified.

## 4. Debt Ledger Mode

Scan for `shortcut:` (and legacy `ponytail:`) comments across the repository and report location, limit, and upgrade trigger — changes no code.

## 5. Continuous Runbook Reinforcement Loop (`.caliper/RUNBOOK.md`)

Make every backend session smarter than the last (mirroring `.caliper/DESIGN.md` for UI):
- **Before work:** silently read `.caliper/RUNBOOK.md` (fallback: root `RUNBOOK.md`; copy starter from [`../templates/RUNBOOK.md`](../templates/RUNBOOK.md) into `.caliper/RUNBOOK.md` if missing) and apply its guardrails.
- **After reviews, bugs, or verified findings:** during **read-only** reviews/audits, **propose** ready-to-paste `.caliper/RUNBOOK.md` entries for later application (do not mutate files). When edits are authorized, record recurring `Must fix` findings, root-cause bugs, migration traps, or tooling quirks directly:
  - `- **[YYYY-MM-DD] Short rule**`
  - `  Why: <concrete failure or finding>`
  - `  Do instead: <exact repeatable action>`
- **Project vs. global promotion (safety rule):** write project-specific rules straight into the repo's runbook; **propose** truly universal engineering patterns for `caliper-backend` explicitly instead of silently editing the global plugin (so one repo never pollutes every other project).
- **Curate strictly:** priority-sort (highest impact first), merge duplicates, prune stale notes, and cap at **10 rules per category** (never turn it into a chronological journal).
- **Fix recurring mistake classes at the highest level that works:** (1) architecture (single source of truth, delete old paths), (2) types, lint, or CI check whose error names the fix, (3) behavioral test, and (4) docs or runbook rules last (only for judgment calls). Link executable checks from `.caliper/RUNBOOK.md`.

## 6. Blast-Radius Review

Use when asked about downstream breakage or when a change crosses a shared boundary and its safety depends on behavior outside the diff.

1. **Trace the effect.** Identify the changed contract and the affected entry points and consumers. Follow it through configuration, serialized data, persistent state, external effects and timing when relevant. Use [Source-backed codebase mapping](../caliper-spec/references/codebase-mapping.md) when callers or runtime bindings are uncertain. Inspect the installed dependency version and local patches if the change relies on dependency behavior.
2. **Name the critical assumption.** Write one falsifiable sentence about the fact the change depends on. Add a second only for an independent failure mode. Name the input or state that could violate each assumption and the user-visible consequence. Rank plausible risks by impact and likelihood.
3. **Design a check that can fail.** Write down what you expect when the assumption holds and what observation would refute it. Reuse the closest existing harness and drive the real public entry point or the exact production code. Use disposable state and stub only external boundaries that cannot safely be exercised. In a read-only review, keep new probes in temporary storage. When feasible, verify the check rejects a broken fixture or covers both sides of the boundary.
4. **Run it and inspect effects.** Record the command, relevant version and inputs, observed result, and side effects. Query the state the real consumer sees, such as a database row, Git ref, file, queued job or response. A successful exit or screen alone may miss breakage. Use [Caliper Verify](../caliper-verify/SKILL.md) for evidence quality and cleanup.
5. **Report the boundary of the proof.** Lead with the assumption, mark it `held in tested scope`, `refuted`, or `unverified`, and state the highest evidence level reached:
   1. asserted only → 2. cited `file:line` → 3. walked failure path → 4. ran real code → 5. reproduced in the running app.
   List confirmed risks with source locations, concerns cleared by the check, and material cases still open. Recommend the cheapest rerunnable check before merge. If a required safety assumption is unverified, keep the review verdict open.

## 7. Issue Triage

Read the original report, updates, and accessible evidence. Capture the affected build, expected and observed behavior, and reproducible trigger. Check linked work and available trackers for duplicates. Trace the reported action far enough to distinguish the symptom surface from the likely owner, and label any inference.

Return a classification (bug, performance, feature request, duplicate, or needs evidence), the supporting evidence, and the next action. If an issue was marked fixed, verify the exact reported path on the affected release or a comparable supported build before closing it. Draft replies and tracker changes when useful. Publish only with existing authorization.
