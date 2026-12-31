---
name: caliper-hardening
description: Harden owned builds and review the actual contents and inspection coverage of shipping artifacts. Use for package hygiene, release provenance, CI/CD, containers, HTTP headers/CSP, desktop binaries, Rust/Python packages, or defensive Counter-REA and BLA packaging.
---

# Caliper Hardening

Defense in depth: make attacks expensive, accidental leaks impossible, and builds verifiable. **Defensive use on owned software only.**

## 1. Web, API & Desktop Runtime Hardening

- **HTTP security headers:** strict `Content-Security-Policy` (no `unsafe-eval`, avoid `unsafe-inline` scripts), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or `frame-ancestors`), `Referrer-Policy: strict-origin-when-cross-origin`, HSTS on HTTPS origins.
- **Cookies & CORS:** `HttpOnly`, `Secure` (HTTPS), `SameSite=Strict` aligned to exact loopback/origin hostname; strict CORS origin allowlist.
- **Embedded WebView / desktop hardening:** enforce settings *just before* loading the verified URL (some runtimes re-apply defaults in ready callbacks); validate top-level message origins; keep secrets inside native code.
- **Rate limits & body budgets:** enforce per-IP/account limits on login, unlock, reset, and export routes, plus strict per-route payload caps.

## 2. CI/CD, Container, Kubernetes & Zero-Trust Hardening

- **Least-privilege workflows:** set explicit `permissions: { contents: read }` at workflow top level; elevate only on the single job that needs it. Prefer short-lived **OIDC federation** over static cloud keys.
- **Pin dependencies & actions:** commit lockfiles, enable Dependabot/Renovate, pin third-party GitHub Actions to **full 40-char commit SHAs** in high-risk repos, generate SBOMs (CycloneDX/SPDX) for releases, watch for typosquatting/dependency confusion, and avoid unpinned `curl | sh` in CI.
- **Pre-commit & CI secret scanning:** run secret scanning (e.g., `gitleaks` / `check_security.py`) on PRs and pre-commit hooks; rotate immediately on any leak.
- **Container hygiene:** minimal base image, non-root `USER`, multi-stage builds (no compilers/build secrets in final layer), `.dockerignore` excludes `.env`/`.git`/keys, read-only root FS where feasible.
- **Kubernetes Pod & Network Security:** enforce Pod Security Standard `restricted`, `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault`, default-deny `NetworkPolicy` (Ingress + Egress), and least-privilege RBAC (no wildcard `*` verbs/resources).
- **mTLS & zero-trust networking:** enforce `STRICT` mTLS mode in production (avoid `PERMISSIVE` past migration), short-lived workload certs with automated rotation, isolate/document any plaintext health/metrics ports.
- **Mobile & WebView hygiene:** store secrets in OS Keychain/Keystore (never plaintext prefs), disable unused WebView JS/file access, exclude sensitive caches from cloud backups, and allowlist deep-link schemes/hosts.
- **Stage before signing:** copy/stage final static assets before computing release manifests & signatures; verify artifact hashes match staged files.
- **Secrets in CI:** masked secrets only, never echo env vars, never print config files in logs.

### Release Provenance

Generate signed build provenance for the final artifact digest when the release pipeline supports it. At installation or deployment, verify the attestation signature against configured trust roots, match its subject to the digest being deployed, and enforce the expected source repository, revision or release ref, and builder identity or workflow. Promote the verified digest through environments and stop on missing or mismatched evidence where provenance is required. Record the digest and verification outcome. [SLSA artifact verification](https://slsa.dev/spec/v1.2/verifying-artifacts)

### Credential Rotation

- Track each credential's owner, scope, expiry or review date, and consumers in inventory metadata without the credential value. Prefer short-lived workload identity and automate rotation where the provider supports it.
- **Planned rotation:** issue a least-privilege replacement, switch consumers, verify their normal operations, then revoke the old credential and verify rejection. Keep the overlap bounded and document recovery if the switch fails.
- **Confirmed exposure:** revoke or disable the compromised credential at the provider as part of containment, scope affected access, and issue a new credential through a trusted channel. Verify consumers work again and the revoked credential is unusable. Record evidence without secret values and keep compromised credentials revoked during recovery.

## 3. Defensive Anti-RE / Counter-REA Packaging (Owned Builds Only)

When defending owned binaries/packages against automated AI reverse-engineering agents (e.g., BLA / obfuscator pipelines):
1. **Lint packaging gates first** — fix source-level footguns rather than suppressing warnings (`allow_*` flags are for labs only):
   - Replace isolated single-point boolean gates (`return true/false`, `if key == "..."`) with whole-input chained accumulators mixed into shared business state.
   - Replace reversible seal commitments with one-way `SHA-256` digests.
   - Keep plaintext secrets out of client bundles/source literals.
2. **Respect obfuscator byte limits:** keep security-critical source modules safely below tool/trial size ceilings, and verify across multiple random seeds near the ceiling.
3. **Always run full functional tests against the *hardened* output** (structural checks don't prove runtime equivalence). Keep clean originals outside build output so rollback is instant.
4. **Inspect the shipping artifact.** Use local, read-only inspection against the owned final package in a disposable workspace. In the report, give the package digest and the inspector name and version. Identify any older result for a different digest as stale. List confirmed unwanted contents by member path, including any debug symbols, source maps, embedded credentials and development files that violate the release policy. Then list coverage gaps by member and reason, including unsupported nested packages. Record listener or handle checks only when the package was exercised in an isolated runtime. Carry confirmed blockers and required coverage gaps into the [Ship Gate](../caliper-preprod/SKILL.md).

For ZIP-based releases, run `python3 inspect_release_zip.py <package>` using the [local inventory tool](./inspect_release_zip.py). It records the subject digest, tool version, member names, likely development artifacts and identified nested packages. Exit `0` reports inventoried names, `1` reports items to review, and `2` reports unreadable or unsupported input. It accepts regular ZIP files up to 128 MiB. Use separate authorized payload inspection for embedded secrets or unknown nested formats and separate isolated runtime evidence for listeners. Keep each check's scope and limitations with its result.

## 4. Rust Release Hardening Checklist

- `Cargo.toml` release profile: `overflow-checks = true` (when safety > micro-perf), `strip = "symbols"`, `lto = "thin"` or `true`, `panic = "abort"` (where appropriate for binaries).
- Audit crates & lints: `cargo clippy --all-targets -- -D warnings`, `cargo fmt --check`, `cargo test`, `cargo audit` (CVEs), and `cargo deny check` (licenses/duplicates/sources).
- Enable `#![deny(warnings)]` only in CI (`RUSTFLAGS="-D warnings"`), not in library source (avoids breaking downstream toolchains).
- Never disable TLS certificate verification (`danger_accept_invalid_certs(true)`).
- Fuzz security-critical parsers (`cargo fuzz` / property tests with `proptest`) when handling untrusted binary/text formats.
