---
name: caliper-secure-code
description: Write secure-by-default code across Python, TypeScript/JS, Rust, SQL, and Shell following CodeGuard and OWASP Top 10:2025. Covers zero hardcoded secrets, injection, XSS/CSP, SSRF, path traversal, deserialization, safe file uploads, sanitized logging, and Rust memory safety. Use whenever writing or reviewing code touching untrusted input, files, auth, queries, or external calls.
---

# Caliper Secure Code

Prevent vulnerability classes at the root — never patch a single payload string.

## 1. Always-Apply Rules (Every Language)

1. **Zero hardcoded secrets:** never commit API keys, passwords, JWT secrets, private keys, or default prod credentials. Load via environment / secret manager (e.g., Pydantic `SecretStr`), verify `.env` is gitignored, and **rotate immediately** if a secret ever enters Git or chat logs.
2. **Treat all external input as untrusted:** validate type, length, range, and allowlisted pattern at every boundary (HTTP, CLI, file upload, webhook, IPC, env). Reject unexpected types instead of coercing.
3. **Parameterized queries only:** never interpolate user input into SQL, NoSQL operators (`$gt`, `$regex`), LDAP, or shell commands (`subprocess` with `shell=False` and arg lists).
4. **Path traversal guard:** resolve and assert containment before opening/writing any user-influenced path:
   ```python
   resolved = (base_dir / user_name).resolve()
   if not resolved.is_relative_to(base_dir.resolve()):
       raise ValueError("Path traversal blocked")
   ```
5. **Least privilege & centralized authz:** enforce authentication + **object-level (BOLA/IDOR)** + **role/tenant-level** checks inside shared server-side dependencies — never client-side only.
6. **Sanitized logging:** never log passwords, tokens, session IDs, keys, raw auth headers, or PII. Log event type, actor, request ID, resource ID, and outcome.
7. **Safe error surfaces:** return generic user-safe messages + machine codes; keep stack traces, SQL errors, and filesystem paths server-side only.

## 2. OWASP Top 10:2025 Quick Defense Matrix

| Category | Required Defense |
| :--- | :--- |
| **Broken Access Control & SSRF** | Deny by default; verify object + tenant ownership on every read/write; allowlist outbound URLs & block loopback/link-local/metadata IP ranges (`127.0.0.0/8`, `169.254.169.254`, `::1`, private RFC1918 unless explicitly internal). |
| **Security Misconfiguration** | Strict CSP, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, HTTPS/HSTS, disable debug/docs in prod, never combine `Access-Control-Allow-Origin: *` with `Allow-Credentials: true`. |
| **Supply Chain Failures** | Pin lockfiles, verify checksums/signatures, audit deps before prod, least-privilege CI tokens (`permissions: read`), avoid unreviewed install scripts. |
| **Cryptographic Failures** | Delegate to `caliper-crypto` (modern AEAD, strong KDF, TLS 1.2+/1.3, certificate validation always enabled — never `verify=False`). |
| **Injection & XSS** | Context-aware escaping, DOMPurify before any `dangerouslySetInnerHTML`, ban `eval`/`exec`/`new Function`/`innerHTML`/`insertAdjacentHTML`, block `javascript:`/`data:`/`vbscript:` URLs in `href`/`location.href`/`window.open`, validate `postMessage` `event.origin`, guard recursive merges against `__proto__`/`constructor`/`prototype` pollution, `rel="noopener noreferrer"` on `target="_blank"`, safe XML (`defusedxml`), safe YAML (`yaml.safe_load`), ban `pickle` on untrusted bytes. |
| **Insecure Design** | Threat model (`caliper-threat`), rate limits, idempotency, anti-automation on auth/reset routes. |
| **Authentication Failures** | Strong password hashing, constant-time compare (`hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))`), MFA support, lockout/rate limit on login & recovery. |
| **Integrity Failures** | Signed releases/artifacts, verified checksums, reject unsigned/downgraded payloads, verify webhook HMAC signatures. |
| **Logging & Alerting Failures** | Structured audit events for auth, role changes, exports, and destructive mutations. |
| **Mishandling Exceptions** | Fail closed (never allow access on caught error); release locks & clear sensitive buffers in `finally`. |

