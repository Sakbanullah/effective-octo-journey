# Reliability Engineering

> Part of the [curriculum](../README.md) · 17 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

What makes a service stay correct when something fails: timeouts, retries, idempotency, job recovery, structured logging and metrics. Phase 2 because this is where my projects demonstrably break (TS-01, GAWE-02, AGRO-13), and because reliability depends on the transaction and request paths from Phase 1.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Rel-001 | Reliability Fundamentals | Core | 2 | Reliability work is scattered across repos. | Used but Not Verified |
| Rel-002 | Fault Tolerance | Supporting | 2 | No bulkhead/timeout-per-dependency beyond single timeouts. | Not Found |
| Rel-003 | Error Classification | Core | 1 | Gawe has a typed error contract; TryoutSim has an error registry. | Implemented |
| Rel-004 | Timeout Management | Core | 2 | AgroLedger sets `request.timeoutMs`; Gawe's fetchers cap timeout and size. | Implemented |
| Rel-005 | Retry Strategies | Core | 2 | Two retry implementations: one correct (jitter), one fixed-delay. | Needs Improvement |
| Rel-006 | Exponential Backoff & Jitter | Core | 2 | The reference implementation: full jitter + Retry-After floor. | Implemented |
| Rel-007 | Idempotency | Core | 2 | Unique-key idempotency in AgroLedger; upsert in TryoutSim. | Implemented |
| Rel-008 | Circuit Breaker | Core | 2 | No breaker in any repo (prior audit notes the absence in Gawe/AgroLedger). | Not Found |
| Rel-009 | Graceful Shutdown | Core | 2 | Raccoon and Gawe do it; AgroLedger doesn't. | Partially Implemented |
| Rel-010 | Graceful Degradation | Supporting | 2 | No degradation mode found. | Not Found |
| Rel-011 | Background Job Reliability | Core | 2 | Gawe has a task lifecycle with heartbeat and startup reaping; no other repo has a background-job lifecycle. | Implemented |
| Rel-012 | Transaction Recovery | Advanced | 2 | Gawe's task reaping recovers job state after a crash, not transactions; no two-phase or compensation evidence. | Not Found |
| Rel-013 | Failure Handling | Core | 2 | Handling exists; partial-state paths exist (TS-01). | Needs Improvement |
| Rel-014 | Structured Logging | Core | 2 | Only Gawe has a logging module; the other four use console/default logging. | Partially Implemented |
| Rel-015 | Metrics & Monitoring | Core | 2 | No metrics endpoint, exporter or client in any of the five. | Not Found |
| Rel-016 | Distributed Tracing | Supporting | 2 | —. | Not Found |
| Rel-017 | Incident Investigation | Supporting | 2 | —. | Not Found |
| Rel-018 | Bulkheads & Resource Isolation | Core | 2 | No bulkhead; Gawe's threadpool fan-out is the nearest concern (GAWE-02, GAWE-03). | Not Found |
| Rel-019 | SLI, SLO, SLA & Error Budgets | Core | 5 | No SLO definition in any of the five. | Not Found |

**Tier mix:** Core 14 · Supporting 4 · Advanced 1.
**Phase mix:** Phase 1: 1 · Phase 2: 17 · Phase 5: 1.
**Evidence mix:** Implemented: 5 · Needs Improvement: 2 · Not Found: 9 · Partially Implemented: 2 · Used but Not Verified: 1.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **01** (transactions) and **02** (request paths). Feeds **09-production** (incidents) and **10-system-design** (failure analysis).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `06-concurrency-and-parallelism/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

A backend service is, by definition, handling many things at once. This domain covers the primitives (mutexes, semaphores, atomics, worker pools), the failure modes (race conditions, deadlocks, resource exhaustion, inconsistent state), and the ways to test concurrency rather than hope for it.

**Language:** Go (`goroutine`, `sync`, `channel`, race detector) and Rust (`Mutex`, `Arc`, `Send`/`Sync`, `tokio`) per [language selection](../../references/programming-language-selection.md). The contrast between the two is itself instructive.

## Prerequisites

[01 Programming Languages and Runtime Internals](../../curriculum/README.md), specifically the concurrency models topic. [00 Engineering Foundations](../../foundations/README.md).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Concurrency bugs are the hardest category to find. They pass unit tests, pass review, and fail in production under specific timing. The goal of this domain is to reason about interleavings correctly, design for bounded concurrency, and build the tooling to catch the bugs before production does.

## When Deeper Study Becomes Worthwhile

- Lock-free programming: almost never needed unless profiling shows lock contention dominating.
- Deterministic concurrency testing: when a race is intermittent and hard to reproduce.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Each concurrency experiment records the run command and number of iterations so a result can be reproduced.

## Project Evidence

- Race conditions: AgroLedger duplicate opening balance; owner payment vs. sale cancellation. [Transactions](../../projects/case-studies/agroledger.md) §4.
- Deadlocks: AgroLedger documents a lock order but never checks it — a ready-made study of why ordering must be enforced, not commented. [AgroLedger tx](../../projects/case-studies/agroledger.md) §3.
- Concurrent state transitions: TryoutSim writes a score before claiming the session status. [Exam workflow](../../projects/case-studies/tryoutsim.md).
- TryoutSim already has a concurrency test suite (`backend/test/exam-config-concurrency.test.js`) to read.

- Thread pools: Gawe fans out discovery fetches to a `ThreadPoolExecutor` with a global deadline; `shutdown(wait=False, cancel_futures=True)` leaves blocked workers running. [Gawe backend](../../projects/case-studies/gawe.md) §4.
- Third read-then-act race: Gawe's task retry claims status without a row lock. [Gawe backend](../../projects/case-studies/gawe.md) §2.

