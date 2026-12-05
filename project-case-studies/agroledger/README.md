# AgroLedger — Engineering Case Study

> Part of the [Backend Engineering Lab](../README.md) · Source: `D:\agroledger` (local checkout, branch `master`, clean) · GitHub: <https://github.com/Sakbanullah/agroledger>
> Inspected: 2026-12-05. Analysis is read-only; no files in the project were changed.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary |
| [architecture.md](architecture.md) | Module boundaries, the LLM hexagonal module, layering |
| [database-engineering.md](database-engineering.md) | Schema, constraints, migrations, integrity findings |
| [transactions-and-concurrency.md](transactions-and-concurrency.md) | Financial workflows traced end-to-end, lock order, races |
| [api-and-security.md](api-and-security.md) | HTTP layer, validation, auth gap, SSRF |
| [lessons-learned.md](lessons-learned.md) | What is strong, what is weak, linked learning topics |

**Update 2026-12-05:** the retry-contract defect noted at §5 is **fixed** in AgroLedger commit `abd602b` (`withRetry` now reads `httpStatus`, not the inherited `status = 400`). Full record: [Experiment — Retry contract mismatch](../../experiments/retry-contract-mismatch-agroledger/README.md).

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

Controller → service → Prisma. Sixteen domain modules plus a Prisma module and a hexagonal LLM module. Domain rules that must be pure (sale status transitions, settlement status, money-flow role, base-URL rules) are extracted into small pure modules and unit-checked. Financial writes are executed inside `$transaction(ReadCommitted)` blocks with explicit row locks (`SELECT … FOR UPDATE`) and a documented global lock order (`src/common/lock-order.ts`). Details in [architecture.md](architecture.md).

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
- Related learning domains: [04 Database Engineering](../../04-database-engineering/README.md), [06 Concurrency and Parallelism](../../06-concurrency-and-parallelism/README.md), [08 Security Engineering](../../08-security-engineering/README.md), [09 Software Architecture](../../09-software-architecture/README.md), [11 Reliability Engineering](../../11-reliability-engineering/README.md), [12 Testing Engineering](../../12-testing-engineering/README.md)
- Consolidated views: [Engineering matrix](../PROJECT-ENGINEERING-MATRIX.md), [Knowledge gaps](../ENGINEERING-KNOWLEDGE-GAPS.md)
