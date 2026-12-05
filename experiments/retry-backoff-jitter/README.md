# Experiment: Retry Backoff with Jitter (in Gawe)

> **Date:** 2026-12-05 · **Author:** Sakbanullah · **Related domain:** [11 Reliability](../../11-reliability-engineering/README.md) · **Status:** Concluded
> **Real-project source:** Gawe `backend/src/gawe/llm/` · **Implementation commit:** `2204058`; harness refinement `247b380` (gawe, `main`)

This experiment was run **inside Gawe**, not as a separate simulation. The learning repo records the method, evidence, and result.

## Question

Does Gawe's retry delay — linear, `0.2 × attempt`, no jitter — cause synchronised retries under concurrency, and does exponential + full jitter measurably reduce peak retry load **under the shipped configuration**?

## Why It Matters

The LLM client calls an external provider. A provider outage or 429 triggers retries. If all callers retry in lockstep, the retry wave may keep the provider down. If the effect is negligible under the current limit, changing the algorithm is a correctness decision, not a performance one, and should be described that way.

## Hypothesis

Stated before running: linear no-jitter synchronises (every caller that starts together retries at the same instant). Full jitter spreads retries so the busiest bucket carries far fewer than N events. An early run at 1 s resolution appeared to show no difference; a finer (50 ms) bucket — smaller than the 0.2 s retry window — reversed that and is the result reported.

## Variables

| Kind | Value |
|---|---|
| Compared | `linear` (0.2·a), `exp` (min(8, 0.2·2^(a−1))), `exp+jitter` (U[0, exp]) |
| Measured | peak retries per 1 s bucket, mean retries per bucket, total retry duration, max single delay |
| Controlled | base 0.2 s, cap 8 s, bucket 1 s, failures k∈{1,2,3}, caller starts uniform in [0, 1 s) |
| Varied | caller counts {10, 50, 100, 500}; seeds {1, 7, 42, 1234, 99999} |

## Environment

| Item | Value |
|---|---|
| Gawe source | `f3e8597` (baseline), `2204058` (implementation), `247b380` (harness) |
| Python | 3.11.8 (Gawe `.venv`) |
| OS | Windows 11 |
| Harness | `backend/tests/tools/retry_backoff_compare.py` (virtual clock, stdlib only) |
| Database | not used (none required) |

## Methodology

Each simulated caller has a retryable provider error `k` times then succeeds. Caller start times are drawn uniformly in the first bucket so callers are not artificially aligned. Delays come from the same `gawe.llm.backoff` functions used in production. Retry timestamps are bucketed into 1 s windows; the median across the 5 seeds is reported. `k = 2, 3` exceed today's `max_retries = 1` and are labelled **projections**.

## Reproduction

```sh
cd gawe/backend
.venv/Scripts/python -m tests.tools.retry_backoff_compare      # or: python tests/tools/retry_backoff_compare.py
.venv/Scripts/python -m pytest tests/test_llm_backoff.py tests/test_llm_retry_client.py
.venv/Scripts/python -m pytest -o python_files="test_*.py baseline_*.py" tests/baseline/baseline_llm_backoff_saved.py
```

## Results

**Shipped configuration (`max_retries = 1`, so `failures = 1`), bucket = 1 s:**

| strategy | callers | peak/bucket | mean/bucket | total dur |
|---|---|---|---|---|
| linear | 10 / 50 / 100 / 500 | 10 / 50 / 100 / 500 | same | 0.200 s |
| exp | 10 / 50 / 100 / 500 | 10 / 50 / 100 / 500 | same | 0.200 s |
| exp+jitter | 10 / 50 / 100 / 500 | 10 / 50 / 100 / 500 | same | 0.178–0.199 s |

At 1 s resolution all three look identical — the entire retry burst fits inside one bucket.

**Shipped configuration, bucket = 0.05 s (resolves the burst), callers = 500:**

