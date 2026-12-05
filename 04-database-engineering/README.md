# Database Engineering

> Part of the [Backend Engineering Lab](../README.md). Phase 1 (practical) and Phase 3 (internals and engines) in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Most backend systems exist to move and protect data. This domain covers schema design, constraints, indexing, query planning, transactions, isolation levels, and the internals of two production databases (PostgreSQL and MySQL/InnoDB) well enough to reason about a slow query, a lock contention problem, or a data integrity question.

The priority is practical database engineering, transaction correctness, data integrity, query performance, and failure handling — not special-casing database theory before it is needed.

**Language:** SQL is the subject. A mini SQL engine / key-value store implementation is written in Go or Rust per [language selection](../references/programming-language-selection.md); PostgreSQL and InnoDB internals are read in C and C++.

## Prerequisites

[00 Engineering Foundations](../00-engineering-foundations/README.md). [02 Networking](../02-computer-networking/README.md) for the client-server path. [03 HTTP and API Engineering](../03-http-and-api-engineering/README.md) for integration in services.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

### Relational Fundamentals

- [ ] **Core** — Relational model and relational algebra (relations, set operations, joins as algebra)
- [ ] **Core** — SQL (SELECT, JOIN, subqueries, aggregates, window functions, CTEs)
- [ ] **Core** — Database normalization (1NF–3NF, BCNF, and denormalization when read performance justifies it)
- [ ] **Core** — Database schema design (keys, foreign keys, data types, naming conventions)
- [ ] **Core** — Constraints (NOT NULL, UNIQUE, CHECK, FK; using the database as the integrity guarantee)
- [ ] **Core** — Indexing (B-tree, composite indexes, covering indexes, index selectivity, the write cost of indexes)
- [ ] **Core** — Query planning and optimization (the planner, cost estimates, statistics)
- [ ] **Core** — Execution plans (`EXPLAIN ANALYZE`, reading plans, identifying scans and sort costs)

### Transactions and Concurrency

- [ ] **Core** — Transactions and ACID (what each guarantee means in practice)
- [ ] **Core** — Isolation levels (read uncommitted, read committed, repeatable read, serializable; phantom reads, lost updates)
- [ ] **Deep Dive** — MVCC (snapshot isolation, versions, visibility, bloat)
- [ ] **Deep Dive** — Locking and concurrency (row locks, table locks, lock modes, `FOR UPDATE`)
- [ ] **Deep Dive** — Deadlocks (detection, prevention, ordering, retry strategy)

### Storage and Engines

- [ ] **Deep Dive** — B-Tree and B+Tree concepts (node layout, fan-out, splits, merges)
- [ ] **Deep Dive** — Write-ahead logging (WAL, durability, checkpoints, recovery)
- [ ] **Deep Dive** — Buffer pools (page cache, eviction, hit rate, the cost of a cache miss)
- [ ] **Deep Dive** — Storage engines (row vs columnar, LSM vs B-tree, heap vs index-organized)
- [ ] **Advanced Exploration** — Implementing a storage engine (build a small page-based key-value store with WAL)

### Operations

- [ ] **Core** — Connection pooling (pool sizing, exhaustion symptoms, statement timeouts)
- [ ] **Core** — Backup and recovery (logical vs physical, PITR, testing recovery)
- [ ] **Deep Dive** — Replication (streaming replication, logical replication, read replicas)
- [ ] **Deep Dive** — Partitioning (range, hash, list; when partitioning actually helps)
- [ ] **Deep Dive** — PostgreSQL architecture and internals (process model, shared buffers, WAL, vacuum, autovacuum)
- [ ] **Deep Dive** — MySQL and InnoDB architecture and internals (InnoDB buffer pool, redo/undo logs, clustered index, locking)

## Why This Domain Matters

Incorrect transaction usage causes data corruption that is hard to detect and expensive to fix. Incorrect indexing choices cause production slowdowns that look like mystery latency. The database is the part of the backend most likely to lose or corrupt a user's data, and the part whose behavior is least visible from application code.

## When Deeper Study Becomes Worthwhile

- MVCC and isolation: as soon as concurrent writes to the same rows can happen.
- Storage engines: when throughput and latency of the database are the bottleneck.
- Engine implementation: after the relational and indexing fundamentals are solid and a project requires it.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Benchmark comparisons follow [templates/benchmark-report.md](../templates/benchmark-report.md).

## Project Evidence

- Constraints: TryoutSim enforces CHECKs, append-only triggers and transition guards in migration SQL. [Database/API](../project-case-studies/tryoutsim/database-and-api.md) §2.
- Transactions / locking: AgroLedger's settlement path locks Sale → Settlement → CreditAccount with status claims. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md).
- Isolation levels: AgroLedger uses `ReadCommitted` everywhere; whether that suffices is unproven. [Gaps §D](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- Schema design: AgroLedger's free-string statuses vs TryoutSim's DB-enforced enums. [Gaps §B](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- Prisma relations with no `onDelete` vs migration-only FK actions: Raccoon Coffee. [Database](../project-case-studies/raccoon-coffee/database-and-content.md).

- Connection handling without an ORM: Gawe opens one PyMySQL connection per request in middleware, rolls back on exception, closes in `finally`, and never lets fetch workers touch it. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §2.
- Migrations that abort startup: Gawe runs numbered SQL migrations in `lifespan` and refuses to serve on failure. [Gawe data](../project-case-studies/gawe/security-and-data.md) §3.
