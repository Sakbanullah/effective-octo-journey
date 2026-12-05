# AgroLedger — Architecture

> Back to [case study](README.md). Evidence from `backend/src/` as inspected on 2026-12-05.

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

**Learning connection:** [09 Software Architecture → Hexagonal Architecture](../../09-software-architecture/README.md#topics), and [Dependency Injection](../../09-software-architecture/README.md#topics). This is a genuine ports-and-adapters example to study, and the `src/ai` boundary is a genuine example of where hexagonal architecture leaks back into a service.

## 4. Cross-cutting gaps

| Concern | Reality in AgroLedger | Where to study |
|---|---|---|
| Error handling | Services throw Nest `BadRequestException`/`NotFoundException`; there is no global exception filter, so the response shape is Nest's default and internal error detail can surface | [00 → Error handling](../../00-engineering-foundations/README.md) |
| Logging | No structured logging; `console.log` in `ai.service.ts`; a `Logger` in the guarded transport only | [13 → Structured logging](../../13-performance-and-observability/README.md#topics) |
| Shutdown | `bootstrap()` has no `.catch`; `enableShutdownHooks()` is not called | [11 → Graceful degradation](../../11-reliability-engineering/README.md#topics) |
| Health | `GET /health` runs `SELECT 1`; no readiness vs liveness distinction | [11 → Health checks](../../11-reliability-engineering/README.md#topics) |
| Config | `PrismaService` hardcodes host/user/password instead of reading `DATABASE_URL`; `main.ts` hardcodes the CORS origin and port | [00 → Configuration management](../../00-engineering-foundations/README.md) |

`bootstrap()` also ignores the promise it returns (`bootstrap();` without `await` or `.catch`), so a startup failure becomes an unhandled rejection instead of a clear crash.
