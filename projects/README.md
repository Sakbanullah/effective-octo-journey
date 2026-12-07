# Projects — case studies and the experience matrix

> Five audited repositories. Case studies: [AgroLedger](case-studies/agroledger.md), [TryoutSim](case-studies/tryoutsim.md), [Raccoon Coffee](case-studies/raccoon-coffee.md), [Gawe](case-studies/gawe.md), [Bapas OKU](case-studies/bapas-oku.md)
> Repositories are read-only; evidence cites pinned commits (see `projects/reference-repos.md`).

## Case-study index

Engineering case studies of the software I have already built, analysed from source and connected to the learning domains of this repository. Each study separates **what the code does** from **what I understand about it** and records the second only as learning status.

These are not portfolio pages. Every finding cites a file and a symbol, and the weaknesses are part of the record.

| Project | Main engineering focus | Status |
|---|---|---|
| [AgroLedger](case-studies/agroledger.md) | Financial workflows, transactional integrity, lock ordering, database constraints | Inspected · clean tree |
| [TryoutSim](case-studies/tryoutsim.md) | Exam workflow state machine, frozen-snapshot scoring, database guards, API layer | Inspected · ~30 files uncommitted |
| [Raccoon Coffee](case-studies/raccoon-coffee.md) | Authentication and revocation, CSRF, upload validation, content management | Inspected · 1 untracked file |
| [Gawe](case-studies/gawe.md) | Python/FastAPI runtime, session-bound CSRF, SSRF guard, crash recovery, consent-gated LLM | Inspected · 1 untracked file |

Cross-project:

