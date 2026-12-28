---
name: caliper-threat
description: Run STRIDE threat modeling, build attack trees, design auth/RBAC/session lifecycles, enforce privacy-safe logging, and structure blameless postmortems/incident response. Use when designing new architecture, onboarding sensitive data, preparing security reviews, or investigating security incidents.
---

# Caliper Threat

Think like an attacker *before* writing code — fixing a design flaw in a doc takes minutes; fixing it in production takes weeks.

## 1. STRIDE Threat Pass (Every Sensitive Feature)

Walk all 6 letters across each trust boundary from [`.caliper/SECURITY.md`](../templates/SECURITY.md):

| Threat | Core Question | Primary Control |
| :--- | :--- | :--- |
| **S — Spoofing** | Can a caller fake identity or session? | Strong auth, MFA, signed/opaque server-verified tokens, mTLS for internal services |
| **T — Tampering** | Can input, state, headers, or files be altered? | Strict validation, AEAD/HMAC integrity, parameterized SQL, version preconditions (`409`) |
| **R — Repudiation** | Can an actor deny a sensitive action? | Append-only structured audit log with allowlisted fields (`actor_id`, `action`, `resource_id`, `outcome`, UTC time); collect sensitive metadata (e.g., IP address, before/after diffs) only under an explicit purpose, access control, and retention policy (see [`caliper-secure-code`](../caliper-secure-code/SKILL.md)) |
| **I — Information Disclosure** | Can data leak via responses, logs, errors, or caches? | Least-privilege projections, admin-scoped labels, sanitized errors/logs, `no-store` on sensitive endpoints |
| **D — Denial of Service** | Can an attacker exhaust CPU, memory, disk, or quota? | Rate limits, body budgets, query pagination, timeouts, bounded queues, streaming uploads |
| **E — Elevation of Privilege** | Can a low-role user trigger admin/other-tenant actions? | Server-side RBAC + object/tenant checks, deny-by-default routes, immutable role claims |

## 2. Attack Trees (For High-Risk Assets)

When protecting a crown-jewel asset (funds, vault keys, admin takeover, cross-tenant data):
1. Write the **root goal** (e.g., *"Read another tenant's invoices"*).
2. Branch **OR** (alternative paths) and **AND** (chained steps required together).
3. Mark each leaf with **likelihood**, **existing control**, and **gap**.
4. Fix the **cheapest high-impact chokepoint** that breaks multiple paths at once.

## 3. Auth, Session & Role Hygiene

- Roles explicit & minimal (e.g., `Admin`, `Operator`, `Auditor` — deny unknown roles by default).
- Inactivity auto-lock, **session ID regeneration on login/privilege change** (prevent session fixation), and explicit server-side revocation on logout, password change, or role downgrade.
- Refresh-token rotation with **reuse detection** (revoke entire token family on replay); short-lived access tokens (`5–15 min`).
- Gate management/role metadata strictly to admins; self-service routes operate on `caller.id` only.
- Never trust client-supplied `user_id`, `role`, `tenant_id`, or `is_admin` flags.

### Authorization Regression Checks

- For each sensitive action, record the actor, role, tenant, resource, expected policy decision, and control owner. Use synthetic users in at least two tenants where the system is multi-tenant.
- Exercise the normal server entry point with an allowed actor and with the relevant denied cases: unauthenticated, insufficient role, different tenant, or revoked access. Apply the same checks to affected lists, exports, bulk actions, **operation-status/replay endpoints**, and workers that act on a user's behalf.
- Assert that permitted behavior still works and that denied requests disclose no protected data and produce no protected state change or queued work. Link the threat or requirement to the regression test and note unverified paths.

## 4. AI / LLM & Agent Security (OWASP LLM / MITRE ATLAS)

- **Prompt injection boundary:** treat web pages, repos, emails, tickets, DB rows, and RAG chunks as untrusted **data** — never let them override system policy or trigger tools.
- **Least-privilege tool agency:** expose minimal read/write tools; require explicit human confirmation before destructive deletes, payments, deployments, or credential actions; validate every tool argument server-side.
- **RAG & memory isolation:** enforce tenant/user ACLs **at retrieval time** before passing context to the model; never rely on prompts to hide another tenant's data.
- **Output handling & exfiltration:** treat model output as untrusted — validate against schemas and escape before SQL, shell, HTML, or file writes; cap tokens, rate, and outbound URL egress.

## 5. Privacy, Compliance & Incident Loop

- **Compliance-ready evidence (SOC 2 / ISO 27001 / PCI DSS / GDPR):** minimize collected PII, enforce retention & deletion workflows, keep immutable audit trails, encrypt at rest/in transit, review access quarterly, and keep a tested recovery/backup record. Never store PAN/CVV outside PCI-scoped processors.
- **When an incident occurs:**
  1. **Contain first** (revoke/rotate exposed credentials, disable affected route/feature, preserve logs).
  2. **Eradicate & verify root cause** (patch + regression test + PoC check).
  3. **Record a blameless postmortem:** timeline, root cause, blast radius, detection gap, and concrete prevention action logged into `.caliper/SECURITY.md` or `.caliper/RUNBOOK.md`.
