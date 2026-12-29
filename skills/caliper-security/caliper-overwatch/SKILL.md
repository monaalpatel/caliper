---
name: caliper-overwatch
description: Run a full-stack pre-push overwatch guard before git push, PR creation, or branch merge. Inspects both outgoing commits/diffs and existing repo code for secrets, vulnerabilities, backend contract/data bugs, frontend regressions, CI/supply-chain risks, and missing tests — then reports blockers and fixes approved issues before pushing. Use for "check before push", "pre-push guard", "overwatch", "ready to push", "safe to push to GitHub", or before merging into main/production.
---

# Caliper Overwatch (Pre-Push Guard)

Catch secrets, vulnerabilities, breaking contracts, and functional regressions **before** code leaves your machine or merges into a shared branch.

## 1. Pre-Push Intercept Rule

When the user asks to `"git push"`, `"push to GitHub"`, `"open PR"`, `"merge to main"`, or `"check before push"`:
1. Run [`./check_prepush.py`](./check_prepush.py) on outgoing changes (and `--all` before major merges, releases, or production pushes).
2. Run the repo's relevant tests/build/linters after the last edit.
3. Report every finding with exact `file:line`, severity, cause, and smallest fix — **fix approved blockers at the root cause, then re-run** until clean.
4. Apply the single verdict policy:
   - **`BLOCKED`** — any Critical/High finding, leaked secret/key, conflict marker, or failing test/build. Do **not** push.
   - **`INCOMPLETE`** — no blocker found, but a required check, scan scope, or test could not run.
   - **`PASS`** — zero blockers and verified evidence matches the exact `HEAD` being pushed.

## 2. Two-Scope Audit (Fast Default + Full History)

- **Outgoing scope (default — fast for every push):**
  Inspects unpushed commits (`@{upstream}..HEAD`, falling back to `origin/main` or `main`), staged/unstaged changes, **plus** connected callers, shared contracts, and tests (never judge a diff in isolation).
- **Full-repo scope (`--all` — before prod merge / release / onboarding):**
  Audits **all tracked files** already in the repository so pre-existing secrets, vulnerabilities, or drifted contracts are caught before they spread.

```bash
# Default fast guard on outgoing commits + working tree
python3 skills/caliper-security/caliper-overwatch/check_prepush.py .

# Machine-readable JSON (for CI / hooks)
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --json

# Compare against an explicit base branch
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --base main

# Full tracked-repository audit (before release / production merge)
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --all

# Strict mode (fail on Medium findings too)
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --fail-on medium
```

- **Exit `0`** = `PASS` · **Exit `1`** = `BLOCKED` · **Exit `2`** = `INCOMPLETE` / invalid input.
- Remember: **local Git hooks are convenience; CI required checks are the law** (since `git push --no-verify` bypasses local hooks). Run the same checks symmetrically in CI.

## 3. Five-Domain Full-Stack Gate

Only load the narrow Caliper module whose domain is actually touched:

| Domain | What Overwatch Checks | Reused Module |
| :--- | :--- | :--- |
| **1. Security & Secrets** | Blocked sensitive files (`.env`, private keys, credential dumps), hardcoded secrets, injection/XSS/SSRF/path traversal, auth/RBAC/tenant checks, TLS verification | [`caliper-preprod`](../caliper-preprod/SKILL.md) + `check_security.py` |
| **2. Backend Contracts & Data** | Changed public routes/schemas/DB migrations, atomic transactions & snapshot isolation, durability & rollback/recovery, indexes & N+1, soft-delete consistency, stale writes (`409`), idempotency, delayed-AI publication/delivery guards, blast-radius safety assumption | [`caliper-review`](../../caliper-backend/caliper-review/SKILL.md) + [`caliper-data`](../../caliper-backend/caliper-data/SKILL.md) |
| **3. Frontend & UX Resilience** | Contrast/tap-target geometry (`check_hig.py`), keyboard/a11y, motion-reversal continuity, CLS/status-space reservation, honest state copy | [`caliper-audit`](../../caliper-design/caliper-audit/SKILL.md) + [`caliper-copy`](../../caliper-design/caliper-copy/SKILL.md) |
| **4. Supply Chain & CI/CD** | Lockfile drift, workflow `permissions:` (least privilege), Dockerfile non-root/pinned tags, external scanner hints (`gitleaks`, `semgrep`, `osv-scanner`, `pip-audit`, `npm audit`, `cargo audit`) when installed | [`caliper-hardening`](../caliper-hardening/SKILL.md) |
| **5. Functionality & Hygiene** | Merge conflict markers, accidental large binaries (`> 2 MB` / `> 10 MB`), debug breakpoints (`breakpoint()`, `pdb.set_trace()`), source changes with missing/failing tests | [`caliper-verify`](../../caliper-backend/caliper-verify/SKILL.md) |

## 4. Fix & Re-Verify Loop

1. **Report clearly before mutating** (unless the user asked you to auto-fix): exact `OVERWATCH: PASS|INCOMPLETE|BLOCKED`, scope (`outgoing` vs `all`), `HEAD` SHA, files scanned, skipped counts, and numbered findings (`Critical` → `Low`) with `file:line`, impact, and smallest fix.
2. **Fix at the root cause** — never silence a finding with a blind ignore, never swallow exceptions, never push raw secret values into chat/logs.
3. **Re-run** `check_prepush.py` + the affected tests after the last edit.
4. **Prevent repeats** — record recurring escapes in `.caliper/SECURITY.md`, `.caliper/RUNBOOK.md`, or `.caliper/DESIGN.md` using the reinforcement loop (prefer executable checks over prose).

## 5. Optional Local Git Hook (Lefthook)

Local hooks give fast feedback before pushing while CI enforces the same gate on PRs:

```yaml
# lefthook.yml (example — adapt paths to your repo)
pre-push:
  parallel: true
  commands:
    overwatch:
      run: python3 path/to/caliper/skills/caliper-security/caliper-overwatch/check_prepush.py .
```

If installed globally via Caliper, optionally layer `gitleaks`, `semgrep`, and `osv-scanner` alongside `check_prepush.py` in both `lefthook.yml` and CI.
