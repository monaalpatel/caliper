---
name: caliper-preprod
description: Run the Ship-Gate pre-production audit across 8 categories (SEC, DB, CODE, DEP, AI, DEPLOY, FE, OBS) and the zero-dependency check_security.py static scanner before deploying or releasing. Intercepts deploy intent until critical blockers pass. Use for "ship gate", "ready to deploy", "pre-launch audit", "preprod check", or "security scan".
---

# Caliper Pre-Prod (Ship Gate)

Stop critical security, data-loss, and outage bugs **before** anything reaches production.

## 1. Deploy Intercept Rule

When the user asks to `"deploy"`, `"ship it"`, `"push to production"`, or `"go live"` and no fresh Ship Gate ran in the last 24h (or code changed since):
1. Offer/run the **automated scan + checklist** below first.
2. **Block shipping on any Critical finding** — report exact `file:line`, impact, and smallest fix.

## 2. Automated First Pass (`check_security.py`)

Run the zero-dependency static scanner across Python, JS/TS, Rust, SQL, YAML, Dockerfiles, and Shell:

```bash
# Human-readable summary (exit 0 = no Critical/High findings, exit 1 = blockers found)
python3 skills/caliper-security/caliper-preprod/check_security.py .

# Machine-readable JSON for CI
python3 skills/caliper-security/caliper-preprod/check_security.py . --json

# Fail on Medium findings too (strict release mode)
python3 skills/caliper-security/caliper-preprod/check_security.py . --fail-on medium
```

*Always note:* static scanning catches common high-signal patterns fast — it does **not** replace authz logic review, dependency CVE scanning (`pip-audit` / `npm audit` / `cargo audit`), or live staging verification.

## 3. Eight-Category Ship Gate (Detect Stack First)

Skip checks that don't apply to the detected stack (`package.json`, `pyproject.toml`/`requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile`, CI files).

| Code | Category | Critical Must-Pass Checks |
| :--- | :--- | :--- |
| **`SEC`** | Security | Zero committed secrets/keys; auth + RBAC + tenant checks (BOLA/BFLA/BOPLA); parameterized SQL; explicit JWT `alg` & OAuth2.1 PKCE; CSRF, CSP/CORS/cookie, `postMessage` origin & XXE guards; path-traversal & SSRF guards; constant-time secret compare; zero `verify=False` / `danger_accept_invalid_certs` |
| **`DB`** | Database | Migrations idempotent, reversible & tested on a disposable copy; backups verified; soft-delete filters consistent; indexes on hot predicates; single-snapshot aggregations; connection limits set |
| **`CODE`** | Code Quality | Zero `TODO`/`FIXME`/`HACK` or mock stubs in prod paths; typecheck + lint + tests pass *after* last edit; Rust `#![forbid(unsafe_code)]` / no untrusted `.unwrap()` / checked math; no swallowed exceptions |
| **`DEP`** | Dependencies | Lockfiles committed; SCA audit (`npm audit` / `pip-audit` / `cargo audit` / `cargo deny`) has zero unmitigated Critical/High CVEs |
| **`AI`** | AI / LLM *(if used)* | Prompt-injection boundaries treat repo/web/user content as untrusted data; output validated before sink/SQL/exec; cost/rate budgets capped; API keys server-side only |
| **`DEPLOY`** | Deployment | Env vars documented (no prod defaults); debug mode off; rollback command tested; non-root container; signed release assets staged before hashing |
| **`FE`** | Frontend | `npm run build` green; `caliper-audit` + `check_hig.py` clean; zero source maps exposing private source if unwanted; error boundaries & empty/loading/error states handled |
| **`OBS`** | Observability | Structured error/audit logging with zero secrets/PII; health/readiness endpoint; alerting for auth spikes, 5xx surges, and failed writes |

## 4. Verdict Format

Report clearly:
- **Detected stack**
- **`check_security.py` summary** (counts by severity + `file:line` for Critical/High)
- **Manual / unverified items** (e.g., prod env vars, physical device/USB tests, `cargo audit` if `rustc` unavailable)
- **Final verdict:** `SHIP GATE: PASS` or `SHIP GATE: BLOCKED — <numbers/items>`
