# AgroLedger — project case study

> Consolidated from the six pre-redesign case-study files (2026-12-05/06) during the 2026-12-07 redesign. Every heading is preserved, in file order; the "Source" note under each heading names the original file. Findings referenced here are audited in [`audits/agroledger.md`](../../audits/agroledger.md).

## Contents

- [File README.md](#README)
- [File api-and-security.md](#api-and-security)
- [File architecture.md](#architecture)
- [File database-engineering.md](#database-engineering)
- [File lessons-learned.md](#lessons-learned)
- [File transactions-and-concurrency.md](#transactions-and-concurrency)

---

## README

<sub>Source: `project-case-studies/agroledger\README.md`</sub>

> Part of the [Backend Engineering Lab](../../README.md) · Source: `D:\agroledger` (local checkout, branch `master`, clean) · GitHub: <https://github.com/Sakbanullah/agroledger>
> Inspected: 2026-12-05. Analysis is read-only; no files in the project were changed.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary |
| [architecture.md](#architecture) | Module boundaries, the LLM hexagonal module, layering |
| [database-engineering.md](#database-engineering) | Schema, constraints, migrations, integrity findings |
| [transactions-and-concurrency.md](#transactions-and-concurrency) | Financial workflows traced end-to-end, lock order, races |
| [api-and-security.md](#api-and-security) | HTTP layer, validation, auth gap, SSRF |
| [lessons-learned.md](#lessons-learned) | What is strong, what is weak, linked learning topics |

**Update 2026-12-05:** the retry-contract defect noted at §5 is **fixed** in AgroLedger commit `abd602b` (`withRetry` now reads `httpStatus`, not the inherited `status = 400`). Full record: [Experiment — Retry contract mismatch](../../evidence/experiments/retry-contract-mismatch-agroledger/README.md).

---

## 1. Purpose

AgroLedger is a farm-ledger application for palm-oil (*sawit*) and rubber (*karet*) farms. It records harvests, sales, worker weighings, settlements (payments to rubber tappers and farm owners), credit (kasbon) and money transactions, and produces cash-position, income/expense and financial-explorer reports. The domain is Indonesian farm accounting, with a distinction between farms the user owns (`OWN`) and farms belonging to relatives (`RELATIVE`) whose proceeds pass through the user.

The repository has a Next.js frontend (`app/`, root `package.json`) and a NestJS backend (`backend/`). This analysis covers the backend.

## 2. Stack (verified from `backend/package.json`, `prisma/schema.prisma`, source)

| Layer | Technology | Evidence |
|---|---|---|
| Language | TypeScript (strict build through `tsc`/Nest) | `backend/package.json` |
| Framework | NestJS 12 (`@nestjs/common ^12.0.1`) | `backend/package.json` |
| ORM | Prisma 7 client with `@prisma/adapter-mariadb` | `backend/package.json`, `src/prisma/prisma.service.ts` |
| Database | MariaDB / MySQL | adapter import, `SELECT … FOR UPDATE` syntax |
| Validation | `class-validator` + `class-transformer` in a global `ValidationPipe` | `src/main.ts` |
| Testing | Jest 30 + ts-jest declared; actual tests live outside `backend/` | `backend/jest.config.ts`, `backend/test/` |
| Lint | oxlint | `scripts.lint` |
| LLM | `@google/genai` and `openai` SDKs through a hexagonal module | `src/llm/`, `src/ai/` |

## 3. Architecture in brief

Controller → service → Prisma. Sixteen domain modules plus a Prisma module and a hexagonal LLM module. Domain rules that must be pure (sale status transitions, settlement status, money-flow role, base-URL rules) are extracted into small pure modules and unit-checked. Financial writes are executed inside `$transaction(ReadCommitted)` blocks with explicit row locks (`SELECT … FOR UPDATE`) and a documented global lock order (`src/common/lock-order.ts`). Details in [architecture.md](#architecture).

## 4. Scope of inspection

Inspected: `backend/prisma/` (schema + 11 migrations), `backend/src/` (133 tracked files: every module listed in `app.module.ts`), `backend/jest.config.ts`, `backend/test/`, `backend/tempoary/backend` (where the real test suite lives), and read-only `git status`/`git log`.

Not inspected: the Next.js frontend, actual runtime behavior, the database contents, and whether the check scripts pass today (running them would write to a database — out of scope for a read-only audit).

## 5. Verified implementation summary

Implemented and verified:

- **Transactional financial writes.** `paySettlement`, `settleSale`, `cancelSale`, `deleteDraftSale`, `confirmSale` all run inside `$transaction` with `FOR UPDATE` row locks and conditional status claims (`updateMany where status = …`) so a retried or concurrent request cannot pay twice.
- **Documented lock order.** `src/common/lock-order.ts` states `Sale → Settlement → CreditAccount → OwnerSettlement` and lists every current caller.
- **Hexagonal LLM module.** `src/llm` has `domain/`, `application/` (ports + use cases), `infrastructure/` (adapters, AES-GCM cipher, guarded transport), `interface/`. Credentials are encrypted at rest with AES-256-GCM.
- **SSRF mitigation on LLM transport.** `guarded-transport.ts` resolves and pins the IP, refuses redirects, sets timeouts and blocks link-local/metadata/unspecified/multicast ranges.
- **Pure domain rule modules** with colocated `*.check.ts` scripts, several of which run against a real database inside a rolled-back transaction.

Weak or incomplete (full evidence in the linked documents):

- **No authentication or authorization anywhere.** Every endpoint is open; `src/auth/authenticated-actor.ts` is an unused interface and the `User` model is unused.
- **Two contradictory income calculations.** The financial explorer excludes RELATIVE-farm passthrough gross; `/reports/finance-summary` includes it.
- **CSV export cursor bug** that can skip or duplicate rows.
- **Duplicate opening balances** possible under concurrency.
- **No database-level CHECK constraints** for money types/statuses; `MoneyTransaction` has no dedup key.
- **Hardcoded database credentials** in `PrismaService`.
- **The documented lock order is not enforced**, and the owner-payment path can interleave with sale cancellation.

## 6. Known limitations of this case study

- Findings are **static**: a "confirmed defect" here means the code as written produces the described behavior. It does not mean the bug occurs in production, and nothing was executed.
- "Risk requiring testing" marks behavior that depends on interleaving; no concurrency was exercised.
- Line numbers drift. Evidence cites file path and symbol; one confirmed defect (the CSV cursor) cites a line range as of 2026-12-05.
- Any claim in `README.md`, `AGENTS.md` or commit messages was treated as a hypothesis and checked against source; where it matched, this study says so.

## 7. Links

- Original project: <https://github.com/Sakbanullah/agroledger>
- Related learning domains: [04 Database Engineering](../../curriculum/README.md), [06 Concurrency and Parallelism](../../curriculum/README.md), [08 Security Engineering](../../curriculum/README.md), [09 Software Architecture](../../curriculum/README.md), [11 Reliability Engineering](../../curriculum/README.md), [12 Testing Engineering](../../curriculum/README.md)
- Consolidated views: [Engineering matrix](../../projects/README.md), [Knowledge gaps](../../progress.md)

---

## api-and-security

<sub>Source: `project-case-studies/agroledger\api-and-security.md`</sub>

> Back to [case study](#). Evidence from `backend/src/main.ts`, controllers, DTOs and `src/llm/`. Inspected 2026-12-05.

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
| Request idempotency | Not implemented (internal status claims only) | see [transactions](#transactions-and-concurrency) |

## 2. Authentication and authorization — absent

The schema has a `User` model with `email`, `passwordHash`, `role` and `MoneyTransaction.createdBy`. The source has `src/auth/authenticated-actor.ts`, which declares an interface and nothing else. No controller uses a guard, no request carries an actor, `createdBy` is never written (see [database-engineering.md](#database-engineering) D5), and the sale/credit DTOs let the client set fields the server should own — e.g. `CreateSaleDto.status` lets a caller create a sale already in `COMPLETED`.

**Consequence:** on the network interface the backend listens on, anyone can confirm sales, cancel them, pay settlements, pay owners, and create money rows. There is no concept of "who did this" recorded.

**Classification:** Not implemented (planned in the schema, absent in the code).

This is the largest engineering gap in the project and the first thing to study in [08 Security Engineering](../../curriculum/README.md) — specifically authentication vs authorization, and the principle that the server owns state transitions.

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

**Learning connection:** [08 → SSRF](../../curriculum/README.md), [02 → DNS](../../curriculum/README.md).

## 5. Secrets

- LLM provider credentials: encrypted at rest, AES-256-GCM, versioned ciphertext (`aes-gcm-secret.cipher.ts`). **Verified.**
- Key material: read from environment (`LLM_ENCRYPTION_KEY`); not in source.
- Test-provider responses: redact the key (`test-provider.use-case.ts`). **Verified.**
- **Database credentials:** hardcoded in `PrismaService` (`user: 'root', password: ''`). **Confirmed defect** — see [database-engineering.md](#database-engineering) §5.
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

---

## architecture

<sub>Source: `project-case-studies/agroledger\architecture.md`</sub>

> Back to [case study](#). Evidence from `backend/src/` as inspected on 2026-12-05.

## 1. Module map

`src/app.module.ts` imports 18 modules. Each owns a controller, a service and DTOs:

| Module | Role |
|---|---|
| `farms`, `people`, `commodities`, `harvests` | Reference data: farms, owners (types incl. `RELATIVE_OWNER`), commodities, harvest records |
| `sales` | Sales lifecycle: create → confirm → complete; commission; cancellation |
| `rubber-workers` | Rubber tappers, weighings, drafts, scanning assist |
| `settlements` | Per-worker settlement rows, payment, reconciliation, migration backfill |
| `owner-settlements` | Farm owners' shares and payouts |
| `credit` | Kasbon (advance/credit) accounts and transactions |
| `money-transactions` | Cash ledger (IN/OUT rows) and opening balance |
| `financial-explorer` | Ledger explorer, daily series, category breakdown, CSV export |
| `reports` | Dashboard summary and finance summary |
| `settings` | Default commission setting |
| `health` | `SELECT 1` health endpoint |
| `ai` | Rubber-note scanning (image → structured workers), prompt + fuzzy matching |
| `llm` | Provider configuration: CRUD, activation, model listing, test |

## 2. Layering and dependency direction

The common modules follow the NestJS default: thin controller, service containing domain + persistence logic, Prisma called directly from the service. There is no repository abstraction for the ledger modules. This is a legitimate choice for a single-database application: it removes an indirection that would only delegate to Prisma. The cost is that services are large — `settlements.service.ts` is 1,306 lines and `sales.service.ts` is 905 — and that SQL-level concerns are interleaved with business rules.

**Pattern worth studying: pure rule modules.** Rules that decide state without touching the database are kept as pure functions in their own files:

- `sales/sale-status.ts` — status constants and transition predicates (e.g. `cancellationBlocker`).
- `settlements/settlement-status.ts` — `isSettlementSettled`, `isSettlementPaymentGuarded`.
- `financial-explorer/money-flow-role.ts` — `flowRoleFor`, `signedOwnCash`.
- `financial-explorer/financial-explorer.calculator.ts` — `classify`, `openingBalanceBefore`, `summarize`, `dailySeries`.

Each has a colocated `*.check.ts` that exercises it without a database (or with a rolled-back transaction). This is the most maintainable part of the codebase: the rules can be read and tested without the framework.

**Assessment:** Verified. Appropriate for the project's size. The main maintainability risk is service size and the lack of a boundary between "compute money" and "write money".

## 3. The LLM module — a three-layer design that mostly works

`src/llm` is the only part of the backend with clean dependency layers:

```text
interface/      llm-providers.controller.ts, dto/         (HTTP)
application/    ports.ts, use-cases/*, prepare-provider-input.ts
domain/         llm-provider.ts, llm-protocol.ts, base-url.rules.ts, chat-body.ts
infrastructure/ adapters/gemini.adapter.ts, adapters/openai-compatible.adapter.ts,
                aes-gcm-secret.cipher.ts, guarded-transport.ts, prisma-llm-provider.repository.ts
```

`application/ports.ts` declares what the use cases need (a repository, a transport, a cipher); `llm.module.ts` wires the infrastructure implementations. Use cases like `resolve-active-llm.use-case.ts` and `test-provider.use-case.ts` depend on the ports, so the provider-resolution logic can be tested without a network or database.

**What is strong:**

- Dependencies point inward: the domain rules (`base-url.rules.ts`) have no I/O, and the infrastructure imports them.
- Secrets are encrypted with AES-256-GCM (`infrastructure/aes-gcm-secret.cipher.ts`), with a key derived from `LLM_ENCRYPTION_KEY` and a versioned payload format, so ciphertext can be rotated later.
- The transport (`infrastructure/guarded-transport.ts`) is the single place outbound requests leave the process, so SSRF policy is centralized.

**What is weak:**

- The layering stops at `src/llm`. The scanning feature in `src/ai` calls the LLM module and then does its own prompt building and fuzzy name matching (`ai.service.ts`), so the "domain" of scan semantics lives in a service again.
- `application/ports.ts` is not enforced by the type system beyond TypeScript's structural typing; nothing prevents an adapter from importing a `prisma` client.

**Learning connection:** [09 Software Architecture → Hexagonal Architecture](../../curriculum/README.md), and [Dependency Injection](../../curriculum/README.md). This is a genuine ports-and-adapters example to study, and the `src/ai` boundary is a genuine example of where hexagonal architecture leaks back into a service.

## 4. Cross-cutting gaps

| Concern | Reality in AgroLedger | Where to study |
|---|---|---|
| Error handling | Services throw Nest `BadRequestException`/`NotFoundException`; there is no global exception filter, so the response shape is Nest's default and internal error detail can surface | [00 → Error handling](../../curriculum/README.md) |
| Logging | No structured logging; `console.log` in `ai.service.ts`; a `Logger` in the guarded transport only | [13 → Structured logging](../../curriculum/README.md) |
| Shutdown | `bootstrap()` has no `.catch`; `enableShutdownHooks()` is not called | [11 → Graceful degradation](../../curriculum/README.md) |
| Health | `GET /health` runs `SELECT 1`; no readiness vs liveness distinction | [11 → Health checks](../../curriculum/README.md) |
| Config | `PrismaService` hardcodes host/user/password instead of reading `DATABASE_URL`; `main.ts` hardcodes the CORS origin and port | [00 → Configuration management](../../curriculum/README.md) |

`bootstrap()` also ignores the promise it returns (`bootstrap();` without `await` or `.catch`), so a startup failure becomes an unhandled rejection instead of a clear crash.

---

## database-engineering

<sub>Source: `project-case-studies/agroledger\database-engineering.md`</sub>

> Back to [case study](#). Evidence from `backend/prisma/schema.prisma` and `backend/prisma/migrations/` as inspected on 2026-12-05.

## 1. Schema overview

Twenty models. The financial core:

```text
Farm ─┬─ Harvest
      ├─ Sale ─┬─ RubberSaleWorker ─ RubberSaleWorkerWeighing
      │        ├─ Settlement ─ SettlementReconciliation
      │        ├─ OwnerSettlement
      │        ├─ SaleCancellation  (SetNull on the sale)
      │        └─ ScanDocument ─ ScanResult
      └─ MoneyTransaction (optional farmId)

Person ─ CreditAccount ─ CreditTransaction
User ─ MoneyTransaction.createdBy (nullable)
```

`MoneyTransaction` is the cash ledger: one row per movement of money, `type` IN/OUT, `category`, `amount Decimal(12,2)`, `referenceType`/`referenceId` pointing at the business object that caused it.

Prisma relations are mostly `onDelete: Restrict` for financial parents (`Sale.farm`, `Sale.commodity`, `Settlement.worker`), which is the right default: a farm or person with financial history should not disappear.

## 2. What the schema does well

| Strength | Evidence | Learning topic |
|---|---|---|
| Composite uniqueness prevents duplicate business rows | `Settlement @@unique([saleId, workerId])`, `OwnerSettlement @@unique([saleId, ownerId])`, `RubberSaleWorker @@unique([saleId, workerId])`, `FarmOwner @@unique([farmId, personId])` | [04 → Constraints](../../curriculum/README.md) |
| Dedup keys on payment links | `Settlement.cashTransactionId @unique`, `creditTransactionId` unique | [04 → Transactions](../../curriculum/README.md) |
| Snapshot of price/share on the money row | `SaleCancellation.totalWeightKg`, `pricePerKg` frozen when a completed sale is cancelled | [04 → Database schema design](../../curriculum/README.md) |
| Restrict over cascade where history matters | `Sale.farm` Restrict, `Sale.commodity` Restrict, `MoneyTransaction.farm` SetNull | [04 → Constraints](../../curriculum/README.md) |
| Ledger indexes | `MoneyTransaction @@index` on `transactionDate`, `type`, `category`, `farmId` | [04 → B-Tree](../../curriculum/README.md) |
| Raw expression index Prisma cannot express | migration `20261117000000_add_person_name_unique_index` creates a `UNIQUE INDEX … LOWER(TRIM(name))` so "Budi" and " budi " collide | [04 → Indexing](../../curriculum/README.md) |

The practice of noting, in a migration, that Prisma cannot represent an index and writing it by hand is exactly right: generated migrations that rebuild the table would drop it.

## 3. Findings

| # | Finding | Evidence | Classification |
|---|---|---|---|
| D1 | All status and money-type fields are free-form `String`, with no CHECK constraint or enum in the database: `Sale.status`, `MoneyTransaction.type`/`category`, `Settlement.status`, `CreditTransaction.type`, `SaleCancellation.status` | `schema.prisma` model `Sale` L103, `MoneyTransaction` L317–318, `Settlement` L219, `CreditTransaction` L195 | **Confirmed defect (missing constraint)** |
| D2 | No dedup key on `MoneyTransaction`. `(referenceType, referenceId, category, type)` is not unique, so two concurrent settlements could each write an income row | model `MoneyTransaction` | **Confirmed** |
| D3 | `MoneyTransaction.referenceId` is a bare `Int` shared by Sale, Settlement, OwnerSettlement and CreditTransaction, so it cannot be a foreign key to any of them and nothing enforces that the referenced row exists | L323–324 | Risk (intentional polymorphism) |
| D4 | `Settlement.sale` and `OwnerSettlement.sale` cascade on delete. Database policy allows a sale delete to remove payment history; the service guards with `deletionBlocker`, but the database does not | L238, L351 | Needs improvement |
| D5 | `MoneyTransaction.createdBy` is never populated by any writer (no `createdBy:` assignment in services), so the audit column is always null | L326–330 | Confirmed |
| D6 | Denormalized cached totals: `OwnerSettlement.outstandingAmount`/`settledAmount`, `Sale.commissionAmount`/`ownerShareAmount`. Any path that misses an update leaves them stale | L343–345 | Needs improvement |
| D7 | No index on `MoneyTransaction.(referenceType, referenceId)` even though settlement lookups query by that pair | lookups in `settlements.service.ts` | Performance concern |
| D8 | Financial check scripts initialize the database and run against the live schema; one (`finalize-draft.mutation.check.ts`) creates a temporary trigger | `rubber-workers/finalize-draft.mutation.check.ts` | Risk (safe only on a throwaway DB) |

D1 is the most important: the database can be put into an impossible state (a settlement with `status = 'PAID'` is fine, but `status = 'paidd'` is equally accepted). Application code is the only guard.

## 4. Migrations

Eleven migrations (2026-09-08 → 2026-11-25). Most are additive. Two are not:

- `20261121120000_settlement_payment_status` — adds and backfills a status column.
- `20261125120000_verify_settlement_backfill_payment_shapes` — a stored procedure that checks the backfill with `SIGNAL` on violation.

The backfill verification procedure is a strong practice: the invariant is enforced at the only moment the data is changed. It has no rollback script, which is common for data migrations; recovery relies on the backup.

**Lesson:** data migrations need the same review as code. The check belongs alongside the backfill, not in a separate Jest file that may or may not be run.

## 5. Connection handling

`PrismaService` constructs the adapter with literal values:

```ts
new PrismaMariaDb({ host: 'localhost', port: 3306, user: 'root', password: '', database: 'agroledger', connectionLimit: 5 })
```

- **Confirmed defect for deployment:** the application ignores `DATABASE_URL` even though the Prisma CLI reads it from `prisma7.config.ts`. A deployed process connects to whatever local database exists with a passwordless root account.
- `connectionLimit: 5` is a small pool. Under concurrency, requests queue on the pool; line-level waits are not distinguishable from deadlocks.

**Learning connection:** [04 → Connection pooling](../../curriculum/README.md), [00 → Configuration management](../../curriculum/README.md).

## 6. Data integrity assessment

The service layer applies checks that the schema does not:

- Gross = `totalWeightKg × pricePerKg`, computed in JavaScript at confirm time and recomputed in reports.
- Karet requires `Σ worker weight = total weight` at confirm; the comparison is `!==` on floating-point values from the database.
- Money is `Decimal` in the database but arithmetic happens in JavaScript `Number`, then is written back as a Decimal.

`Number` is IEEE-754 double precision: it represents amounts up to 2^53 exactly, so rupiah amounts are safe as integers. Once a division produces a fraction (`workerShare = gross / 2`, then minus kasbon), the stored value is the double's rounded decimal, and there is no explicit rounding step to two decimal places before storage. The database will accept it, but cents will drift if many such values are summed.

**Learning connection:** [04 → Relational algebra](../../curriculum/README.md), [01 → Type systems](../../curriculum/README.md) (numeric representation), and the admonition in [04 Database Engineering](../../curriculum/README.md) to prefer the database's numeric type and explicit rounding.

## 7. Assessment

| Aspect | Verdict |
|---|---|
| Normalization | Reasonable: money ledger and business objects are separate; caches are explicit |
| Constraints | Weak at the database level (D1), strong at the composite-key level |
| Migrations | Well organized; includes verification procedure; no rollback for data changes |
| Connection config | Defect for deployment (hardcoded credentials, small pool) |
| Query patterns | Fine for single-record work; the explorer loads the whole ledger into memory (see [transactions-and-concurrency.md](#transactions-and-concurrency) §5) |

---

## lessons-learned

<sub>Source: `project-case-studies/agroledger\lessons-learned.md`</sub>

> Back to [case study](#).

## 1. What is genuinely strong

1. **The settlement payment path.** `SettlementsService.paySettlement` locks `Sale` then `Settlement`, re-reads under the lock, returns an already-paid settlement unchanged, and claims the transition with `updateMany where status = …`. The comment block above it (`settlements.service.ts` L329–347) reads as a checklist of the failure modes it addresses. This is the code to re-read when studying [04 → Transactions](../../curriculum/README.md) and [06 → Race conditions](../../curriculum/README.md).
2. **Lock order written down.** `common/lock-order.ts` names the order and lists every caller. The design is right even though the check is missing.
3. **Db constraint verification in migrations.** `20261125120000_settlement_backfill_payment_shapes` enforces the backfill shapes with a `SIGNAL` procedure. Data migrations get the same care as code.
4. **Pure rule modules.** `sale-status.ts`, `settlement-status.ts`, `money-flow-role.ts` are pure functions, each with a runnable check. Easy to read, easy to test.
5. **Rolled-back-transaction checks.** `sawit-flow.check.ts` creates fixtures inside a transaction it then rolls back, so the check could run against a real schema without leaving state. A reusable pattern.
6. **Secret handling.** AES-GCM at rest, redaction in responses, transport centralized in one class.

## 2. What is weak, and the shape of each weakness

| Weakness | Shape | Consequence |
|---|---|---|
| No authentication | Absent feature, schema-only | Every write endpoint is open |
| Rules enforced only in application code | Code rule vs. database rule (`Sale.status` is a free String) | The database accepts impossible states |
| Reads outside the transaction / lock that later matter | Read-then-act against a lock held elsewhere (cancel vs. owner pay, opening balance) | Interleavings produce states the design intended to forbid |
| Duplicated truth across endpoints | Two income calculations (explorer vs. reports) | The app tells two different stories about the same money |
| Derived values cached in columns | `outstandingAmount`, `settledAmount`, `ownerShareAmount` | Stale if any writer misses an update |
| Not enforced policy | SSRF policy split across two functions with different ranges | Allow/deny depends on which function is called |

Each one is a common backend pattern failure, not a unique bug: a rule living in only one layer, or two implementations of the same rule drifting apart.

## 3. What to study next, from this evidence

| Learning topic | Source evidence | Depth |
|---|---|---|
| [06 Concurrency → Race conditions](../../curriculum/README.md) | R1, R2 in [transactions](#transactions-and-concurrency) | Deep dive |
| [04 Database → Constraints](../../curriculum/README.md) and [Isolation levels](../../curriculum/README.md) | D1, `ReadCommitted` usage | Deep dive |
| [08 Security → Authentication / Authorization](../../curriculum/README.md) | §2 of [api-and-security](#api-and-security) | Core |
| [08 Security → SSRF](../../curriculum/README.md) | §4 of [api-and-security](#api-and-security) | Deep dive |
| [03 → Pagination](../../curriculum/README.md) | CSV cursor defect, §5 of [transactions](#transactions-and-concurrency) | Core |
| [09 → Hexagonal Architecture](../../curriculum/README.md) | `src/llm` vs `src/ai` boundary | Deep dive |

## 4. Experiments this project makes possible (not run)

Each of these is a `*.check.ts` in the same style the project already uses — inside a transaction that is rolled back, against a local database:

1. **Opening balance race.** Two concurrent `createOpeningBalance` calls; assert two rows exist. Proves R2.
2. **Cancel vs. owner pay.** Interleave `payOwnerSettlement` between the `cancellationBlocker` read and the `Sale FOR UPDATE` in `cancelSale`; assert a cancelled sale with `settledAmount > 0`. Proves R1.
3. **Cursor pagination.** Generate rows with identical `transactionDate` across a page boundary; export CSV; compare row count and IDs. Proves the CSV defect.
4. **Passthrough drift.** Rename a farm's `ownershipType` after sales; assert the explorer's historical income total changes. Proves R4.

These are recorded here as questions to answer, not as findings. Run them before writing them up as a benchmark or experiment record.

## 5. Honest summary

AgroLedger is a real application with real domain modeling, and the settlement path shows genuine transactional reasoning. It is not production-ready: it has no authentication, its security policy has holes, and several invariants exist only in code that can be bypassed by timing or by a client. The gaps are exactly the topics in [PROJECT-ENGINEERING-MATRIX.md](../../projects/README.md) that come out "Needs Improvement".

---

## transactions-and-concurrency

<sub>Source: `project-case-studies/agroledger\transactions-and-concurrency.md`</sub>

> Back to [case study](#). Traces the financial workflows from input to stored state. Evidence: `backend/src/sales/sales.service.ts`, `settlements/settlements.service.ts`, `owner-settlements/owner-settlements.service.ts`, `credit/credit.service.ts`, `money-transactions/money-transactions.service.ts`, `common/lock-order.ts`, read 2026-12-05.

## 1. The money model

Every movement of money is a `MoneyTransaction` row: `type` IN or OUT, a `category` (`HARVEST_SALE`, `OWNER_SETTLEMENT`, `SALE_CANCELLATION`, `OPENING_BALANCE`, expenses), an amount and an optional `farmId`. Worker deductions are not cash movements; they are `CreditTransaction` rows of type PAYMENT against the worker's `CreditAccount`. Cash position is the sum of `MoneyTransaction` rows (`MoneyTransactionsService.getCashPosition`).

Ownership: a farm is `OWN` or `RELATIVE`. For a RELATIVE farm, the gross `HARVEST_SALE` income is money belonging to the relative (it passes through), and only the commission is the user's. `flowRoleFor` (`financial-explorer/money-flow-role.ts`) marks `HARVEST_SALE` rows of RELATIVE farms `PASSTHROUGH` and `signedOwnCash` gives them zero cash effect.

## 2. Workflow A — Rubber (Karet) sale → worker settlement → owner payment

| Stage | Function | Transaction / lock | What can go wrong |
|---|---|---|---|
| Create draft sale | `SalesService.create` | **None** — farm read, then `sale.create`, both outside a transaction | Farm ownership can change between read and write; `Sale.ownershipType` is a snapshot of whatever `farm.ownershipType` was at that instant |
| Record workers and weighings | `RubberWorkersService.saveDraftWorkers` / `saveScannedWorkers` / `finalizeDraftWorkers` | `$transaction` | `RubberWorkersService.create` reads `this.prisma` inside the `$transaction` callback, so those reads do **not** participate in the transaction |
| Confirm sale | `SalesService.confirmSale` | `$transaction`; claim `updateMany where status=PENDING` | Gross income written at `transactionDate: new Date()` instead of the sale date. Karet requires `Σ worker weight = totalWeightKg` compared with `!==` on floating point |
| Compute and create settlement rows | `SettlementsService.confirmSettlement` / `confirmSaleSettlements` | `$transaction(ReadCommitted)`; locks `CreditAccount` rows `FOR UPDATE` | Duplicate prevention relies on reading existing rows (`existingSettlements.length`) rather than a unique claim. The `@@unique([saleId, workerId])` saves it at the database if the pre-check races |
| Pay one settlement | `SettlementsService.paySettlement` | `$transaction`; `Sale FOR UPDATE` then `Settlement FOR UPDATE`; claim `status → PAID_OUT` | Correct order and correct idempotency: an already-paid settlement is returned as-is |
| Pay all settlements of a sale | `SettlementsService.settleSale` | locks `Sale`, settlements ascending, then `CreditAccount` | Shares `settleOne`, which re-checks the dedup reference and recomputes outstanding from credit transactions |
| Pay an owner | `OwnerSettlementsService.payOwnerSettlement` | `OwnerSettlement FOR UPDATE` only | Does not lock the Sale; see the race in §4 |

The implementation is deliberate and well commented: the block at `settlements.service.ts` L329–347 states the guards in order, explains why `net = 0` writes no cash row (`SETTLED_BY_OFFSET`), and why a retry is safe. This is one of the strongest parts of the codebase and the clearest example of transactional thinking to learn from.

## 3. The lock order

`common/lock-order.ts` declares:

```text
Sale → Settlement → CreditAccount → OwnerSettlement
```

with a list of the current callers. This is the right shape: a fixed order plus a written list of who participates, so a new lock site can check itself against it.

**Problem:** the exported helper `respectsLockOrder` is **never imported**. The order is a comment, not a constraint. Nothing catches a new path that locks `CreditAccount` before `Settlement`. A small unit test that scans service source for `FOR UPDATE` statements and asserts the order would turn the comment into a check.

**Learning connection:** [06 → Deadlocks](../../curriculum/README.md).

## 4. Verified races and gaps

| # | Scenario | Evidence | Classification |
|---|---|---|---|
| R1 | **Owner payout vs. sale cancellation.** `cancelSale` reads owner settlements and calls `cancellationBlocker` (refuses if `settledAmount > 0`) **before** it takes any lock (L543–565), then locks `Sale` and `Settlement` (L572–581). `payOwnerSettlement` locks only `OwnerSettlement` (L103–105) and never the Sale or the Sale's settlement rows; `cancellationBlocker`'s stated guard is `settledAmount` on the OwnerSettlement row. A payout committing between the blocker read and the `Sale FOR UPDATE` claim therefore lands on a sale that is then cancelled, with no reversal path. The comment at L567–571 justifies the order on the assumption that "a payment locks in the same order" — the settlement payment does, but the owner payment does not. | `sales.service.ts` L543–589; `owner-settlements.service.ts` L92–170 | **Confirmed defect** (the interleaving is permitted by the read-then-lock sequence; a rolled-back-transaction check can demonstrate it) |
| R2 | **Duplicate opening balance.** `createOpeningBalance` does `findFirst` then `create` with no transaction and no unique constraint, so two concurrent calls both pass the check and both insert. | `money-transactions.service.ts` `createOpeningBalance` | **Confirmed defect** (single-process concurrency suffices) |
| R3 | **Partial writes in sale creation.** `SalesService.create` reads the farm and inserts the sale without a transaction, and accepts a client-supplied `status` (`createSaleDto.status ?? 'PENDING'`). A client can create a sale directly in `COMPLETED`. | `sales.service.ts` `create`, L96–125 | **Confirmed** (mass assignment) |
| R4 | **Historical reclassification.** `flowRoleFor` is fed `farmOwnershipType` taken from the live `Farm.ownershipType` (`financial-explorer.service.ts` select `row.farm?.ownershipType`), not the `Sale.ownershipType` snapshot. Renaming a farm from `OWN` to `RELATIVE` retroactively turns its past HARVEST_SALE income into passthrough. | `financial-explorer.service.ts` L65, L276, L386 | **Confirmed** (logic reading live relation) |
| R5 | **Two income figures.** `/reports/finance-summary` sums every `IN` row including RELATIVE HARVEST_SALE gross; the financial explorer excludes passthrough. The same ledger shows two different incomes depending on the endpoint. | `reports.service.ts` `getFinanceSummary` loop over `moneyTransaction.findMany`; compare `financial-explorer.calculator.ts` `summarize`/`signedOwnCash` | **Confirmed defect (inconsistency)** |
| R6 | **Read-Modify-Write on settlement rows** in `confirmSaleSettlements`: reads existing settlements, then creates. Protected only by the unique constraint. | `settlements.service.ts` `confirmSaleSettlements` | Needs improvement (the DB constraint is the real guard) |

## 5. Query-level performance risks

- `FinancialExplorerService.rowsUntil` loads **every** money row up to the end date into memory for summaries and category breakdowns (`financial-explorer.service.ts` L56).
- `getTransactions` runs an additional `findMany(where: {})` selecting all rows to map flow roles (L265–279).
- `streamTransactionsCsv` orders by `transactionDate DESC, id DESC` but paginates with `cursor: { id }` only. Prisma's cursor is a position in the keyset; with a composite order the cursor must match the composite sort, so rows that share a date can be skipped or repeated across pages.

| Finding | Classification |
|---|---|
| Full-ledger in-memory reads on every summary | Performance concern (grows linearly with history) |
| CSV cursor mixes keyset keys | **Confirmed defect** |

**Learning connection:** [04 → Pagination](../../curriculum/README.md) (cursor pagination) and [13 → Latency analysis](../../curriculum/README.md).

## 6. What this teaches

The settlement code shows good transaction design: a claim on state (`updateMany where status = …`), row locks in a documented order, and idempotent retry behavior. The gaps all share one shape: **a rule enforced in code that the database does not also enforce, or a read taken outside the transaction that later matters inside it.** R1, R2, R4 and R5 are all instances of that shape. The study path that follows from this file is [06 → Race conditions](../../curriculum/README.md), then a written experiment: reproduce R2 and R1 against a local database inside a rolled-back transaction, exactly as the existing `*.check.ts` scripts do.

---

## Bapas OKU Connect

Bapas OKU Connect was not covered by the pre-redesign case studies. Its audit is in [`audits/bapas-oku.md`](../../audits/bapas-oku.md).