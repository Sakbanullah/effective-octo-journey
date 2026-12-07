# Curriculum — ten domains, 166 topics

> Part of the [learning system](../README.md) · Status of *my* learning is tracked in [`progress.md`](../progress.md), never in this file.
> Foundations (Phase 0) live separately in [`foundations/`](../foundations/README.md) and are **not** counted among the 166.

This is the map of what I am learning and in what order. Everything below exists because a Senior Backend Engineer needs it to design, build, secure, test, deploy, scale and diagnose backend systems — not because it is a popular topic.

## How the curriculum is organised

**Ten domains** (the same ten in the original curriculum request):

| # | Domain | Topics | Core | Supporting | Advanced | README |
|---|---|---|---|---|---|---|
| 1 | [Database Engineering](../curriculum/README.md) | 15 | 14 | 1 | 0 |
| 2 | [Backend Engineering](../curriculum/README.md) | 14 | 10 | 4 | 0 |
| 3 | [Software Architecture & Design](../curriculum/README.md) | 14 | 9 | 3 | 2 |
| 4 | [Testing & Quality Engineering](../curriculum/README.md) | 15 | 11 | 4 | 0 |
| 5 | [Cybersecurity](../curriculum/README.md) | 26 | 18 | 6 | 2 |
| 6 | [DevOps & CI/CD](../curriculum/README.md) | 21 | 10 | 10 | 1 |
| 7 | [Reliability Engineering](../curriculum/README.md) | 19 | 14 | 4 | 1 |
| 8 | [Performance & Scalability](../curriculum/README.md) | 15 | 9 | 6 | 0 |
| 9 | [Production Engineering & Observability](../curriculum/README.md) | 13 | 7 | 6 | 0 |
| 10 | [System Design & Engineering Judgment](../curriculum/README.md) | 14 | 9 | 3 | 2 |
| | **Total** | **166** | **111** | **47** | **8** | |

**Three tiers**

- **Core** — essential for the target: I must be able to apply it on a real service, and it is what a Senior Backend Engineer is expected to reason about. 111 topics.
- **Supporting** — needed for judgment and for specific situations (architecture styles, deployment strategies, measurement), not every day. 47 topics.
- **Advanced** — expert depth that becomes relevant with scale, distribution or a real incident; learned when a system needs it. 8 topics.

A tier is about *depth of obligation*, not difficulty. A Supporting topic can be harder than a Core one.

**Six learning phases** (dependency order, not deadlines):

| Phase | Content | Why here |
|---|---|---|
| 0 | Foundations (this repo's 11 Phase 0 topics) | Everything else assumes a working command line, Git, debugging and shell. |
| 1 | Database, Backend, Testing and Security fundamentals (45 topics, 39 Core) | One correct, tested, authenticated CRUD service is the platform for every later topic. |
| 2 | Transactions, concurrency, idempotency and reliability (26 topics, 19 Core) | The first things that break once more than one request arrives at once — and where my projects already fail. |
| 3 | Advanced security (20 topics, 12 Core) | Threat modelling, injection classes, API hardening; needs a service to attack. |
| 4 | Architecture (13 topics, 9 Core) | Architecture is chosen after systems have been built and failed in specific ways. |
| 5 | DevOps, production and performance (46 topics, 23 Core) | You need something worth deploying, measuring and operating. |
| 6 | System design and engineering judgment (16 topics, 9 Core) | The capstone: requirements, capacity, trade-offs, failure scenarios. |

## What is written and what is inventoried

[`inventory.md`](inventory.md) is the single source of truth: one row per topic, in the original order and wording, with a stable ID, domain, tier, phase, a one-line objective, the implementation evidence found in my five audited repositories, and a **Page** column.

- A **Core topic in Phase 1** gets a full learning page in `curriculum/<domain>/`.
- Every other topic is inventoried now and gets its page when its phase starts. There are no placeholder pages, and a missing page is not an error — it means "not yet studied".

## Evidence column

Every row says what the code in my five projects does for that topic, using five values: `Implemented`, `Needs Improvement`, `Partially Implemented`, `Used but Not Verified`, `Not Found`. `Not Found` always names where it was looked for. Evidence cites files at the pinned commits recorded in [`projects/case-studies`](../projects/case-studies/).

Implemented evidence is **not** understanding. The two are tracked separately in `progress.md`.
