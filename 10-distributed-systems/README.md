# Distributed Systems

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Once a system spans more than one machine, new failure modes appear: partial failure, partitions, clock skew, split brain. This domain covers the consistency models and coordination algorithms needed to explain real production failures, and the patterns used to build distributed systems that are *correct under those failures* — not merely working when everything is healthy.

**Language:** Go for coordination and consensus implementations per [language selection](../references/programming-language-selection.md). Algorithm study references classic papers.

## Prerequisites

[06 Concurrency and Parallelism](../06-concurrency-and-parallelism/README.md). [02 Computer Networking](../02-computer-networking/README.md). [04 Database Engineering](../04-database-engineering/README.md) (replication and durability).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Distributed system fundamentals (why distribution, network unreliability, timeouts, partial failure)
- [ ] **Core** — CAP theorem (what it actually says, what it does not say, PACELC)
- [ ] **Core** — Consistency models (linearizability, sequential, causal, eventual; what each guarantees at the API)
- [ ] **Core** — Network partitions (detecting them, behavior during them, the split-brain hazard)
- [ ] **Core** — Partial failures (timeouts as uncertainty, why "no reply" is not "did not happen")
- [ ] **Core** — Idempotency in distributed systems (safe retries across services)
- [ ] **Deep Dive** — Replication (single-leader, multi-leader, leaderless; replication lag and read-your-writes)
- [ ] **Deep Dive** — Leader election (terms, leases, fencing tokens, split-brain prevention)
- [ ] **Deep Dive** — Consensus algorithms (Raft in detail: log replication, safety, membership changes; Paxos at a conceptual level)
- [ ] **Deep Dive** — Distributed locking (leases, fencing tokens, why Redis locks must be careful)
- [ ] **Deep Dive** — Distributed transactions (two-phase commit and its coordinator failure)
- [ ] **Deep Dive** — Saga pattern (compensating transactions, orchestration vs choreography)
- [ ] **Deep Dive** — Clock synchronization (monotonic vs wall clocks, NTP, clock skew and why it breaks assumptions)
- [ ] **Core** — Fault tolerance (redundancy, quorum, degraded operation)
- [ ] **Deep Dive** — Failure detection (heartbeats, timeouts tuned to observed latency, false positives)
- [ ] **Core** — Eventual consistency (convergence, read repair, anti-entropy)
- [ ] **Deep Dive** — Distributed coordination (etcd/zookeeper-style coordination services, what they are good for)
- [ ] **Advanced Exploration** — Implementing Raft (build a small Raft cluster with leader election and log replication)

## Why This Domain Matters

Most production incidents in distributed systems come from assumptions that hold on one machine and stop holding on more than one. Understanding partial failure, timeouts, quorums, and clocks is what separates a system that survives a network blip from one that corrupts data.

## When Deeper Study Becomes Worthwhile

- Consensus: when implementing or operating a system that depends on agreement.
- Sagas and 2PC: when a transaction must span services.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Raft experiments follow [templates/technical-experiment.md](../templates/technical-experiment.md).

## Project Evidence

- All three are single-database applications. No evidence for replication, consensus or partial failure. [Gaps §C](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- The closest lesson is AgroLedger's partial-write and read-then-act problems — single-node versions of the same reasoning. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md).
