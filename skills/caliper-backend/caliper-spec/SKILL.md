---
name: caliper-spec
description: Write unambiguous backend specifications, data contracts, API schemas, edge-case failure matrices, and codebase maps before high-stakes implementation. Use for multi-table mutations, new endpoints, schema migrations, or unfamiliar existing code where invented APIs or hidden assumptions would be costly.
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

## 2. Adaptive Planning Depth

Match ceremony to risk — never over-plan trivial edits or under-plan destructive ones:

| Depth | When | Output |
| :--- | :--- | :--- |
| **`direct`** | Localized 1-file fix, low blast radius | Go straight to edit + focused check |
| **`compact`** | Dependent multi-file change, moderate uncertainty | Short file list + callers + verification plan |
| **`deep`** | Schema/auth/migration/money/broad fanout | Full [`../templates/SPEC.md`](../templates/SPEC.md) + failure matrix + rollback plan |
| **`replan`** | Evidence contradicts assumptions or scope grows | Stop, state what broke, rewrite plan before continuing |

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
