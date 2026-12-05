# Reliability Engineering

> Part of the [Backend Engineering Lab](../README.md). Phase 3 and Phase 4 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Reliability is a property of the system under failure, not of the system when healthy. This domain covers the mechanisms that keep a backend serving under partial failure (timeouts, retries, breakers, bulkheads), the measurement of reliability (SLIs, SLOs, error budgets), and the practices that turn incidents into learning.

**Language:** Mechanisms implemented in Go per [language selection](../references/programming-language-selection.md); chaos and failure-injection scripts in shell or Go.

## Prerequisites

[06 Concurrency and Parallelism](../06-concurrency-and-parallelism/README.md). [03 HTTP and API Engineering](../03-http-and-api-engineering/README.md). [13 Performance and Observability](../13-performance-and-observability/README.md) (for measurement).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Reliability fundamentals (availability, reliability vs durability, redundancy)
- [ ] **Core** — Failure modes (crash, hang, slow, partial, corrupt; how each is detected)
- [ ] **Core** — Timeouts (connect vs read vs overall; deadlines propagated across services)
- [ ] **Core** — Retries (which failures are retryable, retry storms, budget limits)
- [x] **Core** — Exponential backoff (backoff with jitter; the cost of synchronized retries) — **Revisiting → Implemented in Gawe** (`2204058`). See [retry-backoff-and-jitter.md](retry-backoff-and-jitter.md) and the [experiment](../experiments/retry-backoff-jitter/README.md).
- [ ] **Core** — Circuit breakers (open/half-open/closed, what state is tracked)
- [ ] **Core** — Bulkheads (isolating resource pools so one dependency does not starve everything)
- [ ] **Core** — Health checks (what a health check proves and what it does not)
- [ ] **Core** — Readiness and liveness (difference; liveness failures cause restarts; readiness failures get traffic removed)
- [ ] **Core** — Graceful degradation (serving reduced functionality under stress)
- [ ] **Core** — SLI, SLO, and SLA (measuring from the user's perspective, agreeing on the target)
- [ ] **Core** — Error budgets (what the budget permits, and when to stop shipping features)
- [ ] **Deep Dive** — Fault tolerance (redundancy, failover, quorums)
- [ ] **Deep Dive** — Redundancy (active-active, active-passive, the cost of each)
- [ ] **Deep Dive** — Disaster recovery (RTO/RPO, backups in a separate failure domain)
- [ ] **Deep Dive** — Backup strategies (full, incremental, verification that the backup restores)
- [ ] **Deep Dive** — Recovery testing (actually restoring; backup tests that never restore prove nothing)
- [ ] **Deep Dive** — Incident response (roles, communication, timelines, blameless framing)
- [ ] **Deep Dive** — Postmortem analysis (root cause vs contributing factors, action items with owners)
- [ ] **Deep Dive** — Resilience testing (chaos experiments, failure injection, game days)

## Why This Domain Matters

Backend engineering is largely the management of failure. A working system is the easy case. This domain is about what happens on the bad day, and how to know it will behave as intended before that day arrives.

## When Deeper Study Becomes Worthwhile

- SLOs and error budgets: before setting up production alerting.
- Failure injection: once a service has a documented dependency map.
- Recovery testing: before declaring any backup strategy "done".

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Incident analyses live under the relevant project directory and are documented even when the experiment failed.

## Project Evidence

- Health checks: AgroLedger `GET /health` runs `SELECT 1`; no readiness/liveness split. [Architecture](../project-case-studies/agroledger/architecture.md) §4.
- Graceful shutdown: Raccoon Coffee's `ShutdownService` vs AgroLedger's absent shutdown hooks. [Matrix](../project-case-studies/PROJECT-ENGINEERING-MATRIX.md).
- Retries and backoff: Gawe fixed in `2204058` (exponential backoff + full jitter; [topic page](retry-backoff-and-jitter.md), [experiment](../experiments/retry-backoff-jitter/README.md)). AgroLedger's `withRetry` retry-contract mismatch is **fixed in `abd602b`** (read `httpStatus`, not the inherited `status = 400`; [experiment](../experiments/retry-contract-mismatch-agroledger/README.md)). Both are classification/scheduling fixes; neither has a permanent regression test yet.
- Startup failure handling: Raccoon Coffee fails fast; AgroLedger's `bootstrap()` is not awaited. [AgroLedger architecture](../project-case-studies/agroledger/architecture.md) §4.

- Crash recovery: Gawe heartbeats background tasks and reaps stale ones at startup. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §2.
- Retry jitter: Gawe retries with `sleep(0.2 * attempts)` and no jitter. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §6.
