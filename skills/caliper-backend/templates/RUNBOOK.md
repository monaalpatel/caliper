# RUNBOOK.md — Backend Engineering Memory & Learned Rules

> Store this short runbook at **`.caliper/RUNBOOK.md`** (keeps the repository root clean). Agents read it **before** backend work and update it immediately whenever a review finding, bug root cause, migration trap, or test/runtime quirk surfaces.

## Curation Rules
- Re-prioritize on every read (highest-impact rules first).
- Max **10** active rules per category; merge duplicates and prune stale items.
- Every rule needs **`[YYYY-MM-DD]`**, **`Why:`**, and **`Do instead:`** (never a raw journal log).
- Keep project-specific quirks here; **propose** universal cross-project rules for `caliper-backend` separately (never silently mutate global plugin skills).

## Execution & Validation (Highest Priority)
- **[YYYY-MM-DD] Short rule**
  Why: `<what failed, stalled, or broke during verification>`
  Do instead: `<exact repeatable command or workaround>`

## API & Data Integrity
- **[YYYY-MM-DD] Short rule**
  Why: `<recurring review finding, race, validation trap, or contract mismatch>`
  Do instead: `<exact guardrail>`

## Migrations & Runtime
- **[YYYY-MM-DD] Short rule**
  Why: `<schema, flush, encoding, timezone, or concurrency gotcha>`
  Do instead: `<exact safe pattern>`

## Tooling & Shell Reliability
- **[YYYY-MM-DD] Short rule**
  Why: `<OS, venv, sandbox, or CLI quirk>`
  Do instead: `<exact reliable invocation>`
