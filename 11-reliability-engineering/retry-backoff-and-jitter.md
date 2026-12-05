# Retry Backoff and Jitter

> Domain: [11 Reliability Engineering](README.md) · **Status:** In Progress · **Started:** 2026-12-05 · **Last updated:** 2026-12-05
> Experiment record: [experiments/retry-backoff-jitter](../experiments/retry-backoff-jitter/README.md) · Implementation: Gawe `2204058`

## Objective

Be able to explain why synchronised retries amplify an outage, design a retry delay that does not, and defend the choice against the measurements in a real codebase. This page started from a verified defect in my own Gawe project, was fixed there, and is recorded here.

## Prerequisites

[13 → Error handling](../00-engineering-foundations/README.md) (retryable vs terminal errors), [03 → Idempotency](../03-http-and-api-engineering/README.md#topics) (which requests are safe to retry at all), [06 → Backpressure](../06-concurrency-and-parallelism/README.md#topics).

## Learning Priority

**Core.** The [11 README](README.md) already classifies "Exponential backoff" as Core; this is its topic page.

## Core Theory

A retry turns one failure into one more request. That is correct **only** when the failure is transient (a timeout, a 429, a 503) and the request is safe to repeat. Two properties matter:

1. **Backoff** — wait longer after each failure, so a struggling dependency gets room to recover instead of being hammered.
2. **Jitter** — randomise each wait, so independent callers do not fire their n-th retry at the same instant.

Without jitter, N callers that fail together and retry together produce a spike of N requests at each retry step (the "thundering herd"). A dependency that just barely recovered gets knocked over again by the retry wave. Jitter breaks the correlation: the expected arrival rate is flat over the window, and a dependency increasing its capacity sees a gentle ramp, not a wall.

## Internal Mechanisms

The delay Gawe now computes (`backend/src/gawe/llm/backoff.py`):

```text
exponential = min(cap, base * 2 ** (attempt - 1))     # 0.2, 0.4, 0.8, 1.6, ... capped at 8 s
delay       = uniform(0, exponential)                 # "full jitter"
if Retry-After present: delay = max(delay, min(Retry-After, cap))
```

Full jitter is the AWS-recommended scheme because it spreads retries across the **whole** interval; equal jitter (`exp/2 + U(0, exp/2)`) keeps a minimum delay, and decorrelated jitter (`U(base, prev*3)`) avoids clumping on powers of two. The choice here is full jitter because the dependency's health is the thing that matters, not a guaranteed minimum wait.

## Practical Applications

- **HTTP clients** to rate-limited providers (Gawe's LLM, any SaaS API). Honour `Retry-After` as a floor.
- **DB deadlock retries** — `P2034`/MySQL 1213 are transient; retry with jitter and a small budget.
- **Message consumers** — retry then dead-letter; jitter stops a poison batch from retrying in lockstep.
- **Only for idempotent operations.** An unstamped `POST /payments` retried is a duplicate payment.

## Implementation

See [Gawe `llm/backoff.py`](https://github.com/Sakbanullah/gawe/blob/2204058/backend/src/gawe/llm/backoff.py) and the one-line change in `llm/client.py`. Base/cap are internal constants, not config; the RNG is one `random.Random` per client, OS-seeded in production and injectable in tests. `Retry-After` (delta-seconds or HTTP-date) is parsed and clamped.

## Experiments

[Retry backoff experiment](../experiments/retry-backoff-jitter/README.md): deterministic virtual-clock comparison of linear / exponential / exponential + full jitter across caller counts 10–500 and 5 seeds. **Measured at 50 ms resolution (finer than the retry window), full jitter cuts the busiest retry bucket for 500 concurrent callers from 500 to 139 — about 72% less peak load — even under Gawe's shipped `max_retries = 1`.** An earlier 1 s-resolution run showed no difference; that was a measurement artifact (the bucket was wider than the retry window). The lesson is recorded in the experiment.

## Testing

33 deterministic tests: `tests/test_llm_backoff.py` (formula, cap, Retry-After parsing/floor) and `tests/test_llm_retry_client.py` (attempt count unchanged, terminal not retried, repair unaffected, metadata, unseeded default). A frozen pre-change baseline lives in `tests/baseline/` and reconstructs the old linear sequence independently of the code.

## Complexity Analysis

Per retry: O(1) time, O(1) space, one `uniform` draw. Total worst-case wall time over `m` retries: `Σ min(cap, base·2^i)`, i.e. O(cap + log) once capped.

## Performance Analysis

No wall-clock benchmark was run; the harness uses a virtual clock. See the experiment record for exactly what was and was not measured.

## Rabbit Holes

- Retry budgets shared across a caller set (e.g. 10% of traffic), which bound total extra load rather than per-call attempts.
- Hedged requests (fire a second copy after p95) vs retries — different failure model.
- Whether `Retry-After` should ever exceed the app's cap (this code chooses "cap wins"; the server's ask is bounded).
- Circuit breakers: retries handle a blip; a breaker handles a sustained outage. They compose.

## Findings

Jitter is a concurrency-safety measure: it does not make one request faster, it stops a crowd of requests from arriving together. In Gawe it reduced the peak retry bucket by ~72% at 500 callers; whether that matters depends on the dependency's capacity, so the size of the peak — not the average — is the number to watch.

## Limitations

- No production or network measurement — only the scheduling simulation.
- The projection for `failures ≥ 3` uses today's `max_retries` bound, so it is illustrative.
- Gawe has **no circuit breaker** and **no cancellation** in the retry loop; not addressed here.

## Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Full jitter | Flattest arrival rate | No guaranteed minimum wait |
| Internal constants vs config | No new settings surface, snapshot unchanged | Changing base/cap needs a code change |
| Retry `Retry-After` as floor but cap at 8 s | Respects provider asks within one request's budget | Deviates from a server asking for longer (documented) |

## References

- Gawe commit `2204058` (implementation), `backend/src/gawe/llm/backoff.py`, `backend/tests/test_llm_backoff.py`.
- AWS Architecture Blog, "Exponential Backoff And Jitter" (full/equal/decorrelated comparison).
- RFC 7231 §7.1.3 (Retry-After).
- Project evidence: [Gawe case study](../project-case-studies/gawe/README.md), [gaps](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
