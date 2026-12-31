---
name: caliper-api
description: Design and implement robust HTTP/REST, GraphQL, gRPC, and RPC APIs in any language (Node/TS, Python, Go, Rust, C/C++, Java) with strict validation, minimal mutation contracts, RFC 9457 / structured errors, W3C traceparent correlation, per-route body budgets, safe partial updates, and clean handler/service separation. Use when adding, modifying, or reviewing endpoints, schemas, or middleware.
---

# Caliper API

Keep APIs boring, strict, predictable, and hard to misuse.

## 1. Layering & Dependencies

- **Thin handlers, focused services:** keep HTTP/RPC parsing, status codes, and auth/role guards at the transport boundary (routers/controllers/handlers); put domain logic, invariants, and transactions in services/domain modules.
- **Trace consumers before trimming responses:** never drop fields from an existing success payload until every frontend/CLI/test caller is traced. Prefer minimal `{ "status": "ok", "id": ... }` acknowledgements for *new* writes and let callers reload through canonical read endpoints.
- **Keep route dependencies import-clean:** avoid circular imports between CLI/root utilities and backend packages; check both `PYTHONPATH=backend` and root imports when a package hosts CLI tools.

## 2. Strict Request & Response Validation

- **Explicit typed schemas on every boundary:** validate request bodies, query params (`min`/`max`, length, bounds), and response shapes strictly — never trust raw JSON, protobuf defaults, or form strings.
  - **Python (`Pydantic v2`):** `bool` subclasses `int`, so `Literal[1, 2]` and plain `int` can coerce `True`/`False`. Use `Annotated[int, Field(ge=1, le=2, strict=True)]` for versions, enums, and numeric flags.
  - **Node/TS (`Zod`/`Valibot`):** use `.strict()` on object schemas and avoid silent string-to-number coercion on IDs/flags.
  - **Go (`encoding/json`):** call `dec.DisallowUnknownFields()` and reject trailing JSON tokens; distinguish omitted vs zero values with pointers when patching.
  - **Rust (`serde`):** use `#[serde(deny_unknown_fields)]` on write contracts and explicit integer bounds; never `.unwrap()` untrusted input.
  - **C/C++:** validate buffer lengths before copy/parse, use explicit fixed-width integer checks for overflow/signedness, and reject malformed encodings early.
- **Partial update contract (`PATCH` / scoped edits):**
  - Distinguish **omitted** (preserve existing value) from **explicit `null` or `0`** (intentional edit where accepted).
  - Use **narrow route contracts** for narrow editors (e.g., updating contact info must never overwrite pricing, inventory, or unrelated configuration).
  - Reject or no-op unchanged drafts cleanly *after* checking snapshot version and ownership.
- **Repeated assignments with side effects:** before skipping an "unchanged" write, check whether downstream overrides or dependent rows must still be cleared or recalculated.

## 3. Body Budgets & Batching

- **Endpoint-specific body limits:** never give credential or single-record routes the same body limit as bulk imports (e.g., `4 KiB` for credential/auth routes vs `256 KiB` for bounded record-migration batches).
- **Batch by serialized UTF-8 bytes**, not just row count — multi-byte Unicode strings blow past row-based size assumptions silently.

## 4. Structured Errors & Status Codes

Return one consistent error shape everywhere:

```json
{ "detail": "Plain-language user-safe message", "code": "MACHINE_READABLE_CODE" }
```

| Status | Use For |
| :--- | :--- |
| `400` / `422` | Invalid payload, constraint violation, bad query parameter |
| `401` | Unauthenticated / expired session |
| `403` | Authenticated but forbidden / locked session / wrong role |
| `404` | Missing resource (avoid leaking existence across tenants/roles) |
| `409` | Application/body-version conflict, idempotency key reused with different input, invalid state transition |
| `412` | Failed HTTP conditional precondition header (`If-Match`, `If-Unmodified-Since` per RFC 9110) — preserve existing shipped client contracts during transitions |
| `413` | Payload exceeds route byte budget |
| `429` | Rate limit exceeded |
| `500` | Unexpected failure — log full detail server-side, return generic safe message to client |

- **Preserve recovery metadata.** Distinguish accepted or pending work, durable completion, and an uncertain outcome. Expose the operation key or status reference where applicable so callers can reconcile before retrying. Report durable completion only after the promised storage guarantee is met.
- **Never leak** stack traces, SQL errors, file paths, or secrets in HTTP responses.
- **New public APIs:** prefer **RFC 9457 Problem Details** (`application/problem+json`: `type`, `title`, `status`, `detail`, `instance`) where applicable, and keep existing shipped `{"detail", "code"}` contracts stable. Echo the W3C **`traceparent`** header (OpenTelemetry) and include `traceId` in error bodies so clients can report incidents without exposing internal diagnostics.

## 5. Runtime, Middleware & Protocol Essentials

- Keep middleware lean and non-blocking; avoid constant disk flushes on rolling session timestamps (`last_active`).
- Propagate request cancellation/timeouts (`AbortSignal`, `context.Context`, async cancellation) down to DB queries and outbound calls, and drain in-flight work cleanly on graceful shutdown (`SIGTERM`).
- Align CORS origins and cookie `SameSite` policy with exact hostnames (`localhost` vs `127.0.0.1` drop `SameSite=Strict` cookies across each other).
- Document breaking API changes via versioned routes/schemas (OpenAPI, GraphQL SDL, `.proto`) rather than silently mutating existing contracts.

## 6. Compatibility Checks for Evolving APIs

- **Establish the baseline.** Identify supported consumers and use the last shipped contract when checking an existing API. Compare OpenAPI schemas with the project's existing tooling when available. Review required request inputs, removed or renamed fields, type/nullability changes, response enums, status codes, and error shapes.
- **Exercise a supported existing consumer against the changed server.** Cover representative success and error paths, plus behavior the schema cannot capture, such as pagination order or retry semantics when affected. Use existing client or contract fixtures where available. Record any consumers or checks you could not verify.
- **Handle intentional breaks explicitly.** Keep the old behavior available through the transition or coordinate a versioned migration with affected consumers.
