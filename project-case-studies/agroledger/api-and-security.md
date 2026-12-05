# AgroLedger — API and Security

> Back to [case study](README.md). Evidence from `backend/src/main.ts`, controllers, DTOs and `src/llm/`. Inspected 2026-12-05.

## 1. HTTP layer

`main.ts` sets up:

```ts
app.enableCors({ origin: 'http://localhost:3000' });
app.useGlobalPipes(new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true, transform: true }));
await app.listen(3001);
```

That is the whole cross-cutting setup. No global prefix, no exception filter, no helmet, no shutdown hooks, no throttler.

| Concern | Status | Evidence |
|---|---|---|
| Input validation | **Verified** — every DTO is a class-validator class and non-whitelisted fields are rejected | `ValidationPipe` config, `dto/` folders |
| CORS | Present but hardcoded to one development origin | `main.ts` |
| Error format | Nest default `{ statusCode, message, error }`; no filter normalizes domain errors | controllers/services |
| Status codes | Nest defaults (201 for POST). Service errors use `BadRequest`/`NotFound`/`Conflict` but the choice is not consistent across modules | `people.service.ts` uses Conflict; `credit.service.ts` uses BadRequest for similar conditions |
| Global exception handling | Not implemented | no `@Catch` class in `src/` |
| **Authentication** | **Not implemented** | see §2 |
| **Authorization** | **Not implemented** | see §2 |
| Rate limiting | **Not implemented** | no throttler dependency or guard |
| Request idempotency | Not implemented (internal status claims only) | see [transactions](transactions-and-concurrency.md) |

## 2. Authentication and authorization — absent

The schema has a `User` model with `email`, `passwordHash`, `role` and `MoneyTransaction.createdBy`. The source has `src/auth/authenticated-actor.ts`, which declares an interface and nothing else. No controller uses a guard, no request carries an actor, `createdBy` is never written (see [database-engineering.md](database-engineering.md) D5), and the sale/credit DTOs let the client set fields the server should own — e.g. `CreateSaleDto.status` lets a caller create a sale already in `COMPLETED`.

**Consequence:** on the network interface the backend listens on, anyone can confirm sales, cancel them, pay settlements, pay owners, and create money rows. There is no concept of "who did this" recorded.

**Classification:** Not implemented (planned in the schema, absent in the code).

This is the largest engineering gap in the project and the first thing to study in [08 Security Engineering](../../08-security-engineering/README.md) — specifically authentication vs authorization, and the principle that the server owns state transitions.

## 3. Raw SQL

| Site | Pattern | Assessment |
|---|---|---|
| Settlement/owner/cancel locks | `tx.$queryRaw\`SELECT … FOR UPDATE\`` tagged templates | **Verified safe** — Prisma parameterizes tagged-template values |
| `people.service.ts` name search | `$queryRawUnsafe` with `?` placeholders and an interpolated constant collation | Risk: the interpolated string is a constant, so there is no user-controlled injection today; `$queryRawUnsafe` should not be used when a tagged template would do |

## 4. SSRF in the LLM test endpoint

The LLM module lets an operator configure a provider base URL and test it. Since there is no authentication, "operator" means "anyone who can reach the port".

`src/llm/domain/base-url.rules.ts`:

- `isBlockedAddress` blocks `0.`, `169.254.` (link-local / cloud metadata), `224.`, `240.` and IPv6 `fe80:`/`ff0`, but **does not block RFC1918** (`10.`, `172.16–31.`, `192.168.`).
- The comment explains that loopback (e.g. a local Ollama at `127.0.0.1:11434`) is intentionally allowed. Private LAN addresses are meant to be behind an explicit insecure-URL opt-in — but `isBlockedAddress` does not enforce that; only `isLoopbackOrPrivateHost` does, and the two functions disagree about which ranges are "private".
- IPv4-mapped IPv6 (`::ffff:127.0.0.1`) and expanded IPv6 loopback (`0:0:0:0:0:0:0:1`) are not normalized before the checks, so string prefixes can be bypassed.

`src/llm/infrastructure/guarded-transport.ts` does apply real protection: it resolves DNS, pins the resolved IP so the connection goes where the check saw it go, refuses redirects and sets a timeout. That is the correct shape for an SSRF guard.

**Classification:**
- Redirect refusal and IP pinning: **Verified implementation**.
- Incomplete private-range policy and IPv6 normalization under no authentication: **Risk (potential vulnerability)** — unauthenticated clients could make the backend probe LAN hosts.

**Learning connection:** [08 → SSRF](../../08-security-engineering/README.md#topics), [02 → DNS](../../02-computer-networking/README.md#topics).

## 5. Secrets

- LLM provider credentials: encrypted at rest, AES-256-GCM, versioned ciphertext (`aes-gcm-secret.cipher.ts`). **Verified.**
- Key material: read from environment (`LLM_ENCRYPTION_KEY`); not in source.
- Test-provider responses: redact the key (`test-provider.use-case.ts`). **Verified.**
- **Database credentials:** hardcoded in `PrismaService` (`user: 'root', password: ''`). **Confirmed defect** — see [database-engineering.md](database-engineering.md) §5.
- Logging: `ai.service.ts` logs the full raw model response with `console.log`. Not a secret, but it records model output (which includes names from rubber notes) in the log stream.

## 6. File upload

`ai.controller.ts` accepts an image for rubber-note scanning: 5 MB in memory, accepted MIME types filtered on the **client-declared** `Content-Type`.

**Classification:** Risk. A declared MIME type is not evidence of content; a non-image body reaching the model or the image decoder is reachable. Compare with Raccoon Coffee's magic-byte verification in its own case study.

## 7. Assessment

| Area | Verdict |
|---|---|
| Input validation | Verified, strong |
| Authentication / authorization | Not implemented |
| Error handling consistency | Needs improvement |
| HTTP hardening (helmet, CORS, throttling) | Not implemented |
| SSRF guard | Partially verified; policy gaps |
| Secrets at rest | Verified for LLM; defect for DB |
| Upload validation | Risk |

## 8. Priority order

1. Authentication + authorization, with server-owned state transitions (a caller must not be able to choose `Sale.status`).
2. Database credentials from `DATABASE_URL`.
3. Private-range policy and IPv6 normalization in `base-url.rules.ts`, and the insecure-opt-in enforced consistently.
4. Magic-byte verification on uploads.
5. Global exception filter with one error contract.
