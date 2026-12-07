# Database Engineering

> Part of the [curriculum](../README.md) · 15 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Most backend systems exist to move and protect data. This domain covers schema design, constraints, indexing, transactions, isolation, locking and migrations well enough to reason about a slow query, a lost update, or a data-integrity bug — the failures already visible in my projects (AGRO-01, AGRO-02, TS-01). **Backup & Recovery is Core** because an engineer who operates a database must be able to restore it; it is Phase 5 because you cannot design a backup policy without a production model to protect.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Dat-001 | Relational Database Fundamentals | Core | 1 | Relational schemas in all five. | Implemented |
| Dat-002 | Database Schema Design | Core | 1 | Three repos show the same weakness: a status column the app writes without a database constraint. | Needs Improvement |
| Dat-003 | Database Normalization & Denormalization | Supporting | 1 | Snapshot/duplication decisions exist (Sale ownership snapshot; TryoutSim frozen snapshot) but no design document states the normal-form trade-off; not verified as deliberate. | Used but Not Verified |
| Dat-004 | SQL Fundamentals & Advanced Queries | Core | 1 | Parameterised SQL everywhere; Gawe writes raw SQL without an ORM; AgroLedger and TryoutSim use Prisma query builders plus raw `$queryRaw`. | Implemented |
| Dat-005 | Indexing & Execution Plans | Core | 1 | Indexes are declared (Workable: composite uniques, reconciliationStatus) but no execution plan was ever captured in any repo (`EXPLAIN` not found in source). | Partially Implemented |
| Dat-006 | Query Optimization | Core | 1 | Aggregation in JS instead of SQL exists (AGRO-09); no measured query-optimisation work. | Used but Not Verified |
| Dat-007 | ACID & Transaction Management | Core | 1 | Every repo uses transactions somewhere; TryoutSim writes the score outside one (TS-01), and AgroLedger/Raccoon/Bapas each have one path where a rule is enforced outside the transaction. | Needs Improvement |
| Dat-008 | Transaction Isolation Levels | Core | 2 | Every repo relies on the database's default isolation; no repo sets an isolation level explicitly or tests a phantom/lost-update case. | Used but Not Verified |
| Dat-009 | Locking & Concurrency Control | Core | 2 | Row locks and advisory locks are used; the lock order is documented but unenforced (AGRO-08), and Gawe's lock lifetime outlives its connection (GAWE-02). | Partially Implemented |
| Dat-010 | Race Conditions & Deadlocks | Core | 2 | Three verified read-then-act races, one documented-but-unenforced ordering rule, no deadlock retry except the working tree. | Needs Improvement |
| Dat-011 | Data Integrity & Constraints | Core | 1 | TryoutSim is the positive example (CHECK, triggers, ENABLE ALWAYS). | Needs Improvement |
| Dat-012 | Connection Pooling | Core | 1 | Two pool models: a hard-coded Nest/Prisma pool of 5 (AgroLedger) and one connection per request with autocommit (Gawe); neither is configured from the environment. | Partially Implemented |
| Dat-013 | Database Migrations | Core | 1 | Four repos have versioned migrations. | Implemented |
| Dat-014 | Pagination Strategies | Core | 1 | Gawe and Raccoon have cursor/offset pagination; TryoutSim's question list is unpaginated. | Partially Implemented |
| Dat-015 | Database Backup & Recovery | Core | 5 | Documented backup/restore procedures in TryoutSim and Raccoon Coffee; no automated backup job in any of the five. | Partially Implemented |

**Tier mix:** Core 14 · Supporting 1 · Advanced 0.
**Phase mix:** Phase 1: 11 · Phase 2: 3 · Phase 5: 1.
**Evidence mix:** Implemented: 3 · Needs Improvement: 4 · Partially Implemented: 5 · Used but Not Verified: 3.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **Phase 0** (shell, Git) only. Feeds **02-backend** (a service needs a correct data model), **07-reliability** (transactions and locking), **08-performance** (query cost).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `04-database-engineering/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 1 (practical) and Phase 3 (internals and engines) in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Most backend systems exist to move and protect data. This domain covers schema design, constraints, indexing, query planning, transactions, isolation levels, and the internals of two production databases (PostgreSQL and MySQL/InnoDB) well enough to reason about a slow query, a lock contention problem, or a data integrity question.

The priority is practical database engineering, transaction correctness, data integrity, query performance, and failure handling — not special-casing database theory before it is needed.

**Language:** SQL is the subject. A mini SQL engine / key-value store implementation is written in Go or Rust per [language selection](../../references/programming-language-selection.md); PostgreSQL and InnoDB internals are read in C and C++.

## Prerequisites

[00 Engineering Foundations](../../foundations/README.md). [02 Networking](../../curriculum/README.md) for the client-server path. [03 HTTP and API Engineering](../../curriculum/README.md) for integration in services.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Incorrect transaction usage causes data corruption that is hard to detect and expensive to fix. Incorrect indexing choices cause production slowdowns that look like mystery latency. The database is the part of the backend most likely to lose or corrupt a user's data, and the part whose behavior is least visible from application code.

## When Deeper Study Becomes Worthwhile

- MVCC and isolation: as soon as concurrent writes to the same rows can happen.
- Storage engines: when throughput and latency of the database are the bottleneck.
- Engine implementation: after the relational and indexing fundamentals are solid and a project requires it.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Benchmark comparisons follow [templates/benchmark-report.md](../../templates/benchmark-report.md).

## Project Evidence

- Constraints: TryoutSim enforces CHECKs, append-only triggers and transition guards in migration SQL. [Database/API](../../projects/case-studies/tryoutsim.md) §2.
- Transactions / locking: AgroLedger's settlement path locks Sale → Settlement → CreditAccount with status claims. [Transactions](../../projects/case-studies/agroledger.md).
- Isolation levels: AgroLedger uses `ReadCommitted` everywhere; whether that suffices is unproven. [Gaps §D](../../progress.md).
- Schema design: AgroLedger's free-string statuses vs TryoutSim's DB-enforced enums. [Gaps §B](../../progress.md).
- Prisma relations with no `onDelete` vs migration-only FK actions: Raccoon Coffee. [Database](../../projects/case-studies/raccoon-coffee.md).

- Connection handling without an ORM: Gawe opens one PyMySQL connection per request in middleware, rolls back on exception, closes in `finally`, and never lets fetch workers touch it. [Gawe backend](../../projects/case-studies/gawe.md) §2.
- Migrations that abort startup: Gawe runs numbered SQL migrations in `lifespan` and refuses to serve on failure. [Gawe data](../../projects/case-studies/gawe.md) §3.

