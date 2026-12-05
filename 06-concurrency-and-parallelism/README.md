# Concurrency and Parallelism

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

A backend service is, by definition, handling many things at once. This domain covers the primitives (mutexes, semaphores, atomics, worker pools), the failure modes (race conditions, deadlocks, resource exhaustion, inconsistent state), and the ways to test concurrency rather than hope for it.

**Language:** Go (`goroutine`, `sync`, `channel`, race detector) and Rust (`Mutex`, `Arc`, `Send`/`Sync`, `tokio`) per [language selection](../references/programming-language-selection.md). The contrast between the two is itself instructive.

## Prerequisites

[01 Programming Languages and Runtime Internals](../01-programming-languages-and-runtimes/README.md), specifically the concurrency models topic. [00 Engineering Foundations](../00-engineering-foundations/README.md).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Concurrency versus parallelism (interleaving vs simultaneous execution)
- [ ] **Core** — Race conditions (data races, TOCTOU, lost updates; the Go race detector as evidence)
- [ ] **Core** — Mutexes (locking granularity, lock ordering, the cost of contention)
- [ ] **Core** — Synchronization (condition variables, wait groups, errgroup)
- [ ] **Core** — Atomic operations (compare-and-swap, atomics vs locks)
- [ ] **Core** — Worker pools (bounded concurrency, queue design, shutdown)
- [ ] **Core** — Thread pools (why unbounded thread creation fails, pool sizing)
- [ ] **Core** — Async I/O (non-blocking I/O, the event loop, how a blocking call breaks it)
- [ ] **Core** — Backpressure (bounded queues, rejecting work, load shedding)
- [ ] **Deep Dive** — Deadlocks (detection, lock ordering, timeouts)
- [ ] **Deep Dive** — Resource contention (lock contention profiling, false sharing, cache-line effects — only to the depth the problem requires)
- [ ] **Deep Dive** — Semaphores (counting semaphores, limiting concurrent access to a resource)
- [ ] **Deep Dive** — Concurrent data access (shared mutable state, immutability, copy-on-write, sharded maps)
- [ ] **Core** — Concurrency testing (race detector, stress tests, deterministic scheduling, chaos under load)

## Why This Domain Matters

Concurrency bugs are the hardest category to find. They pass unit tests, pass review, and fail in production under specific timing. The goal of this domain is to reason about interleavings correctly, design for bounded concurrency, and build the tooling to catch the bugs before production does.

## When Deeper Study Becomes Worthwhile

- Lock-free programming: almost never needed unless profiling shows lock contention dominating.
- Deterministic concurrency testing: when a race is intermittent and hard to reproduce.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Each concurrency experiment records the run command and number of iterations so a result can be reproduced.

## Project Evidence

- Race conditions: AgroLedger duplicate opening balance; owner payment vs. sale cancellation. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md) §4.
- Deadlocks: AgroLedger documents a lock order but never checks it — a ready-made study of why ordering must be enforced, not commented. [AgroLedger tx](../project-case-studies/agroledger/transactions-and-concurrency.md) §3.
- Concurrent state transitions: TryoutSim writes a score before claiming the session status. [Exam workflow](../project-case-studies/tryoutsim/exam-workflow.md).
- TryoutSim already has a concurrency test suite (`backend/test/exam-config-concurrency.test.js`) to read.

- Thread pools: Gawe fans out discovery fetches to a `ThreadPoolExecutor` with a global deadline; `shutdown(wait=False, cancel_futures=True)` leaves blocked workers running. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §4.
- Third read-then-act race: Gawe's task retry claims status without a row lock. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §2.
