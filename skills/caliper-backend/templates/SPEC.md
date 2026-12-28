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
- **Migration:** `<idempotent, backward-compatible, rollback plan>`

### API Endpoints
| Method & Path | Auth / Role | Request Schema | Response / Status | Body Budget |
| :--- | :--- | :--- | :--- | :--- |
| `<POST /resource>` | `<user/admin>` | `<Pydantic/TS model>` | `<201 {id, status} / 400 / 401 / 403 / 409 / 422>` | `<e.g., 4 KiB>` |

## 3. Edge-Case Failure Matrix

| Scenario | Expected Behavior | Rollback / Fallback | Client Signal |
| :--- | :--- | :--- | :--- |
| Happy path | Atomic commit, single-pass flush | N/A | `{status, id}` |
| Double-submit / retry | Idempotency key or short duplicate check | Reject/return prior result | Disabled button / `409` or cached `200` |
| Stale concurrent write | Version/ETag precondition check | Reject before overwrite | `409 Conflict` + reload |
| Timeout / crash mid-write | Transaction rolled back cleanly | `db.rollback()` | Structured `{"detail", "code"}` |
| Cascade / delete | Recompute parent balances/states from active rows | Halt on orphan risk | Clear conflict message |

## 4. Definition of Done

- [ ] Inputs validated strictly at trust boundary (incl. `strict=True` on ints/bools where relevant).
- [ ] Single-snapshot reads for multi-query aggregations; no N+1 queries.
- [ ] Migration tested on a **disposable synthetic copy** (incl. legacy values removed).
- [ ] Boundary test added for new branch/limit/money/data-write logic.
- [ ] No unrequested abstractions, dead code, or silent exception swallowing.
- [ ] Any recurring gotcha recorded in `.caliper/RUNBOOK.md`.