## 3. OWASP API Security Top 10 (2023), Uploads & Parsing Traps

| Risk | Required Defense |
| :--- | :--- |
| **API1 BOLA / IDOR** | Check object + tenant ownership inside the DB query or shared dependency on every `GET`/`PATCH`/`DELETE`. |
| **API2 Broken Auth** | Explicit JWT `alg` allowlist (reject `none`, prevent RS256↔HS256 confusion), validate `iss`/`aud`/`exp`/`nbf`, never fetch untrusted `jku`/`kid` URLs; OAuth 2.1 requires PKCE (`S256`), exact `redirect_uri` match, and cryptographic `state`. |
| **API3 BOPLA / Mass Assignment** | Strict input DTOs (never bind request JSON straight to ORM models); explicit output projections so hidden/internal fields never leak. |
| **API4 Resource Consumption** | Hard pagination caps, per-route body budgets, timeouts, rate limits, streaming uploads, and bounded regexes (avoid ReDoS nested quantifiers). |
| **API5 BFLA** | Deny-by-default function/role checks on every route; never rely on hidden UI buttons. |
| **API6 Sensitive Flows** | Anti-automation, idempotency keys, and replay guards on checkout, invite, coupon, OTP, and export flows. |
| **API7 SSRF & Open Redirect** | Allowlist outbound hosts/schemes and block loopback/link-local/metadata IPs (after DNS resolution!); allowlist redirect targets or require relative `/path`. |
| **API8–10 Misconfig / Inventory / Upstream** | Retire shadow/beta API versions, validate third-party webhook HMACs & upstream responses as untrusted, enforce CSRF protection (`SameSite` + token/`Origin` check) on cookie-authenticated mutations. |

- **GraphQL / gRPC:** cap query depth, complexity, and batch/alias counts; disable prod introspection when private; enforce per-field authz; validate gRPC metadata and message sizes.
- **File uploads:** verify magic bytes + allowlisted extensions, random server-generated filenames, size cap, store outside web root, serve downloads with `Content-Disposition: attachment` + `X-Content-Type-Options: nosniff`.
- **Log injection (CRLF):** use structured JSON logging or strip `\r`/`\n`/control chars from logged user strings.

## 4. Rust Security & Memory-Safety Rules

When building or auditing Rust services, CLIs, or native security modules:
- **Prefer `#![forbid(unsafe_code)]`** in application crates. Every required `unsafe` block must carry a `// SAFETY:` comment proving invariants and be isolated behind a safe API with tests.
- **No panics on untrusted input:** avoid `.unwrap()` / `.expect()` / unchecked indexing (`slice[i]`) in request, parser, or CLI paths — propagate typed errors via `Result` (`thiserror` / `anyhow` at binaries).
- **Integer safety:** use `checked_*` / `saturating_*` arithmetic for sizes, lengths, balances, and offsets (release builds wrap silently on overflow).
- **Constant-time & zeroization:** compare secrets/MACs with `subtle::ConstantTimeEq` (never `==`); wrap key/password buffers in `zeroize::Zeroizing<T>` so secrets clear on drop.
- **Safe process/file/SQL calls:** pass args via `Command::new(...).arg(...)` (never `Command::new("sh").arg("-c")` interpolation), use parameterized `sqlx`/`diesel` queries (never `format!` SQL), reject `..`/absolute paths, and canonicalize before prefix checks.
- **Async safety:** keep tasks cancellation-safe, avoid holding `std::sync::Mutex` guards across `.await`, bound channel capacities (`mpsc::channel(n)`), and enforce timeouts on I/O.
- **TLS & deserialization:** never call `danger_accept_invalid_certs(true)`; bound `serde` payloads & recursion depth against DoS.
- **Toolchain gates (when `rustc`/`cargo` are installed):** `cargo clippy --all-targets -- -D warnings`, `cargo fmt --check`, `cargo test`, plus `cargo audit` / `cargo deny check` when available. *(Always verify toolchain presence before claiming a Rust check passed.)*
