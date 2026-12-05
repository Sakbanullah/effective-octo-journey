# Experiments

Experiments are investigations — usually small, sometimes messy — that answer a specific question about how a system behaves. They differ from benchmarks in that the output is a finding rather than a precise number, and from projects in that they are not meant to be production-shaped.

Examples:

- Why does this connection pool exhaust under load?
- What does the GC pause look like at this allocation rate?
- How does this retry policy behave when a dependency flaps?
- What actually happens to an idle TCP connection after 15 minutes?
- Which isolation level produces this lost update?

## Structure

```text
experiments/<experiment-name>/
├── README.md       # report from templates/technical-experiment.md
├── code/           # the experiment
└── data/           # outputs (large data gitignored; keep the report)
```

## Rules

- Every experiment states its question and hypothesis before it runs.
- The environment is recorded.
- The code is reproducible.
- Results are honest, including results that contradict the hypothesis.
- Limitations and possible sources of error are written down, not smoothed over.
- A "failed" experiment is still recorded.

Use [templates/technical-experiment.md](../templates/technical-experiment.md).

## Completed Experiments

| Experiment | Project | Result |
|---|---|---|
| [Retry backoff with jitter](retry-backoff-jitter/README.md) | Gawe | Fixed `2204058`; peak retry bucket 500→139 at 50 ms, 500 callers |
| [Retry contract mismatch](retry-contract-mismatch-agroledger/README.md) | AgroLedger | Fixed `abd602b`; 5/10 check cases failed before, 10/10 passed after |

## Engineering Research and Experiments

The roadmap treats research and experiments as a cross-cutting activity rather than a single phase: they run alongside every domain. A list of possible experiment directions follows, to be chosen only when relevant to an active implementation.

| Area | Example question | Related domains |
|---|---|---|
| Runtime comparisons | How do Go and Rust handle allocation under this workload? | 01, 06 |
| Database benchmarks | What is the latency cost of an extra index on this write-heavy table? | 04 |
| Algorithm benchmarks | When does a different data structure beat the default? | 04, 06 |
| Concurrency experiments | What interleaving produces the lost update, and does the test catch it? | 06 |
| Memory experiments | Where does the heap grow, and what holds the reference? | 01, 13 |
| Network experiments | How does a dropped SYN or a slow ACK change client behavior? | 02 |
| Architecture comparisons | What does a modular monolith cost compared to two services? | 09 |
| Failure injection | What happens when the database disappears mid-transaction? | 11, 10 |
| Performance investigations | Which resource is saturated at this load? | 13 |
| Language ecosystem comparisons | Which language library expresses this pattern with least machinery? | 01 |
| Implementation trade-offs | What do we lose by choosing the simpler implementation? | 09 |
