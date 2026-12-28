---
name: caliper-backend
description: Unified backend-engineering router covering spec-driven planning, REST/FastAPI/Pydantic v2 API contracts, SQL/ORM/migrations/consistency, lean runtime & async patterns, evidence-backed verification, and senior code/repo review with a continuous runbook loop. Start here and load only the narrow module needed.
---

# Caliper Backend

One entry point for backend architecture, implementation, verification, and review. Load **only the module(s)** the task actually needs.

## Routing Table

| Task | Load Module |
| :--- | :--- |
| New feature, schema/API contract, high-stakes multi-file plan, anti-hallucination mapping | [`./caliper-spec/SKILL.md`](./caliper-spec/SKILL.md) |
| REST endpoints, API compatibility, FastAPI routers/services, Pydantic v2 validation, partial updates, body budgets, errors | [`./caliper-api/SKILL.md`](./caliper-api/SKILL.md) |
| SQL/ORM modeling, soft-delete, transaction isolation, durable commits and file replacement, rolling migrations, batching, indexes, N+1 fixes | [`./caliper-data/SKILL.md`](./caliper-data/SKILL.md) |
| Lean YAGNI implementation, async/concurrency, idempotency, uncertain commits, retries, error propagation, `shortcut:` rules | [`./caliper-runtime/SKILL.md`](./caliper-runtime/SKILL.md) |
| Verification hierarchy, root-cause debugging, boundary/migration testing, honest unverified reporting | [`./caliper-verify/SKILL.md`](./caliper-verify/SKILL.md) |
| Diff/PR review, full-repo audit, surgical complexity check, debt ledger, runbook reinforcement loop | [`./caliper-review/SKILL.md`](./caliper-review/SKILL.md) |

## Assets & Reinforcement Loop

- **Starter feature/API/migration contract (store at `.caliper/specs/<feature>.md`):** [`./templates/SPEC.md`](./templates/SPEC.md)
- **Starter per-repo backend runbook (store at `.caliper/RUNBOOK.md`):** [`./templates/RUNBOOK.md`](./templates/RUNBOOK.md)

**Reinforcement cycle:** Read `.caliper/RUNBOOK.md` (fallback: root `RUNBOOK.md`) → plan in `.caliper/specs/` with `caliper-spec` → implement lean with `caliper-runtime` + `caliper-api`/`caliper-data` → prove with `caliper-verify` → write recurring review/bug findings back (`[YYYY-MM-DD]` + `Why:` + `Do instead:`, max 10/category). Keep project rules local; propose universal rules for `caliper-backend` explicitly.

## Default Workflow

- **New endpoint or multi-table mutation:** `caliper-spec` → `caliper-data` + `caliper-api` → `caliper-runtime` → `caliper-verify`.
- **Bug fix:** `caliper-verify` (reproduce & grep all callers first) → `caliper-runtime` (minimal root-cause fix) → `caliper-verify`.
- **PR / diff / repo audit:** `caliper-review` (read-only; report concrete failure cases before editing).