| Document | Purpose |
|---|---|
| [PROJECT-ENGINEERING-MATRIX.md](#old-side-by-side-matrix-2026-12-05-four-projects) | Side-by-side comparison with evidence links |
| [ENGINEERING-KNOWLEDGE-GAPS.md](../progress.md) | What is demonstrated, what needs improvement, what is missing, what needs deeper study |

## Key to every label

Taken verbatim from the source analysis and used consistently in all documents:

| Label | Meaning | Does it imply learning status? |
|---|---|---|
| **Verified implementation** | The implementation exists and was inspected; it does what it claims | No |
| **Verified weakness** | The implementation exists, and a concrete weakness was identified | No |
| **Potential vulnerability** | A security weakness that follows from the code | No |
| **Not implemented** | No implementation found in the inspected scope | No |
| **Unknown** | Insufficient evidence to decide | No |
| **Not inspected** | Outside the analysis scope | No |

Learning status (Not Started / In Progress / Revisiting / Validated) is defined in [README §8](./progress.md) and applies only to the learning progress, not to what a project implements.

## The key distinction: implemented ≠ understood

| Project | Implemented | Learning status |
|---|---|---|
| AgroLedger | Financial flows, transactions and locks (through Prisma) | **Not Started** — identified as a good source for Revisiting once study begins |
| TryoutSim | Frozen-snapshot scoring, database guards | **Not Started** |
| Raccoon Coffee | Authentication, revocation, upload validation | **Not Started** |
| Gawe | Session-bound CSRF, SSRF guard, FastAPI request model, crash recovery | **Not Started** |

A feature implemented in a project is practical evidence. It is not proof of mastery — see [ENGINEERING-KNOWLEDGE-GAPS.md](../progress.md) for the distinction and why none of these topics is marked Validated.

## Method

1. Read the source, not the READMEs. Documentation claims were treated as hypotheses.
2. Cite file paths and symbols for every finding.
3. Label each finding by what was actually established.
4. Link to a learning domain and a learning topic for every finding that teaches something.
5. State the limitations of the inspection (static only, not run, uncommitted code).
6. Never modify the projects.

---

## Old side-by-side matrix (2026-12-05, four projects)

# Project Engineering Matrix

Consolidated comparison of the four inspected projects, 2026-12-05. Every cell cites the evidence document that supports it. Labels mean exactly what they mean in [project-case-studies/README.md](README.md) — they describe **what the code does**, not how good the project is overall.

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
| **Language** | TypeScript ([agroledger/README](case-studies/agroledger.md)) | JavaScript ESM + JSDoc ([tryoutsim/README](case-studies/tryoutsim.md)) | TypeScript ([raccoon-coffee/README](case-studies/raccoon-coffee.md)) | **Python 3.11** ([gawe/README](case-studies/gawe.md)) |
| **Runtime** | Node.js, NestJS 12 | Node.js, no framework (`node:http`) | Node.js, NestJS 10 | Python, FastAPI + Uvicorn (sync handlers, threadpool) |
| **Backend framework** | V — Nest modules + DI | V — hand-written router | V — Nest modules + DI | V — FastAPI routers + Pydantic |
| **Database** | MariaDB/MySQL via Prisma 7 + adapter | PostgreSQL 18 via Prisma 7 + adapter | MySQL via Prisma 6 | MySQL via **PyMySQL, no ORM** + SQL migrations |
| **Database design** | NI — free-string statuses, no CHECK, no dedup key ([db](case-studies/agroledger.md) D1–D7) | V — CHECKs, append-only triggers, transition guards ([db](case-studies/tryoutsim.md) §2) | V — UUIDs, enums, read-path indexes ([db](case-studies/raccoon-coffee.md)) | V — SQL constraints, unique active-version, schema versioning ([data](case-studies/gawe.md) §3); ON DELETE U |
| **Transactions** | V in settlement/cancel paths; N in `create`/opening balance ([tx](case-studies/agroledger.md) §4) | V for `saveAnswer`; NI for submit ordering ([workflow](case-studies/tryoutsim.md)) | V where needed; moderation has no transition rule | NI — explicit `with connection:` only at 5 sites; task claim has no row lock ([be](case-studies/gawe.md) §2) |
| **Concurrency** | NI — documented lock order not enforced; two verified races ([tx](case-studies/agroledger.md) R1–R2) | V — advisory locks on generation; concurrency tests; submit partial-state risk | V — idempotent counters; UUIDs avoid IDOR | NI — threadpool fan-out; no jitter; abandoned workers ([be](case-studies/gawe.md) §4) |
| **API engineering** | NI — nest defaults, no global filter, no docs ([api](case-studies/agroledger.md) §1) | V — error registry, envelope, unknown-field rejection; no cache headers ([api](case-studies/tryoutsim.md) §3) | V — global validation, filter, prefix ([security](case-studies/raccoon-coffee.md) §5) | V — one error contract, Pydantic `extra=forbid`; 500 handler double-invoked (NI) ([be](case-studies/gawe.md) §1) |
| **Authentication** | N — none ([api](case-studies/agroledger.md) §2) | N — deliberate, ADR-009, loopback-only ([doc](case-studies/tryoutsim.md) §5) | V — JWT + tokenVersion revocation ([security](case-studies/raccoon-coffee.md) §1) | V — local session minted per `GET /session`; loopback enforced in config ([data](case-studies/gawe.md) S1) |
| **Authorization** | N | N (single local user, by design) | V — guarded admin routes, UUID IDs | N — single local user, by design |
| **CSRF** | N | N (no cookies; loopback) | V — double-submit + SameSite; logout exempt (NI) | **V — token bound to server session + Origin + Sec-Fetch-Site** ([data](case-studies/gawe.md) §1) |
| **Input validation** | V — class-validator + whitelist; **but** client sets `Sale.status` (NI) | V — declarative body parser, unknown fields rejected | V — global pipe, whitelist | V — Pydantic v2, `extra=forbid`, bounded fields |
| **File uploads** | NI — declared MIME only ([api](case-studies/agroledger.md) §6) | N/A — no uploads in this path | V — magic bytes, server-derived name, cleanup ([security](case-studies/raccoon-coffee.md) §4) | U — not inspected |
| **SSRF** | NI — incomplete private-range policy, no auth ([api](case-studies/agroledger.md) §4) | V — outbound to configured provider base URLs, OS credential store | N/A | **V — ipaddress-based private/loopback/reserved block, DNS, redirects re-validated** ([data](case-studies/gawe.md) §1) |
| **Secrets** | V for LLM keys (AES-GCM); NI — DB creds hardcoded | V — OS credential store via seam ([api](case-studies/tryoutsim.md) §4) | V — fail-fast JWT secret policy ([security](case-studies/raccoon-coffee.md) §6) | V — `keyring` OS store; extension token hashed at rest ([data](case-studies/gawe.md) §1) |
| **Architecture** | NI — service classes large; hexagonal only in `src/llm` ([arch](case-studies/agroledger.md)) | NI — modular but shared router; snapshot design good | V — modules + shared upload config | V — layered `api/`/`services/`/`db/`/`security/`/`llm/` ([be](case-studies/gawe.md)) |
| **Testing** | NI — 0 `*.spec.ts` in `src`; checks in `tempoary/` outside the build ([lessons](case-studies/agroledger.md)) | V — 27 test files incl. concurrency and DB-backed; tree uncommitted | V — security e2e + isolated checks; guard not integration-tested; tests git-ignored | **V — ~45 pytest modules, one per mechanism** ([be](case-studies/gawe.md) §7) |
| **Reliability** | N — no logging, no shutdown hooks; LLM retry fixed in `abd602b` but no timeout/breaker ([arch](case-studies/agroledger.md) §4) | NI — start checks, single-instance lock, no retry / breaker | V — grace shutdown, `trust proxy` guard ([security](case-studies/raccoon-coffee.md) §5) | V — crash recovery, fatal migration, LLM retries (linear, no jitter) ([be](case-studies/gawe.md) §6) |
| **Observability** | N — no metrics/tracing; `console.log` | N — no metrics/tracing | N — no metrics/tracing | NI — logging + error logging + request ids; no metrics/tracing |
| **Infrastructure** | NI — hardcoded port/origin/DB credentials | NI — local-first, loopback, no container | V — helmet, loopback, Nginx expected, graceful shutdown | V — loopback enforced in config, SPA served by API, no container |

## Reading the matrix

- **Gawe now leads on**: CSRF binding, SSRF policy, loopback enforcement, test breadth, and it is the first Python/FastAPI evidence.
- **Strongest individual implementations**: Gawe's CSRF + SSRF + crash recovery; TryoutSim's database integrity and snapshot scoring; Raccoon Coffee's auth/upload security; AgroLedger's settlement transaction design.
- **Weakest shared dimension**: observability. None of the three has metrics or tracing, and all rely on `console`/default logging. This is the clearest cross-project gap.
- **Repeated weakness pattern**: a rule implemented in only one layer — a free-string status where a DB CHECK would be cheap (AgroLedger), a time limit checked in autosave but not submit (TryoutSim), pending images served by a route that does not check status (Raccoon Coffee). See [ENGINEERING-KNOWLEDGE-GAPS.md](../progress.md).
- **Concurrency is advertised more than proven**: AgroLedger documents lock ordering but does not enforce it; TryoutSim splits submit across two writes; Gawe's task claim has no row lock. All three are candidates for the first experiments.

## Evidence documents

- [AgroLedger](case-studies/agroledger.md) · [architecture](case-studies/agroledger.md) · [database](case-studies/agroledger.md) · [transactions](case-studies/agroledger.md) · [api](case-studies/agroledger.md)
- [TryoutSim](case-studies/tryoutsim.md) · [workflow](case-studies/tryoutsim.md) · [database/api](case-studies/tryoutsim.md)
- [Raccoon Coffee](case-studies/raccoon-coffee.md) · [security](case-studies/raccoon-coffee.md) · [database](case-studies/raccoon-coffee.md)
- [Gawe](case-studies/gawe.md) · [backend](case-studies/gawe.md) · [security/data](case-studies/gawe.md)


---

# Experience Matrix — implementation evidence across five repositories

Compiled 2026-12-07 from source at the pinned SHAs below. This replaces `project-case-studies/PROJECT-ENGINEERING-MATRIX.md` (four repos, now stale: Gawe's retry claim, TryoutSim file/test counts, and the missing Bapas column are wrong there).

| Repo | Branch | SHA | Stack | Locally dirty (ignored) |
|---|---|---|---|---|
| AgroLedger | master | `abd602b` | NestJS 12, Prisma 7, MariaDB | 5 tracked files |
| TryoutSim | main | `c304fce` | Node `http` (no framework), Prisma 7, PostgreSQL 18 | 32 tracked files |
| Raccoon Coffee | master | `fd61b11` | NestJS 10, Prisma 6, MySQL, Next 13.5 | clean |
| Gawe | main | `247b380` | Python 3.11 FastAPI, PyMySQL, SQL migrations | clean |
| Bapas OKU Connect | main | `25b2be4` | Express 4, mysql2, React/Vite | clean |

Labels: **V** verified in source · **NI** implemented with a named weakness · **N** not found · **U** not inspected.

## By learning topic

| Topic | AgroLedger | TryoutSim | Raccoon Coffee | Gawe | Bapas OKU | Finding to learn from |
|---|---|---|---|---|---|---|
| Transactions & boundaries | V settlement/cancel | **NI** submit (TS-01) | V | NI — `with connection:` at few sites (GAWE-02) | V `/terima` | TS-01 |
| Race conditions / locking | **NI** lock order (AGRO-08), opening balance (AGRO-02) | V advisory locks | V idempotent counters | NI lock lifetime (GAWE-02) | N | AGRO-02 |
| Constraints & data integrity | **NI** free-string status (AGRO-01) | V CHECK + triggers | V generated column | V unique active-version | NI ENUM drift (BAPAS-08), mapping (BAPAS-10) | BAPAS-08 |
| Migrations | V with backfill | V 5 migrations | V 5 migrations | V versioned runner | **NI** DDL in handlers (BAPAS-09) | BAPAS-09 |
| Indexing | V sensible | V | V read-path | V | U | — |
| Pagination | U | **NI** unpaginated `/questions` (TS-04) | V pagination DTO | V cursor | U | TS-04 |
| HTTP lifecycle / API design | NI Nest defaults (AGRO-07) | V hand-written router, error registry | V envelope, global filter | V one error contract | NI (BAPAS-04) | AGRO-07 |
| Validation | **NI** client sets status (AGRO-01) | V unknown-field rejection | V whitelist | V `extra=forbid` | **NI** (BAPAS-12, BAPAS-08) | AGRO-01 |
| Authentication | **N** (AGRO-05) | N deliberate (loopback) | V JWT + revocation | V local session | **NI** fallback secrets (BAPAS-01) | BAPAS-01 |
| Authorization / RBAC | N | N | V admin guard | N single user | **NI** no role on 2 routers (BAPAS-07) | BAPAS-07 |
| CSRF | N | N/A | V double-submit, SameSite | **V** header=cookie=session + Origin + Sec-Fetch-Site | N/A | GAWE-07 |
| JWT / session security | N | N/A | V `tokenVersion`, fail-fast secret | NI unbounded dict (GAWE-01) | **NI** fallback + plaintext refresh (BAPAS-01/03) | BAPAS-03 |
| SSRF | **NI** classifier gaps (AGRO-03), good pinning/redirect refusal | N/A | N/A | **V** `ipaddress` + DNS + redirects | N/A | AGRO-03 |
| File upload | NI declared MIME only | N/A | **V** magic bytes + truncation + server name | U | **NI** none (BAPAS-12) | BAPAS-12 |
| Secrets | V AES-GCM; **NI** DB creds (AGRO-06) | V OS keyring | V fail-fast policy | V keyring + hashed ext token | **NI** git history (BAPAS-02) | BAPAS-02 |
| CORS | NI hardcoded | — | V | V strict regex | **NI** reflect (BAPAS-05) | BAPAS-05 |
| Error handling | NI no filter | V registry | V filter | V contract (GAWE-06 unverified) | **NI** raw `err.message` | BAPAS-05 |
| Retries / backoff | NI fixed delays (AGRO-13) | V provider retries (unbounded Retry-After, TS-06) | — | **V** full jitter + Retry-After floor | N | — |
| Idempotency | V `paySettlement` | V upsert autosave | V counters | NI claim (GAWE-02) | N | — |
| Graceful shutdown | **N** (AGRO-11) | U | V `ShutdownService` | V lifespan + scheduler stop | N | — |
| Background jobs | — | V generation jobs | V staging reaper | V heartbeat + reap | N | — |
| Logging / observability | **N** (AGRO-11) | N | N | NI structured + request ids | **NI** console only | — |
| Metrics / tracing | N | N | N | N | N | cross-project gap |
| Health checks | V | V start checks | V | V | N | — |
| Testing | **NI** no spec (AGRO-10) | V 27+ DB-backed | **NI** untracked (RC-01) | **V** ~44 modules | **N** (BAPAS-11) | RC-01 |
| Architecture | NI large services | NI shared router | V modules | V layers | NI route/model | — |
| Domain modeling | NI string statuses (AGRO-01) | V state guards | NI blind write (RC-02) | V typed errors | NI | RC-02 |
| Performance | NI whole-range sums (AGRO-09) | U | U | V caps/limits | U | AGRO-09 |
| Config | **NI** hardcoded (AGRO-06/07/12) | NI loopback default (TS-06) | V fail-fast | V validators | NI env-driven only | AGRO-06 |
| CI/CD | N | N | N | N | N | cross-project gap |

## Cross-project patterns (teach these, not the files)
1. **The rule enforced in only one layer.** AGRO-01 (app accepts a status the DB does not constrain), BAPAS-08 (three schema definitions disagree), RC-02 (a status written with no transition guard). → Topic: data integrity; exercise: reproduce two concurrent/contrived writes and add the constraint.
2. **The guard that exists but is never called.** AGRO-08 (`respectsLockOrder`), RC-01 (tests exist, never run). → Topic: testing and enforcement; exercise: make the checker throw and watch the suite go red.
3. **The retry that retries the wrong thing / the right thing badly.** AGRO-13 (fixed delays), BAPAS-06 (no limit). → Topic: backoff & jitter.
4. **The safety net that isn't shipped.** RC-01, AGRO-10, BAPAS-11. None of the three commits the tests it ran. → Topic: CI.
5. **The secret that assumes the environment behaves.** BAPAS-01 (fallback), BAPAS-02 (history), AGRO-06 (creds in source). → Topic: secrets management.

## What the evidence does **not** support
- No benchmark or timings were measured in any repository during this audit. The only measured numbers in the repo are the retry-jitter comparison recorded earlier in `11-reliability-engineering/retry-backoff-and-jitter.md` (keep, cite).
- No production traffic, deployment, or incident exists for any of the five. "Implemented" never means "ran under load."