| strategy | peak evts/50 ms bucket | mean evts/bucket | peak/mean |
|---|---|---|---|
| linear | 500 | 500 | 1.00 |
| exp | 500 | 500 | 1.00 |
| exp+jitter | **139** | 100 | 1.39 |

**This is the real result.** At 50 ms resolution, linear synchronises all 500 retries into a single bucket; full jitter splits them into 139 in the busiest bucket — a ~72% reduction in peak retry load **under the shipped configuration**. The earlier "no difference" reading was a bucket-resolution artifact: a 1 s bucket is larger than the whole retry window.

**Projection (`failures = 3`, beyond the shipped limit), bucket = 0.05 s, callers = 500:**

| strategy | peak/50 ms | mean | total dur | max delay |
|---|---|---|---|---|
| linear | 500 | 375 | 1.200 s | 0.60 s |
| exp | 500 | 500 | 1.400 s | 0.80 s |
| exp+jitter | 182 | 56 | 1.338 s | 0.80 s |

**Frozen pre-change baseline** (`tests/baseline/baseline_llm_backoff_saved.py`, 10 tests): delays `[0.2]` at `max_retries=1`, `[0.2, 0.4]` extrapolated, calls `max_retries+1`, eight callers retry at exactly `t=0.2 s`. This reproduces the old behaviour independently of the new code.

## Interpretation

Even under the shipped 1-retry limit, linear delay pushes every caller's retry to the same instant (peak 500 of 500 in the busiest 50 ms bucket), while full jitter spreads them (peak 139). The hazard is active, not latent: a provider recovering from a rate-limit would receive the whole retry wave at once. The change is justified by a measured reduction in peak retry load (~72% at 500 callers) **and** by the algorithm now matching what the docs promised ("backoff"), honouring `Retry-After`, and leaving attempt counts unchanged.

## Confirmed Finding

- Under `max_retries = 1`, at 50 ms resolution, full jitter reduces the busiest retry bucket from 500/500 (linear) to 139/500 events at 500 callers — a ~72% lower peak.
- The old formula is un-jittered and deterministic; every caller retries at the same instant (baseline test).
- At 1 s resolution the difference is invisible — the measurement window must be shorter than the retry window.

## Tentative Hypothesis

With `max_retries ≥ 3`, full jitter materially flattens the retry arrival rate versus linear. Supported only by the projection; would need a raised limit and a real provider to confirm.

## Failed Attempt

An early baseline test that invoked the real `LLMClient` failed once jitter was introduced (it observed jitter instead of the old sequence). The baseline was rewritten to reconstruct the old formula independently — that is the correct form for pre/post evidence.

## Limitations and Sources of Error

- **Simulation, not measurement**: no network, no provider latency, no retry budget across callers.
- `k = 2, 3` are projections beyond the shipped limit.
- Bucket resolution matters: a bucket wider than the retry window hides synchronisation. Results use 0.05 s; the 1 s table is kept to show why the first reading was wrong.
- Seeded RNGs make results reproducible but are not a statistical guarantee across seeds; medians over 5 seeds are reported.
- The comparison harness lives in `tests/tools/` and is not collected as a test; it is a script.

## Conclusion

Retry backoff with full jitter was implemented in Gawe. Measured at a resolution finer than the retry window, it cuts the peak retry load of 500 concurrent callers from 500 to 139 in the busiest 50 ms bucket under the **current** `max_retries = 1` — a real reduction, not a latent one. The change was also correct on its own terms: it implements the "backoff" the docs promised, honours `Retry-After`, and leaves the attempt count, terminal-error handling and repair path untouched. The 1 s-resolution reading, which suggested no difference, is retained as a lesson about measurement windows.

## Follow-ups

- Raise `max_retries` only with a retry budget and a circuit breaker; re-measure then.
- Add cancellation checks to the retry loop (none today).
- Apply the same `backoff` module to discovery fetch retries (`jobs/fetch.py`), which has its own retry path.
