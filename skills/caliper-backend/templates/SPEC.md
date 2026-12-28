# SPEC.md — Feature, API & Migration Contract

> Store per-feature contracts under **`.caliper/specs/<feature>.md`** (keeps the repository root clean). Keep each contract to 1 page for non-trivial backend features, schema changes, or high-risk refactors. Skip ceremony for trivial 1-file fixes.

## 1. Overview

- **Goal:** `<Single sentence: what this change achieves>`
- **Actors & Load:** `<Who calls it and expected scale: single desktop user | N concurrent users/workers>`
- **Non-Goals:** `<Explicitly list what will NOT be built>`

## 2. Data & API Contracts

### Database / Storage
- **Tables & columns:** `<types, NOT NULL, UNIQUE, DEFAULT, CHECK>`
- **Indexes:** `<composite active index, e.g., idx_<table>_active ON <table>(parent_id, is_deleted)>`
- **Migration:** `<if applicable: compatible old/new versions, resumable backfill, reconciliation, rollback boundary and recovery>`
- **Durability:** `<failures acknowledged writes must survive, storage acknowledgement point, allowed data-loss window, recovery and verification plan>`

### API Endpoints
| Method & Path | Auth / Role | Request Schema | Response / Status | Body Budget |
| :--- | :--- | :--- | :--- | :--- |
| `<POST /resource>` | `<user/admin>` | `<Pydantic/TS model>` | `<201 {id, status} / 400 / 401 / 403 / 409 / 422>` | `<e.g., 4 KiB>` |

- **Compatibility:** `<if applicable: last shipped schema, supported consumers, behavior checks and version transition>`

## 3. Edge-Case Failure Matrix

| Scenario | Expected Behavior | Rollback / Fallback | Client Signal |
| :--- | :--- | :--- | :--- |
| Happy path | Success acknowledged after the promised storage guarantee is met | N/A | `{status, id}` |
| Same operation retried | Same key and input produce one effect | Retrieve recorded outcome or durable status | Prior result or documented in-progress status |
| Key reused with different input | Reject without a second effect | Use a new key for a distinct operation | `409 Conflict` |
| Stale concurrent write | Body/app-version check or HTTP `If-Match` precondition | Reject before overwrite | `409 Conflict` (body/app version) or `412 Precondition Failed` (`If-Match`) + reload |
| Confirmed failure before commit | Local transaction rolls back | Retry only under the operation's retry contract | Structured `{"detail", "code"}` |
| Lost response / uncertain commit | Operation may have committed | Look up or retry with the same key. Reconcile external outcomes. | Prior result or documented operation status |
| Sync fails after file replacement | New file may be visible with crash persistence uncertain | Reconcile before retrying | Uncertain outcome with a recovery path |
| Cascade / delete | Recompute parent balances/states from active rows | Halt on orphan risk | Clear conflict message |

## 4. Definition of Done

- [ ] Inputs validated strictly at trust boundary (incl. `strict=True` on ints/bools where relevant).
- [ ] Multi-query aggregations use a stable snapshot verified against a concurrent write. No N+1 queries.
- [ ] Applicable rolling migration verified on a **disposable synthetic copy**, including mixed-version reads and writes, backfill restart, reconciliation, and rollback or recovery.
- [ ] Applicable API changes checked against the shipped schema and a supported existing consumer.
- [ ] Applicable idempotent mutations tested for overlapping retries, lost responses, and changed input under the same key.
- [ ] Applicable write paths verified against their stated crash or failover guarantee, with any untested failure modes recorded.
- [ ] Boundary test added for new branch/limit/money/data-write logic.
- [ ] No unrequested abstractions, dead code, or silent exception swallowing.
- [ ] Any recurring gotcha recorded in `.caliper/RUNBOOK.md`.
