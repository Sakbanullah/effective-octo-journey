# Performance & Scalability

> Part of the [curriculum](../README.md) · 14 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Measuring and improving latency and throughput, and knowing when to cache, queue or scale. **Redis is Supporting** — a specific technology chosen when a concrete caching need exists, not a competency in itself; it is Phase 5 with the other caching topics, because caching decisions follow measurement, not precede it.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Per-001 | Performance Fundamentals | Core | 5 | One measurement exists (retry bucketing) in this repo; no repo has profiling. | Used but Not Verified |
| Per-002 | Profiling | Core | 5 | No profiler or flamegraph in any repo. | Not Found |
| Per-003 | Bottleneck Identification | Core | 5 | No bottleneck was measured; AGRO-09/TS-04 are suspected only. | Not Found |
| Per-004 | Database Performance | Core | 5 | Fetch-all-then-sum in JS; no plan capture. | Needs Improvement |
| Per-005 | N+1 Query Problem | Core | 1 | Prisma `include` patterns can cause N+1; none was measured. | Partially Implemented |
| Per-006 | Caching Fundamentals | Core | 5 | No application cache (Redis or in-memory) found in any repo; only HTTP cache headers. | Not Found |
| Per-007 | Redis | Supporting | 5 | No Redis client or usage in any of the five (searched `redis` in the file index of all five at their pinned SHAs). | Not Found |
| Per-008 | Cache Invalidation | Core | 5 | No cache to invalidate; Raccoon sets `no-store` on admin data. | Not Found |
| Per-009 | Asynchronous Processing | Core | 2 | Threaded scheduler (Gawe) and long-running job generation (TryoutSim). | Implemented |
| Per-010 | Message Queues | Supporting | 5 | In-process scheduling only (Gawe), no broker. | Not Found |
| Per-011 | Load Testing | Supporting | 5 | No load test. | Not Found |
| Per-012 | Stress Testing | Supporting | 5 | No stress test. | Not Found |
| Per-013 | Vertical & Horizontal Scaling | Supporting | 5 | No scaling exercised; the apps are single-process. | Not Found |
| Per-014 | Benchmarking | Supporting | 5 | Only one measured benchmark exists in this learning repository (retry jitter); none in the five audited repositories. | Not Found |
| Per-015 | Latency Percentiles & Saturation | Core | 5 | No percentile measurement in any of the five; only the retry experiment measures bucketing. | Not Found |

**Tier mix:** Core 9 · Supporting 6 · Advanced 0.
**Phase mix:** Phase 1: 1 · Phase 2: 1 · Phase 5: 13.
**Evidence mix:** Implemented: 1 · Needs Improvement: 1 · Not Found: 11 · Partially Implemented: 1 · Used but Not Verified: 1.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **01** (database cost) and **02**. Feeds **09-production** (monitoring) and **10-system-design** (capacity).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `05-caching-systems/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Caching is the main way to buy read performance, and the main source of stale, contradictory, and hard-to-reproduce data bugs. This domain covers cache placement in the request path, consistency models, eviction, stampedes, and Redis as a production system — including its internal model.

**Language:** Redis client work in Go per [language selection](../../references/programming-language-selection.md). Redis internals are read in C.

## Prerequisites

[04 Database Engineering](../../curriculum/README.md) (the thing being cached). [06 Concurrency and Parallelism](../../curriculum/README.md) (concurrent invalidation and stampedes).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Caching changes correctness, not just speed. Most "the data is wrong sometimes" incidents are caching bugs, and most "the cache is not helping" situations are actually cold-cache or working-set problems.

## When Deeper Study Becomes Worthwhile

- Consistency: when a cached value drives a financial or correctness-critical decision.
- Stampede protection: when a popular key expires under high load.
- Redis internals: when memory use or latency of the cache itself becomes a problem.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md).

## Project Evidence

- No project has a caching strategy; Raccoon Coffee sets no `no-store` on admin responses, TryoutSim sets no `Cache-Control` at all. [Gaps §B](../../progress.md).
- AgroLedger's financial explorer reloads the whole ledger per summary — the classic case where a cache would tempt a consistency bug. [Transactions](../../projects/case-studies/agroledger.md) §5.

### From `13-performance-and-observability/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 2 and deepened in Phase 4 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

A backend service cannot be operated without knowing what it is doing. This domain covers the three pillars of observability (logs, metrics, traces), the profiling tools that explain where CPU and memory go, and the benchmarking and load-testing discipline that makes performance claims mean something. The operating rule is: measure before optimizing, identify the bottleneck, change one thing, measure again.

**Language:** Instrumentation in Go with OpenTelemetry per [language selection](../../references/programming-language-selection.md). Profiling with the runtime's own tools (`pprof`, `perf`).

## Prerequisites

[01 Programming Languages and Runtime Internals](../../curriculum/README.md) for profiling. [06 Concurrency and Parallelism](../../curriculum/README.md). [12 Testing Engineering](../../curriculum/README.md).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Without observability, failures are diagnosed by guessing, and performance is discussed in opinions. Profiles and traces convert questions about production behavior into evidence. This domain also makes every other domain's claims checkable.

## When Deeper Study Becomes Worthwhile

- Distributed tracing: as soon as more than one service participates in a request.
- Profiling: the moment a performance improvement is desired.
- Capacity planning: before the first traffic increase.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Every profiling session or load test that informs a decision is recorded as a benchmark report using [templates/benchmark-report.md](../../templates/benchmark-report.md) — never as a number without its environment and method.

## Project Evidence

- **No project has metrics or tracing.** This is the clearest cross-project gap ([Gaps §C](../../progress.md)).
- AgroLedger's `rowsUntil` loads the whole ledger into memory; the CSV cursor is a confirmed pagination defect. [Transactions](../../projects/case-studies/agroledger.md) §5 — a good first benchmark target.

- Gawe has request-id passthrough and error logging but no metrics or tracing; it is also the only project that bounds a whole run with a global deadline. [Gawe backend](../../projects/case-studies/gawe.md) §6.

