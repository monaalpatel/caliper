---
name: caliper-security
description: Defensive security, pre-push, and pre-production router covering OWASP Top 10:2025, API security, secure coding (Node/Python/Go/Rust/C), cryptography & key hygiene, STRIDE threat modeling, RBAC/multi-tenant auth, AI/LLM security, authorized pentest/triage loops, supply-chain/CI hardening, release artifact inventory, pre-push overwatch (`check_prepush.py`), and Ship-Gate audits (`check_security.py`). Load only the narrow module needed.
---

# Caliper Security

One entry point for **defensive** security engineering, hardening, and pre-production verification. Only test, audit, or harden software **you own or have explicit written authorization to test**.

## Routing Table

| Task | Load Module |
| :--- | :--- |
| Secure coding, OWASP Top 10:2025, secrets, injection, XSS/SSRF, path traversal, Rust memory safety | [`./caliper-secure-code/SKILL.md`](./caliper-secure-code/SKILL.md) |
| Encryption, KDFs, envelopes, PQC agility, key zeroization, anti-rollback, vault crash recovery | [`./caliper-crypto/SKILL.md`](./caliper-crypto/SKILL.md) |
| STRIDE threat modeling, auth/RBAC/session design, authorization regression checks, privacy logging, incident response | [`./caliper-threat/SKILL.md`](./caliper-threat/SKILL.md) |
| Authorized pentesting, white-box/API/OWASP/CI triage & fix-verify loops (Strix / Shannon) | [`./caliper-pentest/SKILL.md`](./caliper-pentest/SKILL.md) |
| Supply chain, CI/CD, release provenance, credential rotation, headers/CSP, Counter-REA/BLA and Rust release hardening | [`./caliper-hardening/SKILL.md`](./caliper-hardening/SKILL.md) |
| Pre-push overwatch guard (outgoing diffs + full repo: secrets, conflict markers, contracts, tests, `check_prepush.py`) | [`./caliper-overwatch/SKILL.md`](./caliper-overwatch/SKILL.md) |
| Pre-production Ship Gate (`SEC`, `DB`, `CODE`, `DEP`, `AI`, `DEPLOY`, `FE`, `OBS`) + static scanner | [`./caliper-preprod/SKILL.md`](./caliper-preprod/SKILL.md) |

## Assets & Reinforcement Loop

- **Starter threat model, trust boundaries & security memory:** [`./templates/SECURITY.md`](./templates/SECURITY.md)
- **Zero-dependency pre-push overwatch guard:** [`./caliper-overwatch/check_prepush.py`](./caliper-overwatch/check_prepush.py)
- **Zero-dependency static security & pre-prod scanner:** [`./caliper-preprod/check_security.py`](./caliper-preprod/check_security.py)

**Reinforcement cycle:** Read `.caliper/SECURITY.md` (fallback: root `SECURITY.md`) → design/harden with the matching module → run `check_security.py` + tests → log recurring findings back (`[YYYY-MM-DD] Short rule` + `Why:` + `Do instead:`, max 10/category). Keep project-specific findings local; propose universal security rules for `caliper-security` explicitly.

## Default Workflow

- **Building a security-sensitive feature:** `caliper-threat` → `caliper-secure-code` (+ `caliper-crypto` if keys/encryption) → `caliper-preprod`.
- **Before pushing / opening a PR:** `caliper-overwatch` (`check_prepush.py` on outgoing commits + `--all` before major merges) → fix blockers → re-verify.
- **Before deploying / releasing:** `caliper-preprod` (`check_security.py` + manual checklist) → fix Critical/High → re-scan.
- **Fixing scan/pentest findings:** `caliper-pentest` (triage Critical → Low, patch root cause, re-run PoC + scanner).
