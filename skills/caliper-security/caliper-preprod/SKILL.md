---
name: caliper-preprod
description: Run the Ship-Gate pre-production audit across 8 categories (SEC, DB, CODE, DEP, AI, DEPLOY, FE, OBS) and the zero-dependency check_security.py static scanner before deploying or releasing. Intercepts deploy intent until critical blockers pass. Use for "ship gate", "ready to deploy", "pre-launch audit", "preprod check", or "security scan".
---

# Caliper Pre-Prod (Ship Gate)

Stop critical security, data-loss, and outage bugs **before** anything reaches production.

## 1. Deploy Intercept Rule

When the user asks to `"deploy"`, `"ship it"`, `"push to production"`, or `"go live"` and no fresh Ship Gate ran in the last 24h (or code changed since):
1. Offer/run the **automated scan + checklist** below first.
2. **Apply the single verdict policy:** **`BLOCKED`** on any Critical/High finding or unresolved required blocker; **`INCOMPLETE`** when required scans/checks have coverage or evidence gaps with no blocker; **`PASS`** only when blocking findings = 0 and required evidence passes for the exact revision/artifact. Report exact `file:line`, impact, and smallest fix.

## 2. Automated First Pass (`check_security.py`)

Run the zero-dependency static scanner across Python, JS/TS, Rust, SQL, YAML, Dockerfiles, and Shell (invoke [`./check_security.py`](./check_security.py) using this module's installed path):

```bash
# Human-readable findings and scan coverage
python3 <caliper-preprod>/check_security.py .

# Machine-readable JSON for CI
python3 <caliper-preprod>/check_security.py . --json

# Fail on Medium findings too (strict release mode)
python3 <caliper-preprod>/check_security.py . --fail-on medium
```

- **Exit 0** means the scan completed with no findings at or above the configured threshold. **Exit 1** means findings met the threshold. **Exit 2** means invalid input or insufficient coverage. A scan with zero nonempty supported files or a selected input that could not be scanned is incomplete. When blocking findings and incomplete coverage coexist, exit 1 takes precedence and the report still flags incomplete coverage.
- Review the number of files scanned and skipped counts by reason. JSON findings use rule, severity, category, location, and message. Report coverage gaps before marking Ship Gate complete. Use the static scan alongside authorization regression tests, dependency auditing, and staging verification.

## 3. Eight-Category Ship Gate (Detect Stack First)

Skip checks that don't apply to the detected stack (`package.json`, `pyproject.toml`/`requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile`, CI files).

| Code | Category | Critical Must-Pass Checks |
| :--- | :--- | :--- |
| **`SEC`** | Security | Zero committed secrets/keys; [authorization regression evidence](../caliper-threat/SKILL.md) for affected roles, objects, and tenants; parameterized SQL; explicit JWT `alg` & OAuth2.1 PKCE; CSRF, CSP/CORS/cookie, `postMessage` origin & XXE guards; path-traversal & SSRF guards; constant-time secret compare; zero `verify=False` / `danger_accept_invalid_certs` |
| **`DB`** | Database | Migrations idempotent, verified on a disposable copy, with a stage-appropriate recovery path (rollback before cutover; restore or forward fix after — see [`caliper-data`](../../caliper-backend/caliper-data/SKILL.md)); backups verified; soft-delete filters consistent; indexes on hot predicates; single-snapshot aggregations; connection limits set |
| **`CODE`** | Code Quality | Zero `TODO`/`FIXME`/`HACK` or mock stubs in prod paths; typecheck + lint + tests pass *after* last edit; API compatibility, migration, and durability evidence from [`caliper-verify`](../../caliper-backend/caliper-verify/SKILL.md) where applicable; Rust `#![forbid(unsafe_code)]` / no untrusted `.unwrap()` / checked math; no swallowed exceptions |
| **`DEP`** | Dependencies | Lockfiles committed; SCA audit (`npm audit` / `pip-audit` / `cargo audit` / `cargo deny`) has zero unmitigated Critical/High CVEs |
| **`AI`** | AI / LLM *(if used)* | Prompt-injection boundaries treat repo/web/user content as untrusted data; output validated before sink/SQL/exec; cost/rate budgets capped; API keys server-side only |
| **`DEPLOY`** | Deployment | Env vars documented (no prod defaults); debug mode off; rollback command tested; non-root container; verify required [provenance](../caliper-hardening/SKILL.md) for the exact artifact digest before deployment |
| **`FE`** | Frontend | `npm run build` green; [`caliper-audit`](../../caliper-design/caliper-audit/SKILL.md) (accessibility/visual checks) + `check_hig.py` clean where UI changed; zero source maps exposing private source if unwanted; error boundaries & empty/loading/error/mutation states handled |
| **`OBS`** | Observability | Structured error/audit logging with zero secrets/PII; health/readiness endpoint; alerting for auth spikes, 5xx surges, and failed writes |

## 4. Verdict Format

Report clearly:
- **Release identity** (exact commit SHA / version / artifact digest tied to all evidence)
- **Detected stack**
- **`check_security.py` summary** (files scanned, skipped inputs, incomplete coverage, counts by severity, and `file:line` for Critical/High)
- **Linked Design & Backend evidence** (`caliper-audit` accessibility/visual checks + `caliper-verify` compatibility/migration/durability checks where applicable)
- **Manual / unverified items** (e.g., prod env vars, physical device/USB tests, `cargo audit` if `rustc` unavailable)
- **Final verdict:** `SHIP GATE: PASS`, `SHIP GATE: INCOMPLETE — <gaps>`, or `SHIP GATE: BLOCKED — <numbers/items>`

## 5. Repeatable Release Review

Use the [release review recipe](./recipes/RELEASE-REVIEW.md) to record check results for an exact revision or artifact and produce a repeatable JSON verdict. The optional Goose adapter summarizes that report. Use the machine verdict and exit status for automation.
