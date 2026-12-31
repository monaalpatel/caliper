---
name: caliper-backend
description: Stack-agnostic backend router for any language or runtime (Node, Python, Go, Rust, C/C++, Java). Covers specs, contracts, API design (REST/GraphQL/gRPC), validation, databases, SQL/NoSQL schemas, migrations, transactions, indexes, caching, queues, concurrency, idempotency, retries, debugging, boundary probes, testing, benchmarks, formal verification, statecharts, blast-radius/PR review, shared interface refactors, and source-backed impact tracing. Load only the relevant module below.
---

# Caliper Backend

One entry point for backend architecture, implementation, verification, and review. Load **only the module(s)** the task actually needs.

## Routing Table

| Task | Load Module |
| :--- | :--- |
| New feature, schema/API contract, high-stakes multi-file plan, anti-hallucination mapping | [`./caliper-spec/SKILL.md`](./caliper-spec/SKILL.md) |
| HTTP/REST, GraphQL, gRPC/RPC endpoints, API compatibility, strict validation (any language), partial updates, body budgets, RFC 9457 / structured errors, tracing | [`./caliper-api/SKILL.md`](./caliper-api/SKILL.md) |
| SQL/NoSQL/cache modeling, soft-delete, transaction isolation, durable commits and file replacement, rolling migrations, batching, indexes, N+1 fixes | [`./caliper-data/SKILL.md`](./caliper-data/SKILL.md) |
| Lean YAGNI implementation, async/concurrency, idempotency, uncertain commits, retries, error propagation, `shortcut:` rules | [`./caliper-runtime/SKILL.md`](./caliper-runtime/SKILL.md) |
| Verification hierarchy, root-cause debugging, reusable verification guides, migration tests, benchmark evidence | [`./caliper-verify/SKILL.md`](./caliper-verify/SKILL.md) |
| Diff/PR review, blast-radius proof, issue triage, full-repo audit, debt ledger, runbook reinforcement loop | [`./caliper-review/SKILL.md`](./caliper-review/SKILL.md) |

## Assets & Reinforcement Loop

- **Starter feature/API/migration contract (store at `.caliper/specs/<feature>.md`):** [`./templates/SPEC.md`](./templates/SPEC.md)
- **Starter project verification guide (store at `.caliper/VERIFICATION.md`):** [`./templates/VERIFICATION.md`](./templates/VERIFICATION.md)
- **Starter per-repo backend runbook (store at `.caliper/RUNBOOK.md`):** [`./templates/RUNBOOK.md`](./templates/RUNBOOK.md)

**Reinforcement cycle:** Read `.caliper/RUNBOOK.md` (fallback: root `RUNBOOK.md`) → plan in `.caliper/specs/` with `caliper-spec` → implement lean with `caliper-runtime` + `caliper-api`/`caliper-data` → prove with `caliper-verify` → write recurring review/bug findings back (`[YYYY-MM-DD]` + `Why:` + `Do instead:`, max 10/category). Keep project rules local; propose universal rules for `caliper-backend` explicitly.

## Task Playbooks

Choose the playbook by the requested deliverable. An explicit read-only constraint applies across every route. If the user asks to investigate and fix, reproduce first and then follow Bug fix. If a review uncovers a bug, report it and enter Bug fix only when repair is in scope. Prefer the specific route for statecharts, model checking or measurement over a generic review.

| Intent | Playbook | Completion evidence |
| :--- | :--- | :--- |
| Explain how or why something works | **Investigation** — Use `caliper-spec` grounding. Trace the actual caller, state or data and relevant history. | Source locations, observed behavior and any inference. Product edits require implementation scope. |
| Fix reported behavior | **Bug fix** — `caliper-verify` reproduces it, `caliper-runtime` fixes the root cause, `caliper-verify` reruns the original path. | Before and after evidence on the same entry point, plus a focused regression check where practical. |
| Add a feature or change a contract | **Feature** — `caliper-spec` maps the contract and checkpoints. Load `caliper-api` or `caliper-data` as relevant, then use `caliper-runtime` and `caliper-verify`. | User-facing acceptance checks and the relevant failure, compatibility or rollback checks. |
| Restructure while preserving behavior | **Refactor** — Record the baseline with `caliper-verify`. Use `caliper-runtime` for ordered changes with checks between them. Use `caliper-review` where shared contracts move. | The same supported callers and behavior pass the same checks after the changes. |
| Explain a slowdown or compare alternatives | **Performance** — Use `caliper-verify` for a valid baseline. Profile before changing code, then rerun the same workload. | Correct outputs, comparable runs, observed variance and a bounded conclusion. |
| Review a diff, downstream risk or issue | **Review** — Start with `caliper-review`. For a blast-radius question, use `caliper-verify` to exercise the critical assumption. | Concrete failure cases, observed effects and any checks still open. |
| Show how a lifecycle moves between states | **Statechart** — Use [Statecharts](./caliper-spec/references/statecharts.md) through `caliper-spec`. | A source-mapped chart identifying guards, effects, retry and terminal states and the chart's scope. |
| Check an invariant, explain a counterexample or refresh a model | **Formal verification** — Use [Formal verification](./caliper-verify/references/formal-verification.md) through `caliper-verify`. Load Statecharts when transitions or proof dependencies need a view. | Checker result and bounds, evidence the check can fail, and implementation replay or its coverage gap. |

For delayed AI work that can store results or send messages, use `caliper-runtime` to define publication and delivery guards, then `caliper-verify` to test deletion, revocation and supersession at both boundaries.

For dependent work, state the first blocking check, what can proceed independently, and where a shared write or invariant forces ordering. Keep one owner for each shared write. Reroute when evidence changes the task or refutes the premise. For a long or resumed task, record the current step, last verified evidence and the next blocking check before proceeding.
