# Benchmark Report: <Comparison / System Under Test>

> **Date:** YYYY-MM-DD · **Author:** Sakbanullah · **Related domain(s):** · **Status:** Planned / Running / Complete

## 1. Research Question

One specific question, with the decision it informs.

## 2. Why It Matters

What changes depending on the answer.

## 3. Variables

| Kind | Description |
|---|---|
| Compared (independent) | e.g. implementation A vs B |
| Measured (dependent) | e.g. p50, p99 latency, throughput, CPU, memory |
| Constant (controlled) | e.g. workload mix, payload size, connection count, concurrency level |

## 4. Acceptance Criteria

Set before running. What result would make each option "good enough" for the decision.

## 5. Environment

| Item | Value |
|---|---|
| CPU, cores, memory | |
| OS and kernel | |
| Runtime / language version | |
| Compiler / build mode (release vs debug) | |
| Dependency versions | |
| Database / broker / proxy versions | |
| Load generator and its version | |

## 6. Methodology

- Workload description (mix of operations, payload sizes, distribution).
- Load model (closed loop vs open loop).
- Warm-up procedure.
- Duration and repetitions.
- How samples are collected per run (raw counts, percentiles).
- Isolation (dedicated machine, no other processes, disabling turbo where relevant).

## 7. Reproduction Commands

```sh
# exact commands used, including build flags
```

## 8. Results

Summary table (mean, p50, p95, p99, throughput, resource use):

| Option | Run | Throughput | p50 | p95 | p99 | CPU | Memory |
|---|---|---|---|---|---|---|---|
| | 1 | | | | | | |
| | 2 | | | | | | |
| | 3 | | | | | | |

Record where the raw per-run output is stored.

## 9. Observations

What the results show, factually.

## 10. Limitations and Sources of Measurement Error

- Did the benchmark itself become the bottleneck?
- Is variance explained or unexplained?
- Are the implementations idiomatic for their language, or adapted?
- Was there a fair warm-up?
- Does the workload represent the intended use?

## 11. Conclusion

A conclusion the numbers support, plus the conditions under which each option is appropriate.

## 12. Trade-offs Beyond the Numbers

Maintainability, operational cost, ecosystem, and implementation effort — as relevant to the decision.

## 13. References

Comparable published benchmarks, official documentation, or prior reports, with notes on their scope.
