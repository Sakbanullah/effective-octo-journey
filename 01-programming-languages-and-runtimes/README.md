# Programming Languages and Runtime Internals

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend services are programs running on a runtime. The runtime determines how concurrency works, how memory is allocated and reclaimed, what pauses occur, and what the cost of the next abstraction is. This domain builds the model needed to explain behavior that the language's syntax does not show.

The **languages studied** are chosen per the [language selection research](../references/programming-language-selection.md): Go and Rust as the primary service and systems languages, with Python and TypeScript where the roadmap uses them, and C for reading real systems and database implementations.

## Prerequisites

[00 Engineering Foundations](../00-engineering-foundations/README.md). A Core-level familiarity with at least one of Go or Rust.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Compilation and interpretation (ahead-of-time, just-in-time, interpreters, and what changes at each level)
- [ ] **Core** — Runtime architecture (what the runtime does: startup, scheduling, GC, syscalls)
- [ ] **Core** — Stack and heap (allocation, escape analysis, stack growth, why stack allocation matters)
- [ ] **Deep Dive** — Memory allocation (allocators, size classes, fragmentation, the cost of an allocation)
- [ ] **Deep Dive** — Garbage collection (tri-color marking, concurrent collection, write barriers, pauses, GOGC; and the Rust model as a contrast)
- [ ] **Core** — Type systems (static and dynamic typing; structural vs nominal; generics; the cost of type erasure)
- [ ] **Deep Dive** — Error handling models (error values, exceptions, `Result`/`Option`, panics; what each makes cheap)
- [ ] **Deep Dive** — Concurrency models (OS threads, green threads, async/await, actors, CSP channels; what each prevents and hides)
- [ ] **Deep Dive** — Runtime scheduling (M:N scheduling, work stealing, the event loop, blocking vs non-blocking)
- [ ] **Deep Dive** — Asynchronous execution (futures, callbacks, the async runtime, the colored-function problem)
- [ ] **Core** — Event loops (what an event loop is and how a blocking call breaks it)
- [ ] **Deep Dive** — Runtime profiling (pprof, perf, `tokio-console`, allocation profiling)

## Why This Domain Matters

Most mysterious backend failures trace to the runtime: a GC pause showing up in p99, a buffer that grows because a goroutine never exits, a request blocked because an event loop was busy with a CPU-bound task, a thread pool exhausted by synchronous calls. Without a runtime model, these become folklore instead of explanations.

## When Deeper Study Becomes Worthwhile

- GC internals: when tail latency matters or heap growth is the observed symptom.
- Scheduler internals: when concurrency does not scale as expected.
- Profiling: as soon as the first performance measurement is taken; profiling and metrics belong together.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md).

## Project Evidence

- All three projects are Node.js services. None records event-loop behavior, GC or allocation measurements. [Gaps §C](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- Money computed in JavaScript `Number` in AgroLedger (`reports.calculator.ts`) is a concrete reason to study numeric representation. [AgroLedger db](../project-case-studies/agroledger/database-engineering.md) §6.

- **First Python runtime evidence: Gawe.** FastAPI sync `def` handlers on an AnyIO thread pool, a blocking PyMySQL driver, a `ThreadPoolExecutor` used only for network I/O (the GIL is irrelevant to it). This is the concrete case for the event loop, scheduler and thread-pool topics below. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §3.
