---
name: caliper-verify
description: Enforce evidence-backed verification, root-cause debugging, boundary/migration testing, and honest reporting of unverified items. Use after edits, before claiming anything is done/fixed, or when investigating failing tests, stalls, or unexpected runtime behavior.
---

# Caliper Verify

**One rule above all:** Report what actually happened, not what you intended. Claims of "done", "fixed", or "verified" must rest on output observed in this session **after the last relevant edit**.

## 1. The 6 Reliability Invariants

1. **Ground before mutating:** read the target, its callers, and its tests before editing.
2. **Stay in scope:** modify only files required by the task; leave unrelated changes untouched.
3. **Completion needs fresh evidence:** stale test runs and self-review do not count.
4. **Never exact-retry a failure:** change diagnosis, context, or strategy before retrying a failed command or approach.
5. **Satisfy the actual contract:** check every acceptance criterion individually — generic "tests passed" does not prove unrelated edge cases.
6. **Say what you can't verify:** explicitly mark environment limits, skipped tests, or unverified hardware/OS paths instead of guessing.

## 2. Verification Hierarchy (Strongest First)

Pick the strongest practical check available:
1. **End-to-end / runtime execution** (real HTTP route, real CLI, real disposable database/container).
2. **Targeted unit/integration suite** covering the changed code and callers.
3. **Typecheck / compile / import check** (including clean import checks without relying on hidden env vars like `PYTHONPATH` when CLI scripts run standalone).
4. **Static analysis / linter / security check.**
5. **Minimal executable reproducer** (especially for bug fixes — prove it failed before and passes after).
6. **Structural diff check** (`git diff --check`, caller grep).

For formal verification summaries, end clearly with `VERDICT: PASS` or `VERDICT: FAIL -- <reason>`.

## 3. Root-Cause Debugging Loop

1. **Reproduce minimally** (short timeout if a client/subprocess can hang).
2. **Isolate the layer:** environment/sandbox vs import/config vs validation vs business logic vs persistence.
3. **Check exact failure boundaries** — test both sides of every limit (`N` vs `N+1`, empty vs 1 vs many, `None` vs `0` vs `""`, `True` vs `1`, ASCII vs non-ASCII/Unicode).
4. **Trace all callers** before patching; fix once at the root cause.
5. **Keep one focused regression test** that fails if the bug returns (quality over coverage theater).

## 4. Testing Discipline

- **Disposable copies for destructive/migration tests:** never run migration experiments on live user data; verify the migrated database contains expected rows **and** no longer contains removed legacy values.
- **Test failure paths, not just happy paths:** stale version (`409`), double-submit, rollback on error, missing/forbidden role (`401`/`403`), oversized payload (`413`), and clean reopen after flush.
- **Keep tests deterministic:** avoid flaky wall-clock sleeps, pin timezone/locale assumptions, and isolate temp files cleanly.
- **Note sandbox / runtime quirks honestly:** if a test client stalls or a binary is missing, prove it with a minimal repro and document the exact runner flags needed.
