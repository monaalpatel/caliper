# SECURITY.md — Threat Model, Trust Boundaries & Learned Security Rules

> Store at **`.caliper/SECURITY.md`** (keeps the repository root clean; root `SECURITY.md` works as a fallback for GitHub security policies). Never store live keys, tokens, credentials, or exploit payloads against production hosts here.

## 1. System & Trust Boundaries

- **Product & deployment:** `<desktop offline | web SaaS | API | CLI>`
- **Sensitive assets:** `<credentials, PII, financial ledgers, signing keys, tokens>`
- **Trust boundaries:**
  - `Untrusted input` → `<HTTP API / CLI args / file uploads / browser DOM / webhooks>`
  - `Auth & role boundary` → `<session guard, RBAC roles, tenant isolation>`
  - `Storage boundary` → `<DB / encrypted vault / object store / OS keychain>`

## 2. Cryptographic & Auth Posture

- **Passwords / KDF:** `<Argon2id or PBKDF2-HMAC-SHA256 >= 600k iterations>`
- **Encryption at rest / transit:** `<AES-256-GCM / TLS 1.3 / mTLS>`
- **Session & cookie policy:** `<HttpOnly, Secure, SameSite=Strict, idle lock>`
- **Secret management:** `<env vars / secret manager — zero secrets in Git>`

## 3. Accepted Risks & Compensating Controls

| Risk | Severity | Control / Mitigation | Revisit Trigger |
| :--- | :---: | :--- | :--- |
| `<risk>` | `<Med/Low>` | `<control>` | `<version / load / release>` |

## 4. Learned Security Rules (Reinforcement Loop)

> Max **10** active rules per category, priority-sorted. Include **`[YYYY-MM-DD]`**, **`Why:`**, and **`Do instead:`**. Prune superseded rules.

### Auth, Access Control & Sessions
- **[YYYY-MM-DD] Short rule**
  Why: `<vulnerability, bypass, or review finding>`
  Do instead: `<exact guardrail>`

### Crypto, Secrets & Storage
- **[YYYY-MM-DD] Short rule**
  Why: `<encoding, KDF, rollback, or leak trap>`
  Do instead: `<exact guardrail>`

### Input, Injection & Frontend Safety
- **[YYYY-MM-DD] Short rule**
  Why: `<XSS, traversal, SSRF, or parser finding>`
  Do instead: `<exact guardrail>`

### Release, Build & Pre-Prod Gates
- **[YYYY-MM-DD] Short rule**
  Why: `<CI, signing, artifact, or dependency issue>`
  Do instead: `<exact guardrail>`
