---
name: caliper-crypto
description: Design and audit modern cryptography, password hashing, key derivation, envelope encryption, PQC hybrid agility, key zeroization, anti-rollback checkpoints, and crash-safe vault updates. Use whenever code encrypts data, manages keys, hashes passwords, signs releases, or performs crypto migrations.
---

# Caliper Crypto

Never invent custom ciphers, modes, or padding. Compose proven, audited primitives with explicit versioning and safe failure modes.

## 1. Approved Primitives (Ban Legacy Algorithms)

| Purpose | Use | Ban |
| :--- | :--- | :--- |
| **Symmetric AEAD** | `AES-256-GCM`, `ChaCha20-Poly1305` (unique nonce per key!) | ECB, CBC without MAC, RC4, DES/3DES, reused GCM nonces |
| **Password KDF** | `Argon2id` or `PBKDF2-HMAC-SHA256/512` (`>= 600,000` iters) | MD5, SHA-1, unsalted/fast SHA-256, plaintext |
| **Key Derivation / Wrapping** | `HKDF-SHA-256/512` with domain-separated `info` / AAD | Raw shared secret as key, un-domain-separated reuse |
| **Hashing / Integrity** | `SHA-256`, `SHA-384`, `SHA-512`, `BLAKE3` | MD5, SHA-1 |
| **Signatures / Key Exchange** | `Ed25519` / `ECDSA P-384` / `X25519` (RSA `>= 3072/4096` OAEP-SHA256/384 for compat) | RSA-1024/2048 new keys, PKCS#1 v1.5 encryption |
| **Hybrid PQC (when warranted)** | `ML-KEM-1024 + X25519` (KEM), `ML-DSA-87 + Ed25519` (sig) | Unaudited/custom PQC combinations |
| **CSPRNG** | OS CSPRNG (`secrets`, `os.urandom`, `getrandom`, `crypto.getRandomValues`) | `random`, `Math.random`, timestamp seeds |

## 2. Subtle Production Traps (Learned From Real Vaults)

- **Non-ASCII `compare_digest` crash:** Python's `hmac.compare_digest(str, str)` raises `TypeError` on non-ASCII characters. Always compare bytes: `hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))`.
- **Mutable key-buffer ownership:** unwrap sensitive keys into dedicated mutable buffers (`bytearray` / `Zeroizing`) and explicitly wipe them in `finally` — never blur ownership with long-lived session keys.
- **Pre-validate before unlocking:** verify credentials read-only against the authenticated header/snapshot *before* unlocking or migrating mutable state. Store failed-attempt rate limits in a **sidecar** when a sealed container cannot re-sign its header on failure.
- **Versioned envelopes & anti-downgrade:**
  - Tag every envelope with an explicit strict integer version (`strict=True`, reject booleans!) and domain-separated AAD (`app:purpose:v2`).
  - Dispatch KDF/wrap algorithms by the envelope's stored version so mixed-version vaults open cleanly during upgrades.
  - Reject **conflicting coexistence** (`v1` + `v2` mismatch) and **downgrades** (`v2 → v1`).
- **Crash-safe vault publication:** a durable rename publishes one file. For a primary and backup that must change together, use an existing transactional store or an explicit recovery protocol with one authoritative commit record. Stage and durably persist both authenticated copies before advancing the commit record. Bind the record to the same generation and expected copies, keep the previous committed generation available until the new one is committed, and acknowledge success only after the commit record is durable and both copies verify. Follow [Caliper Data](../../caliper-backend/caliper-data/SKILL.md) for the file and directory sync boundary.
- **Anti-rollback checkpoints:** maintain monotonic generation checkpoints on a separate trust domain/location when protecting offline files from replay/rollback. Define recovery if the checkpoint and commit record disagree. Recover a valid committed generation allowed by the checkpoint or fail closed with a repair path.
- **Public-key-only release configs:** keep private/escrow keys strictly **off** app hosts and out of Git; validate build inputs to reject private keys and partial keysets before packaging.
- **Native desktop credential boundaries:** in packaged desktop builds, hold sensitive tokens inside the native process boundary (Python/Rust) — never `sessionStorage` / `localStorage`.

## 3. Verification Discipline

- Never test migrations or rotations on live user data — use **disposable synthetic vaults/keys**.
- Verify round-trips across **old → new**, **tampered tag/header rejection**, **wrong key rejection**, **downgrade rejection**, and **zero plaintext leakage** in logs, temp files, or crash dumps.
- On a disposable vault, interrupt between copies and on both sides of commit publication, then reopen. Verify recovery selects the authenticated committed generation allowed by the checkpoint. Treat a failed sync after publication as an uncertain outcome and reconcile it before retrying.
- Wipe temporary plaintext files securely when operating in high-privacy environments.
