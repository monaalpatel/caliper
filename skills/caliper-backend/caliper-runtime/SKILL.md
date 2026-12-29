---
name: caliper-runtime
description: Implement backend logic with minimal code (Ponytail YAGNI ladder), safe async/concurrency, idempotency, retries, timeouts, and structured error handling. Use for any backend implementation, bug fix, refactor, background job, or dependency choice.
---

# Caliper Runtime

The best code is the code never written. Solve the whole problem with the **smallest complete, safe diff**.

## 1. Smallest Complete Change (YAGNI Ladder)

Walk down and stop at the first option that fully works:
1. **Does it need to exist?** Skip unrequested features, flags, wrappers, and "for later" abstractions — name skipped extras in one line.
2. **Already in this repo?** Reuse existing helpers, services, validators, and patterns the way surrounding code does.
3. **Standard library or platform feature?** Use it before custom code.
4. **Already-installed dependency?** Use it — never add a package for a few lines.
5. **Clear one-liner?** Use it (a clever unreadable one-liner is not short).
6. **Otherwise:** minimum clean code that works.

- **Never cut:** trust-boundary validation, data-loss error handling, transactions, security, accessibility, or explicit user requirements.
- **Subtract before you add:** remove dead weight, redundant validators, and stub references first, then build on the simpler base.
- **Build the lever:** for non-trivial sweeps, migrations, or checks, write the smallest rerunnable script or test instead of working by hand — it becomes the artifact a reviewer can rerun.
- **Shortcuts with known limits** earn one inline comment: `shortcut: <limit>, <when to upgrade>`.
- **Fix root causes once:** before fixing a bug, grep **every caller** of the function you touch and fix it cleanly in shared code.
- **No placeholders:** never ship `TODO`, `FIXME`, `HACK`, or mock stubs in production paths.

## 2. Error Handling & Resilience

- **Never silently swallow exceptions.** Catch the narrowest expected type, log technical context separately (zero secrets/PII/tokens), and surface a calm structured error.
- **Idempotency & double-submit defense:** give each logical side-effecting mutation a durable operation ID or idempotency key, scoped to the appropriate caller or tenant and operation. Enforce uniqueness atomically, bind the key to the original meaningful input, and record the mutation and its outcome in the same transaction when both are local. The same key and input return the recorded result or documented in-progress status. The same key with changed input returns a conflict. Distinct operations can legitimately share amount, entity, and time window.
- **Uncertain write outcomes:** a timeout or lost response can occur after commit, and a failed sync after file replacement can leave persistence uncertain. Retry with the same operation key or look up its status. For external effects, reuse the provider's idempotency key and reconcile uncertain results against provider state before attempting another effect. Define the replay window and the status or reconciliation path when that window ends. Follow [Caliper Data](../caliper-data/SKILL.md) for the durable acknowledgement boundary.
- **Retries with backoff & jitter:** retry only *transient, idempotent* operations with bounded attempts and exponential backoff — never blindly retry non-idempotent writes.
- **Cleanup in `finally`:** release locks, restore sync flags, close handles, and clear mutable sensitive buffers deterministically in `finally`.

## 3. Async & Concurrency Safety

- **Match tool to workload:** use `async/await` for I/O-bound concurrency (network, DB pools); offload CPU-bound work to threads/processes — never block the event loop with synchronous file, crypto, or HTTP calls.
- **Bound everything:** set explicit timeouts on external calls, cap queue/batch sizes, enforce backpressure, and handle cancellation cleanly.
- **Avoid check-then-write races:** enforce uniqueness and state transitions atomically inside the database (`UNIQUE`, conditional `UPDATE ... WHERE version = ?`), not via in-memory `if not exists: insert`.
- **Be explicit with time & encoding:** store/compare timestamps in UTC (timezone-aware ISO-8601), use integer minor units or `Decimal` for money (never floating-point rounding guesses), and encode strings explicitly as UTF-8 for byte counts and constant-time comparisons.

## 4. Logging & Observability

- Emit structured logs for key business mutations, retries, failures, and latency outliers.
- Record **before/after diffs** (minus secrets/PII), actor, resource ID, and request/correlation ID for auditable operations.
- Keep **no-op saves quiet:** compare normalized input against current state before writing noisy updates or audit records.
