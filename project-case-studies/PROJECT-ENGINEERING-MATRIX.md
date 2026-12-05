# Project Engineering Matrix

Consolidated comparison of the four inspected projects, 2026-12-05. Every cell cites the evidence document that supports it. Labels mean exactly what they mean in [project-case-studies/README.md](README.md#labels) — they describe **what the code does**, not how good the project is overall.

Quick legend: **V** Verified · **NI** Needs Improvement · **N** Not Implemented · **U** Unknown / Not inspected

## Legend

| Label | Meaning |
|---|---|
| **Verified** | The implementation exists and was inspected; it does what it claims. |
| **Needs Improvement** | Implemented, but with a weakness, missing safeguard, or design limitation identified. |
| **Not Implemented** | No implementation found in the inspected scope (or deliberately absent, as noted). |
| **Unknown** | Insufficient evidence to decide. |

No scoring is applied. A count of "Verified" cells would reward breadth, not quality, and the projects differ in scope. The numeric-looking totals are omitted on purpose.

## Matrix

| Dimension | AgroLedger | TryoutSim | Raccoon Coffee | Gawe |
|---|---|---|---|---|
| **Language** | TypeScript ([agroledger/README](agroledger/README.md)) | JavaScript ESM + JSDoc ([tryoutsim/README](tryoutsim/README.md)) | TypeScript ([raccoon-coffee/README](raccoon-coffee/README.md)) | **Python 3.11** ([gawe/README](gawe/README.md)) |
| **Runtime** | Node.js, NestJS 12 | Node.js, no framework (`node:http`) | Node.js, NestJS 10 | Python, FastAPI + Uvicorn (sync handlers, threadpool) |
| **Backend framework** | V — Nest modules + DI | V — hand-written router | V — Nest modules + DI | V — FastAPI routers + Pydantic |
| **Database** | MariaDB/MySQL via Prisma 7 + adapter | PostgreSQL 18 via Prisma 7 + adapter | MySQL via Prisma 6 | MySQL via **PyMySQL, no ORM** + SQL migrations |
| **Database design** | NI — free-string statuses, no CHECK, no dedup key ([db](agroledger/database-engineering.md) D1–D7) | V — CHECKs, append-only triggers, transition guards ([db](tryoutsim/database-and-api.md) §2) | V — UUIDs, enums, read-path indexes ([db](raccoon-coffee/database-and-content.md)) | V — SQL constraints, unique active-version, schema versioning ([data](gawe/security-and-data.md) §3); ON DELETE U |
| **Transactions** | V in settlement/cancel paths; N in `create`/opening balance ([tx](agroledger/transactions-and-concurrency.md) §4) | V for `saveAnswer`; NI for submit ordering ([workflow](tryoutsim/exam-workflow.md)) | V where needed; moderation has no transition rule | NI — explicit `with connection:` only at 5 sites; task claim has no row lock ([be](gawe/backend-engineering.md) §2) |
| **Concurrency** | NI — documented lock order not enforced; two verified races ([tx](agroledger/transactions-and-concurrency.md) R1–R2) | V — advisory locks on generation; concurrency tests; submit partial-state risk | V — idempotent counters; UUIDs avoid IDOR | NI — threadpool fan-out; no jitter; abandoned workers ([be](gawe/backend-engineering.md) §4) |
| **API engineering** | NI — nest defaults, no global filter, no docs ([api](agroledger/api-and-security.md) §1) | V — error registry, envelope, unknown-field rejection; no cache headers ([api](tryoutsim/database-and-api.md) §3) | V — global validation, filter, prefix ([security](raccoon-coffee/security-review.md) §5) | V — one error contract, Pydantic `extra=forbid`; 500 handler double-invoked (NI) ([be](gawe/backend-engineering.md) §1) |
| **Authentication** | N — none ([api](agroledger/api-and-security.md) §2) | N — deliberate, ADR-009, loopback-only ([doc](tryoutsim/README.md) §5) | V — JWT + tokenVersion revocation ([security](raccoon-coffee/security-review.md) §1) | V — local session minted per `GET /session`; loopback enforced in config ([data](gawe/security-and-data.md) S1) |
| **Authorization** | N | N (single local user, by design) | V — guarded admin routes, UUID IDs | N — single local user, by design |
| **CSRF** | N | N (no cookies; loopback) | V — double-submit + SameSite; logout exempt (NI) | **V — token bound to server session + Origin + Sec-Fetch-Site** ([data](gawe/security-and-data.md) §1) |
| **Input validation** | V — class-validator + whitelist; **but** client sets `Sale.status` (NI) | V — declarative body parser, unknown fields rejected | V — global pipe, whitelist | V — Pydantic v2, `extra=forbid`, bounded fields |
| **File uploads** | NI — declared MIME only ([api](agroledger/api-and-security.md) §6) | N/A — no uploads in this path | V — magic bytes, server-derived name, cleanup ([security](raccoon-coffee/security-review.md) §4) | U — not inspected |
| **SSRF** | NI — incomplete private-range policy, no auth ([api](agroledger/api-and-security.md) §4) | V — outbound to configured provider base URLs, OS credential store | N/A | **V — ipaddress-based private/loopback/reserved block, DNS, redirects re-validated** ([data](gawe/security-and-data.md) §1) |
| **Secrets** | V for LLM keys (AES-GCM); NI — DB creds hardcoded | V — OS credential store via seam ([api](tryoutsim/database-and-api.md) §4) | V — fail-fast JWT secret policy ([security](raccoon-coffee/security-review.md) §6) | V — `keyring` OS store; extension token hashed at rest ([data](gawe/security-and-data.md) §1) |
| **Architecture** | NI — service classes large; hexagonal only in `src/llm` ([arch](agroledger/architecture.md)) | NI — modular but shared router; snapshot design good | V — modules + shared upload config | V — layered `api/`/`services/`/`db/`/`security/`/`llm/` ([be](gawe/backend-engineering.md)) |
| **Testing** | NI — 0 `*.spec.ts` in `src`; checks in `tempoary/` outside the build ([lessons](agroledger/lessons-learned.md)) | V — 27 test files incl. concurrency and DB-backed; tree uncommitted | V — security e2e + isolated checks; guard not integration-tested; tests git-ignored | **V — ~45 pytest modules, one per mechanism** ([be](gawe/backend-engineering.md) §7) |
| **Reliability** | N — no logging, no shutdown hooks; LLM retry fixed in `abd602b` but no timeout/breaker ([arch](agroledger/architecture.md) §4) | NI — start checks, single-instance lock, no retry / breaker | V — grace shutdown, `trust proxy` guard ([security](raccoon-coffee/security-review.md) §5) | V — crash recovery, fatal migration, LLM retries (linear, no jitter) ([be](gawe/backend-engineering.md) §6) |
| **Observability** | N — no metrics/tracing; `console.log` | N — no metrics/tracing | N — no metrics/tracing | NI — logging + error logging + request ids; no metrics/tracing |
| **Infrastructure** | NI — hardcoded port/origin/DB credentials | NI — local-first, loopback, no container | V — helmet, loopback, Nginx expected, graceful shutdown | V — loopback enforced in config, SPA served by API, no container |

## Reading the matrix

- **Gawe now leads on**: CSRF binding, SSRF policy, loopback enforcement, test breadth, and it is the first Python/FastAPI evidence.
- **Strongest individual implementations**: Gawe's CSRF + SSRF + crash recovery; TryoutSim's database integrity and snapshot scoring; Raccoon Coffee's auth/upload security; AgroLedger's settlement transaction design.
- **Weakest shared dimension**: observability. None of the three has metrics or tracing, and all rely on `console`/default logging. This is the clearest cross-project gap.
- **Repeated weakness pattern**: a rule implemented in only one layer — a free-string status where a DB CHECK would be cheap (AgroLedger), a time limit checked in autosave but not submit (TryoutSim), pending images served by a route that does not check status (Raccoon Coffee). See [ENGINEERING-KNOWLEDGE-GAPS.md](ENGINEERING-KNOWLEDGE-GAPS.md).
- **Concurrency is advertised more than proven**: AgroLedger documents lock ordering but does not enforce it; TryoutSim splits submit across two writes; Gawe's task claim has no row lock. All three are candidates for the first experiments.

## Evidence documents

- [AgroLedger](agroledger/README.md) · [architecture](agroledger/architecture.md) · [database](agroledger/database-engineering.md) · [transactions](agroledger/transactions-and-concurrency.md) · [api](agroledger/api-and-security.md)
- [TryoutSim](tryoutsim/README.md) · [workflow](tryoutsim/exam-workflow.md) · [database/api](tryoutsim/database-and-api.md)
- [Raccoon Coffee](raccoon-coffee/README.md) · [security](raccoon-coffee/security-review.md) · [database](raccoon-coffee/database-and-content.md)
- [Gawe](gawe/README.md) · [backend](gawe/backend-engineering.md) · [security/data](gawe/security-and-data.md)
