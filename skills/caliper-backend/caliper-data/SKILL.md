---
name: caliper-data
description: Design reliable relational schemas, zero-downtime idempotent migrations, single-snapshot consistent reads, soft-delete lifecycles, atomic batch flushes, and fast indexed queries free of N+1 patterns. Use when touching database models, SQL queries, migrations, transactions, balances, or storage flush paths.
---

# Caliper Data

Data bugs are the most expensive bugs in software. Treat every schema change, aggregation, and write path as irreversible until proven safe.

## 1. Consistent Reads & Transactions

- **Single-snapshot reads for derived numbers:** when computing totals, balances, or analytics across multiple queries, read all of them inside **one transaction/snapshot** — never let concurrent writes skew part A vs part B.
- **Atomic multi-step writes:** wrap related writes (record + balance update + status flip + audit entry) in one transaction with explicit rollback on failure.
- **Stale-write defense:** carry a `version` / `snapshot_version` / updated-timestamp precondition on sheet/record edits; reject mismatched writes with **`409 Conflict`** before overwriting or archiving.
- **Batch flush hygiene:** inside tight bulk loops (e.g., importing/migrating rows), defer expensive disk/hardware sync flushes until the batch finishes, then execute **one atomic flush** (`fsync` / atomic rename where file-backed). Restore sync state in `finally`.

## 2. Soft-Delete Lifecycle (Business Records)

Never hard-delete financial, operational, or auditable business records in production unless legally required (e.g., explicit erasure):
- Columns: `is_deleted`, `deleted_at`, `deleted_by`, `delete_reason`.
- Filter **`WHERE (is_deleted = 0 OR is_deleted IS NULL)`** consistently in every list, search, aggregate, export, and report (accept legacy schemas where `is_deleted` may be absent during upgrades).
- Add composite active indexes: `CREATE INDEX idx_<table>_active ON <table>(parent_id, is_deleted)`.
- **Immediate cascade hygiene:** recompute parent totals/balances/statuses from active rows and revert linked states cleanly (e.g., reverse credits, reset cleared flags).
- **Archive only changed rows** on batch sheet edits rather than cloning untouched history.

## 3. Idempotent, Safe Migrations

- **Expand → Backfill → Contract** for zero-downtime schema changes (add nullable column/table → backfill in bounded batches → switch reads/writes → enforce constraints / drop legacy).
- **Make migrations idempotent:** inspect current schema (`PRAGMA table_info` / `information_schema`) before altering; support widening `CHECK` constraints cleanly when rebuilding tables (e.g., SQLite).
- **Always preserve rollback:** write/verify the reverse path or snapshot backup before destructive changes.
- **Test migrations on a disposable copy first:** verify legacy rows survive, stale preconditions fail safely, reopen/restart works, and **explicitly assert the legacy values the migration was meant to remove are gone**.

## 4. Query Performance & Indexing

- **Kill N+1 queries:** eager-load relationships or batch-fetch IDs (`IN (...)` / joins) instead of querying inside loops.
- **Index for real predicates:** match leftmost column order to `WHERE` + `JOIN` + `ORDER BY` clauses; avoid indexing low-cardinality columns alone.
- **Paginate everything unbounded:** cap page sizes and prefer keyset/cursor pagination on large append-only tables (`OFFSET` degrades linearly on deep pages).
- **Verify with `EXPLAIN` / `EXPLAIN QUERY PLAN`** before tuning blindly — fix full table scans and temp sorts at the query or index, not with random caching.
- **Parameterized SQL everywhere:** never interpolate user input into SQL strings.
