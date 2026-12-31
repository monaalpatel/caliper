---
name: caliper-spec
description: Write backend specifications, data and API contracts, statecharts, edge-case failure matrices, and source-backed codebase maps. Use for multi-table mutations, new endpoints, schema migrations, lifecycle diagrams, or tracing how a dependency change affects callers under different runtime configurations.
---

# Caliper Spec

Turn vague requirements into concrete, grounded, testable contracts **before** editing code. Skip the ceremony for trivial typos or localized one-line fixes.

## 1. Ground First (Zero Invented APIs)

Before proposing a plan or writing code on an existing repository:
1. **Read real files, callers, tests, and config** — never assume an import, route, helper, or column exists.
2. **Tag unknowns explicitly:**
   - `[KNOWN]` — verified directly from code/tool output in this session.
   - `[INFERRED]` — reasoned from surrounding code; confirm before depending on it.
   - `[UNKNOWN]` — missing information; inspect or ask before mutating.
3. **Resolve the 5 essentials** when a request is ambiguous (ask once in one message): end state, stack/runtime, touched existing code, hard constraints, and how "done" will be verified.

For an impact question with supplied source excerpts or graph output, **put the evidence in the answer before the deployment recommendation**. Begin with the index's revision versus the source revision and any relevant exclusions. Then give one line per environment with the selected path, the exact binding `file:line`, the exact configuration `file:line`, and whether the path was observed running. If either location or the selection is unknown, say which one. Use the [mapping workflow](./references/codebase-mapping.md) and [`check_impact_trace.py`](./check_impact_trace.py) for multi-hop or repeated checks.

## 2. Adaptive Planning Depth

Match ceremony to risk — never over-plan trivial edits or under-plan destructive ones:

| Depth | When | Output |
| :--- | :--- | :--- |
| **`direct`** | Localized 1-file fix, low blast radius | Go straight to edit + focused check |
| **`compact`** | Dependent multi-file change, moderate uncertainty | Short file list + callers + verification plan |
| **`deep`** | Schema/auth/migration/money/broad fanout | Full [`../templates/SPEC.md`](../templates/SPEC.md) + failure matrix + rollback plan |
| **`replan`** | Evidence contradicts assumptions or scope grows | Stop, state what broke, rewrite plan before continuing |

For dependent multi-step work, record a known baseline and split the plan into steps that each end in a testable state. Give each step a check that must pass before dependent work proceeds. Order steps by real dependencies and preserve supported mixed-version behavior. For long runs, keep an append-only decision trail (e.g., TSV with `ts`, `phase`, `decision`, `why`, `evidence`, `result` — supersede wrong calls with a new row instead of editing history).

## 3. Specification Contract (For `deep` Work)

Use [`../templates/SPEC.md`](../templates/SPEC.md) saved at **`.caliper/specs/<feature>.md`** (keeps the repo root clean) and lock every section:
1. **Goal, Actors & Load, Non-Goals** — explicit out-of-scope boundaries prevent bloat.
2. **Data & API Contracts** — exact column types, constraints (`NOT NULL`, `UNIQUE`, `CHECK`), composite indexes, idempotent migrations, HTTP verbs, status codes, Pydantic/schema models, and per-route body budgets.
3. **Edge-Case Failure Matrix** — happy path, same-key replay and changed-input conflict, stale concurrent writes (`409 Conflict`), failure before commit, lost response after commit, and cascade/parent recalculation.
4. **Definition of Done** — concrete validators and boundary tests, plus supported consumer checks, mixed-version migration checks, and rollback or recovery proof where applicable.

## 4. API Design Fundamentals

- **Model resources cleanly:** nouns for paths, HTTP verbs for actions, predictable pluralization, explicit versioning when breaking changes are possible.
- **Backward compatibility first:** preserve existing response fields until every consumer is traced and migrated.
- **Design for growth:** paginate large collections, bound payload sizes, and separate read/write contracts when shapes diverge.
- **Separate layers cleanly:** routers/controllers stay thin (parse, auth, delegate, map errors); services hold business logic; persistence/repositories own queries and transactions.

## 5. State Transitions and Optional Model Checking

Use for workflows where event ordering, retries, cancellation or recovery can violate a costly invariant. State the invariant and the user harm in plain language. Map actual states, allowed events, guards, committed writes and external effects to source paths. Include rejection, restart and retry paths. A small transition table or diagram is enough to expose missing cases.

Use the [statechart workflow](./references/statecharts.md) to produce a source-mapped chart or review a checker-exported graph. If examples leave meaningful interleavings untested, use [formal verification](../caliper-verify/references/formal-verification.md) to check a bounded model or an implementation property with a suitable verifier.
