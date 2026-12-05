# Caching Systems

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Caching is the main way to buy read performance, and the main source of stale, contradictory, and hard-to-reproduce data bugs. This domain covers cache placement in the request path, consistency models, eviction, stampedes, and Redis as a production system — including its internal model.

**Language:** Redis client work in Go per [language selection](../references/programming-language-selection.md). Redis internals are read in C.

## Prerequisites

[04 Database Engineering](../04-database-engineering/README.md) (the thing being cached). [06 Concurrency and Parallelism](../06-concurrency-and-parallelism/README.md) (concurrent invalidation and stampedes).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Cache fundamentals (hit rate, working set, locality, the read path)
- [ ] **Core** — Cache-aside (read-through the application, populate on miss, invalidate on write)
- [ ] **Core** — TTL (time-to-live, expiry jitter, what TTL does not fix)
- [ ] **Core** — Cache invalidation (invalidate on write, versioned keys, the limits of invalidation)
- [ ] **Core** — Cache consistency (stale reads, the window between write and invalidate)
- [ ] **Deep Dive** — Read-through (the cache loads from the source of truth)
- [ ] **Deep Dive** — Write-through (write to cache and source together)
- [ ] **Deep Dive** — Write-behind (write to cache, flush later; the data-loss window)
- [ ] **Core** — Eviction policies (LRU, LFU, TTL-based; the cost of a wrong policy)
- [ ] **Core** — LRU and LFU (implement both; understand why eviction order affects hit rate)
- [ ] **Deep Dive** — Cache stampede (thundering herd, single-flight loading, stale-while-revalidate, adding jitter)
- [ ] **Deep Dive** — Distributed caching (sharding, consistent hashing, replication)
- [ ] **Core** — Redis fundamentals (data types, commands, persistence, expiry, transactions, pub/sub)
- [ ] **Deep Dive** — Redis internals (single-threaded event loop, memory model, data structure encodings, RDB/AOF, fork-based snapshots)
- [ ] **Deep Dive** — Cache monitoring (hit/miss ratio, memory usage, evictions, latency)
- [ ] **Deep Dive** — Cache performance testing (load tests with cold and warm caches)

## Why This Domain Matters

Caching changes correctness, not just speed. Most "the data is wrong sometimes" incidents are caching bugs, and most "the cache is not helping" situations are actually cold-cache or working-set problems.

## When Deeper Study Becomes Worthwhile

- Consistency: when a cached value drives a financial or correctness-critical decision.
- Stampede protection: when a popular key expires under high load.
- Redis internals: when memory use or latency of the cache itself becomes a problem.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md).

## Project Evidence

- No project has a caching strategy; Raccoon Coffee sets no `no-store` on admin responses, TryoutSim sets no `Cache-Control` at all. [Gaps §B](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- AgroLedger's financial explorer reloads the whole ledger per summary — the classic case where a cache would tempt a consistency bug. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md) §5.
