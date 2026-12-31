---
name: caliper-verify
description: Diagnose bugs and choose discriminating probes before editing. Verify behavior through real CLI, UI or service entry points and check durable state and external effects. Use for root-cause debugging, regression evidence, boundary and migration tests, delayed jobs, formal verification, model drift and project verification guides.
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

When two attempted fixes fail the same check and rely on the same premise, stop iterating on the fixes. State the shared premise and run an observation whose result would differ if it were false. Revise the diagnosis before changing code again.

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
2. **Find the first divergence.** On a failure that crosses layers, trace back from the symptom to the earliest boundary where the observed value, decision or state differs from the expected one. Compare a failing request with the closest working input or configuration. Inspect the input and output at the suspected boundary using redacted observations or a disposable fixture.
3. **Check exact failure boundaries** — test both sides of every limit (`N` vs `N+1`, empty vs 1 vs many, `None` vs `0` vs `""`, `True` vs `1`, ASCII vs non-ASCII/Unicode).
4. **Test the cause before patching.** Give the two concrete probe inputs, the relevant conditions held fixed, and the observable outcome that would support or refute the hypothesis. Prefer the quickest existing probe that can distinguish the suspected boundary from its neighbor. Run it when available and distinguish a predicted result from one you observed. Trace callers before patching and fix the source of the divergence.
5. **Keep one focused regression test** that fails if the bug returns (quality over coverage theater).

Use [Boundary probes](./references/boundary-probes.md) when the symptom spans multiple components or the first proposed cause still fits both outcomes.

## 4. Testing Discipline

- **Disposable copies for destructive/migration tests:** never run migration experiments on live user data; verify the migrated database contains expected rows **and** no longer contains removed legacy values.
- **Test failure paths, not just happy paths:** stale version (`409`), errors before commit, missing/forbidden role (`401`/`403`), oversized payload (`413`), and clean reopen after flush. For idempotent mutations, simulate a lost response after commit and overlapping retries. Verify one effect, replay of the outcome with the same key and input, conflict on changed input, and independent effects for distinct valid operations.
- **Prove snapshot consistency on the target engine.** For a multi-query invariant, use two connections and coordinate a writer commit between the reader's queries. Assert the derived result uses one snapshot.
- **Verify durability against the promised failure mode.** On disposable storage, check the effective commit settings and inject write or sync failures. For file replacement, interrupt before rename, after rename but before directory sync, and after durable acknowledgement. On reopen, check that recovery handles the pre-acknowledgement states and that acknowledged content and invariants survive. A process-kill test leaves OS caches intact. Verify power-loss or host-failover claims on an equivalent storage stack using the matching fault or mark those claims unverified. Where the promise depends on backups, restore a disposable copy and measure data loss and recovery time.
- **Prove rolling changes at their boundaries.** Follow [Caliper Data](../caliper-data/SKILL.md) for mixed-version reads and writes, interrupted backfill, reconciliation, and rollback or recovery. Follow [Caliper API](../caliper-api/SKILL.md) for baseline schema comparison and supported consumer behavior against the changed server.
- **Test behavior, not implementation:** drive the public interface with concrete inputs and assert user-observable results (return values, error types callers branch on, persisted state, external effects). Judge each test by two edits: breaking the behavior must make it fail; refactoring internals while keeping observable output must keep it passing.
- **Keep tests deterministic:** avoid flaky wall-clock sleeps, pin timezone/locale assumptions, and isolate temp files cleanly.
- **Note sandbox / runtime quirks honestly:** if a test client stalls or a binary is missing, prove it with a minimal repro and document the exact runner flags needed.

## 5. Reusable Project Verification

For a flow someone will need to prove again, use the [project verification template](../templates/VERIFICATION.md). Ground it in the project's documented commands, entry points, fixtures and existing harness. Store the filled guide in `.caliper/VERIFICATION.md` or the project's current verification location. Start with one high-value journey.

