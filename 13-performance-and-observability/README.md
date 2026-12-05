# Performance and Observability Engineering

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 2 and deepened in Phase 4 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

A backend service cannot be operated without knowing what it is doing. This domain covers the three pillars of observability (logs, metrics, traces), the profiling tools that explain where CPU and memory go, and the benchmarking and load-testing discipline that makes performance claims mean something. The operating rule is: measure before optimizing, identify the bottleneck, change one thing, measure again.

**Language:** Instrumentation in Go with OpenTelemetry per [language selection](../references/programming-language-selection.md). Profiling with the runtime's own tools (`pprof`, `perf`).

## Prerequisites

[01 Programming Languages and Runtime Internals](../01-programming-languages-and-runtimes/README.md) for profiling. [06 Concurrency and Parallelism](../06-concurrency-and-parallelism/README.md). [12 Testing Engineering](../12-testing-engineering/README.md).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

### Observability

- [ ] **Core** — Structured logging (fields, levels, correlation IDs, what not to log; see [08 Security](../08-security-engineering/README.md) on secrets)
- [ ] **Core** — Metrics (counters, gauges, histograms; the four golden signals: latency, traffic, errors, saturation)
- [ ] **Core** — Distributed tracing (spans, context propagation, sampling; reading a trace of a request across services)
- [ ] **Core** — OpenTelemetry (the instrumentation standard, SDKs, exporters, collector)
- [ ] **Core** — Production diagnostics (using logs/metrics/traces together to answer "why is it slow?")

### Profiling

- [ ] **Core** — Profiling (what a profiler samples and why it is statistical)
- [ ] **Deep Dive** — CPU profiling (flame graphs, hottest functions, attribution limits)
- [ ] **Deep Dive** — Memory profiling (allocation profiles, heap profiles, in-use vs allocated)
- [ ] **Deep Dive** — Memory leaks (heap growth over time, long-lived references, goroutine leaks)

### Measurement

- [ ] **Core** — Benchmarking (Go benchmark harness; running more than once; reporting variance)
- [ ] **Deep Dive** — Load testing (closed vs open models, ramp-up, steady state, saturation)
- [ ] **Core** — Latency analysis (latency distribution, not just the average)
- [ ] **Core** — p50, p95, p99 (what percentiles hide, why the average lies, and p999 tails)
- [ ] **Core** — Throughput (requests per unit time under a stated latency target)
- [ ] **Core** — Bottleneck analysis (using profiles and metrics to find the limiting resource)
- [ ] **Core** — Resource utilization (CPU, memory, disk I/O, network, and the queue behind each)
- [ ] **Core** — Performance regression detection (benchmarks in CI, compared against a baseline)
- [ ] **Deep Dive** — Capacity planning (extrapolating from measured load to expected load)

## Why This Domain Matters

Without observability, failures are diagnosed by guessing, and performance is discussed in opinions. Profiles and traces convert questions about production behavior into evidence. This domain also makes every other domain's claims checkable.

## When Deeper Study Becomes Worthwhile

- Distributed tracing: as soon as more than one service participates in a request.
- Profiling: the moment a performance improvement is desired.
- Capacity planning: before the first traffic increase.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Every profiling session or load test that informs a decision is recorded as a benchmark report using [templates/benchmark-report.md](../templates/benchmark-report.md) — never as a number without its environment and method.

## Project Evidence

- **No project has metrics or tracing.** This is the clearest cross-project gap ([Gaps §C](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md)).
- AgroLedger's `rowsUntil` loads the whole ledger into memory; the CSV cursor is a confirmed pagination defect. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md) §5 — a good first benchmark target.

- Gawe has request-id passthrough and error logging but no metrics or tracing; it is also the only project that bounds a whole run with a global deadline. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §6.
