---
name: caliper-data
description: Design reliable relational SQL, NoSQL/document, and cache storage layers with idempotent rolling migrations, single-snapshot reads, soft-delete lifecycles, durable commits and file replacement, and fast indexed queries. Use for any database engine (PostgreSQL, MySQL, SQLite, MongoDB, Redis), schemas, migrations, transactions, balances, and storage write paths.
---

# Caliper Data

Data bugs are the most expensive bugs in software. Treat every schema change, aggregation, and write path as irreversible until proven safe.

## 1. Consistent Reads & Transactions

- **Single-snapshot reads for derived numbers:** compute related totals, balances, or analytics in one statement where practical. When multiple statements are necessary, use a transaction isolation level that guarantees a stable read snapshot on the target engine. PostgreSQL's default `READ COMMITTED` takes a new snapshot per statement. `REPEATABLE READ` gives successive reads a stable snapshot for concurrent changes. [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- **Atomic multi-step writes:** wrap related writes (record + balance update + status flip + audit entry) in one transaction with explicit rollback on failure.
- **Stale-write defense:** carry a `version` / `snapshot_version` / updated-timestamp precondition on sheet/record edits; reject mismatched writes with **`409 Conflict`** before overwriting or archiving.
- **Batch writes within the durability contract.** For imports or migrations, use bounded transactions or commit batches and acknowledge only completed durable batches. Keep the engine's durability settings in force for acknowledged writes.

### Durable Writes & Crash Boundaries

- **Define what success survives:** application exit, OS crash or power loss, or loss of the active host or storage. Match the acknowledgement point to that guarantee. Host or storage loss requires a durable copy in another failure domain before acknowledgement if zero loss is promised. Use backup and restore for recovery within the documented data-loss window.
- **Database commits:** wait for the database's durable commit acknowledgement. Verify the effective session, engine, and replication settings against the promise. For example, PostgreSQL `synchronous_commit=off` can acknowledge before WAL is durable. SQLite WAL with `synchronous=NORMAL` can preserve consistency while losing recent commits after power loss. [PostgreSQL WAL settings](https://www.postgresql.org/docs/current/runtime-config-wal.html) · [SQLite synchronous modes](https://sqlite.org/pragma.html#pragma_synchronous)
- **Single-file replacement on Linux with a filesystem and device that honor sync:** create a temporary file in the destination directory, write the full payload and flush any application buffers, then `fsync` the temporary file and close it. Atomically rename it over the destination and `fsync` the parent directory. Acknowledge success only after all steps succeed. Rename makes the replacement visible atomically. The file sync persists its data, and the directory sync persists the name change. Use the platform or storage provider's documented equivalent on other stacks. [Linux rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) · [Linux fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)
- **Treat a failure after publication as an uncertain outcome.** If the rename succeeded but directory sync failed, the new file can be visible while crash persistence remains uncertain. Report the uncertainty and reconcile state before retrying. For atomic changes spanning multiple files, use an existing transactional store or recovery protocol.

## 2. Soft-Delete Lifecycle (Business Records)

Never hard-delete financial, operational, or auditable business records in production unless legally required (e.g., explicit erasure):
- Columns: `is_deleted`, `deleted_at`, `deleted_by`, `delete_reason`.
- Filter **`WHERE (is_deleted = 0 OR is_deleted IS NULL)`** consistently in every list, search, aggregate, export, and report (accept legacy schemas where `is_deleted` may be absent during upgrades).
- Add composite active indexes: `CREATE INDEX idx_<table>_active ON <table>(parent_id, is_deleted)`.
- **Immediate cascade hygiene:** recompute parent totals/balances/statuses from active rows and revert linked states cleanly (e.g., reverse credits, reset cleared flags).
- **Archive only changed rows** on batch sheet edits rather than cloning untouched history.

## 3. Idempotent, Safe Migrations

- **Expand → Backfill → Cut over → Contract.** On a rolling deploy, expand with a compatible schema first. Verify both deployed app versions can read and write against it, including workers and rollback targets. Specify how writes during the backfill are captured or reconciled.
- **Make migration steps safe to rerun.** Check the expected schema before applying DDL. Use bounded, idempotent backfill batches and persist progress atomically with their writes or after confirming commit. Protect newer writes from stale backfill values. Reconcile counts and affected domain invariants before cutover.
- **Define the rollback boundary.** Test app rollback while the expanded schema and data still support the previous version. Defer destructive cleanup until old readers and writers are retired and the rollback window closes. Identify the first incompatible step and verify restore or roll-forward recovery for failures after it.
- **Test on a disposable copy.** Exercise both app versions where they overlap, interrupt and resume the backfill, and verify reconciliation and recovery. Assert retained records survive and values targeted for removal are gone after cleanup.

## 4. Query Performance & Indexing

- **Kill N+1 queries:** eager-load relationships or batch-fetch IDs (`IN (...)` / joins) instead of querying inside loops.
- **Index for real predicates:** match leftmost column order to `WHERE` + `JOIN` + `ORDER BY` clauses; avoid indexing low-cardinality columns alone.
- **Paginate everything unbounded:** cap page sizes and prefer keyset/cursor pagination on large append-only tables (`OFFSET` degrades linearly on deep pages).
- **Verify with `EXPLAIN` / `EXPLAIN QUERY PLAN`** before tuning blindly — fix full table scans and temp sorts at the query or index, not with random caching.
- **Parameterized SQL everywhere:** never interpolate user input into SQL strings.

## 5. Multi-Engine Guide (SQL, NoSQL & Caches)

- **PostgreSQL:** default `READ COMMITTED` takes a new snapshot per statement — use `REPEATABLE READ` for multi-statement derived reports. Use `CREATE INDEX CONCURRENTLY` on hot production tables to avoid write locks.
- **MySQL / InnoDB:** default `REPEATABLE READ` uses gap/next-key locks; keep transactions short and verify index coverage to prevent unnecessary lock contention and deadlocks.
- **SQLite:** enable `PRAGMA foreign_keys = ON` per connection and WAL mode for concurrent reads; match `synchronous` (`FULL` vs `NORMAL`) to your crash-durability promise.
- **Document / NoSQL (e.g., MongoDB):** include a `schema_version` field for safe online evolution, cap unbounded embedded arrays, rely on atomic single-document updates where possible, and use explicit projections instead of fetching whole documents.
- **Caches / Key-Value (e.g., Redis):** treat caches strictly as reconstructable accelerators, never primary truth; set explicit TTLs, guard against cache stampedes (single-flight / jittered expiry), and include every behavior-changing input (tenant, role, locale, page size) in the key.