Launch an isolated instance, confirm it is ready, drive the real public entry point, and capture both user-visible behavior and relevant side effects (for dry-runs or safe modes, observe skipped files, network, or refs directly rather than trusting the flag name). Run the filled instructions once from a clean start before calling the guide verified. Clean up only resources created for the run and confirm the evidence survives. Mark any unrun steps as unverified.

When an entry point, fixture or expected result changes, compare the affected journey with current source and rerun it. For a maintenance pass, edit only the verification guide and its harness (never product code), re-run the doctor check after any failed drive, and reconcile the feature map against actual entry points. Record which journeys ran, which were unreachable (with the concrete prerequisite), and report the outcome as `clean`, `changed`, or `blocked`. If the app diverges from its documented contract, preserve the failing assertion and report the product gap instead of weakening the guide.

## 6. Performance Evidence

Define the claim, metric, workload and what the timed interval includes. Confirm each run did the intended work inside the timed region and produced correct outputs. Count errors, retries and timeouts. Compare production-equivalent settings (release builds, flags, indexes, connection pools, cache warmth) and representative data; if one side is untuned, you compared configurations, not implementations. Check the limiter ("why not double?") with a profiler/counter in a separate unmeasured run, watch the load generator, and sanity-check physical limits (bandwidth, cores, Amdahl's law — removing 10% speeds up at most ~11%).

For a comparison, run at least **5 alternating runs per side** (`A, B, A, B, …`); a single run is only a ballpark, never a basis for choosing options. Report commands, versions, run count, median, range, and the observed bottleneck. Check the end-to-end flow before generalizing from a microbenchmark. Mark the result `inconclusive` when the difference is within observed noise, the limiter is unknown, a side ran untuned, or work/error counts were unchecked.

## 7. Formal Verification

Use the [formal verification workflow](./references/formal-verification.md) when an invariant matters and example tests leave material gaps. It covers choosing a verifier, tracing assumptions to source, checking a negative control, replaying counterexamples, and refreshing checks after code changes. Report checker results and real implementation results with their own scope.

## 8. Delayed AI Result Regressions

Drive the actual job, deletion or revocation, and dispatch entry points. Hold the provider response with a controllable barrier. Wait until the job reaches the provider, commit the intervening operation independently, then release the stale result. Repeat for deletion, deletion followed by re-creation of the same public ID, supersession, and retention or delivery revocation where supported. For queued effects, commit a valid result first, revoke its authority, then drain the queue through the real dispatch path.

Read storage through a separate connection after completion. Assert the record is still absent, unchanged, or contains only the newer result as appropriate. Check that no stale outbox entry was published and that dispatch made no stale transport call. Use a capture transport in place of external delivery, include a current-job control that commits and sends, and verify that the test detects a missing publication or delivery guard. Measure races and provider acceptance separately if the product promises anything about sends already in flight.

The [delayed-result fixture](https://github.com/monaalpatel/caliper/blob/main/evals/caliper-verify/delayed-results.md) runs this pattern with Python, SQLite and a capture transport.

## 9. Skill Evaluation

Use the [skill evaluation workflow](./references/skill-evaluation.md) when a skill is intended to change agent behavior. Measure which skill was read and whether the task outcome passed. Compare the current revision, updated revision and a no-skill control with matched tasks and an independent grader.

## 10. Optional MCP Server Contract Checks

When a repository exposes or modifies an MCP server, exercise its actual tool contract with the [MCP Inspector](https://github.com/modelcontextprotocol/inspector) (CLI or UI) instead of relying on handwritten docs:

- Run `tools/list` (for example, `npx @modelcontextprotocol/inspector --cli <server-cmd> <args...> --method tools/list`) to confirm registered tool names, descriptions, and JSON schemas match callers.
- Call each changed tool with valid, missing, and boundary/invalid arguments (`--method tools/call`) and verify structured errors, side effects on disposable state, and least-privilege access. Keep production credentials out of Inspector sessions.
