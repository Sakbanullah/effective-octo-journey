# Benchmarks

Benchmarks are experiments whose purpose is to produce a measurement used for an engineering decision. Because a benchmark number without its conditions is meaningless, every benchmark in this directory records its environment, versions, methodology, and raw results.

## When to benchmark

Only when there is a decision to make. "Is approach A faster than approach B for this workload?" is a benchmark. "Is language X better?" is not — it is too broad and cannot be answered honestly by one measurement.

## Structure

```text
benchmarks/<benchmark-name>/
├── README.md       # report from templates/benchmark-report.md
├── scripts/        # the harness
└── results/        # recorded outputs (summaries committed; large raw data gitignored)
```

## Rules

- Establish the question and the acceptance criteria before running anything.
- Record the environment: OS, CPU, memory, runtime version, compiler version, dependency versions.
- Hold everything except the variable constant.
- Warm up before measuring, and measure more than once.
- Report the distribution, not just the mean.
- Never invent results. A failed run is recorded as a failed run.
- State the limitations and plausible sources of measurement error.
- Conclusions must be supported by the numbers present in the report.

Use [templates/benchmark-report.md](../templates/benchmark-report.md).

Cross-domain benchmarking methodology also applies to the experiments in [../experiments](../evidence/experiments/README.md).
