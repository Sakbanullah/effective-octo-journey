# effective-octo-journey

## Personal Backend Engineering Roadmap & Learning Journal

This repository is my long-term learning lab for backend engineering. It documents how I study, implement, test, benchmark, and reason about the systems that sit behind APIs and databases: request handling, persistence, concurrency, caching, messaging, security, reliability, performance, and the operational concerns that decide whether a service stays correct when it gets traffic and fails partway through.

The conceptual name of this repository is **backend-engineering-lab**. That describes its purpose. The repository itself is `effective-octo-journey`.

It is not a production application, not a tutorial dump, and not a collection of copied snippets. Every entry is meant to answer a question I can defend and every claim of progress is backed by work I actually did.

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Personal Learning Objectives](#2-personal-learning-objectives)
3. [Learning Philosophy](#3-learning-philosophy)
4. [Programming Language Selection Approach](#4-programming-language-selection-approach)
5. [Complete Learning Roadmap](#5-complete-learning-roadmap)
6. [Learning Priorities and Depth](#6-learning-priorities-and-depth)
7. [Current Learning Focus](#7-current-learning-focus)
8. [Progress Tracking](#8-progress-tracking)
9. [Completed Topics](#9-completed-topics)
10. [Topics Being Revisited](#10-topics-being-revisited)
11. [Upcoming Topics](#11-upcoming-topics)
12. [Future Learning Plans](#12-future-learning-plans)
13. [Major Engineering Projects](#13-major-engineering-projects)
14. [Technical Experiment Methodology](#14-technical-experiment-methodology)
15. [Learning Resources and References](#15-learning-resources-and-references)
16. [Repository Structure Overview](#16-repository-structure-overview)
17. [Personal Learning Notes](#17-personal-learning-notes)

---

## 1. Introduction

I am building toward a level of backend engineering where I can design a system, explain why it is shaped the way it is, predict where it will break, and diagnose it when it does. That requires more than knowing a framework's API. It requires understanding the mechanisms underneath: how a connection is accepted, how a query is planned, how a write is made durable, how a race condition is prevented, how a failure propagates, and how a process is observed from the outside while it misbehaves.

This repository is the record of that work. Topics have dedicated pages. Experiments have recorded environments and honest results. Projects have requirements, architecture, tests, and documented trade-offs. If something is not done, it is marked Not Started.

**A note on prior study.** Some of the topics in this roadmap have already been studied or encountered during my academic studies, previous projects, or independent learning. However, I have intentionally chosen to revisit relevant subjects from the fundamentals in order to reinforce my understanding, identify gaps, and make sure I can explain and apply the concepts with confidence rather than rely on recall. Topics I have previously touched are labeled **Revisiting** when I work on them again; they are not labeled Validated until I have independently demonstrated that I can explain, implement, test, and discuss the trade-offs.

---

## 2. Personal Learning Objectives

The goal is to build the ability to design, build, maintain, secure, test, optimize, and operate reliable backend systems. The roadmap exists to develop these capabilities:

| Capability | What it means in practice |
|---|---|
| **Maintainability** | Write software that another engineer (or future me) can read, change, and extend without breaking it. |
| **Reliability** | Handle failures, retries, partial writes, concurrency, and unexpected input correctly and predictably. |
| **Security** | Treat security as a design constraint, not a checklist: know where trust boundaries are and what crosses them. |
| **Performance** | Understand latency, throughput, resource use, and bottlenecks; measure before changing. |
| **Scalability** | Understand what breaks as workload and data volume grow, and why. |
| **Testability** | Design systems that can be tested at unit, integration, and end-to-end levels, and know what each level actually proves. |
| **Observability** | Diagnose production behavior using logs, metrics, and traces rather than guesses. |
| **Architectural judgment** | Choose designs based on requirements, constraints, and evidence, and articulate the trade-offs. |

Success is not "I have used the framework." Success is "I can explain the mechanism, predict the failure mode, and make a defensible decision."

---

## 3. Learning Philosophy

- **Mechanisms over APIs.** Frameworks change; the underlying ideas (naming, event loops, consistency protocols, buffer pools) are what transfer.
- **Implement to understand.** Where practical, the way I confirm understanding of a mechanism is to build a small version of it from first principles.
- **Measure, do not assert.** Performance and architecture claims are made from evidence. An experiment with a clear question and an honest result is worth more than a confident opinion.
- **Correctness before speed.** Correct first, tested, then measured, then optimized — with the measurement recorded.
- **Trade-offs are the subject.** There are few universal "best" choices. Each technology and architecture is contextual.
- **Honesty in the record.** Failed experiments are kept as evidence. Progress is not fabricated. Knowledge is marked Validated only when demonstrated.

---

## 4. Programming Language Selection Approach

Language choice in this repository is made per domain, based on research rather than a preset ranking. I do not assume one language is best at everything, and I do not force every topic into every language.

The full research — methodology, comparison criteria, recommendations by domain, adoption-versus-suitability analysis, limitations, and sources — is recorded in one place:

**[references/programming-language-selection.md](references/programming-language-selection.md)**

The document distinguishes between the most *widely adopted* language in a domain and the *best technical fit*, and explains when those differ. It is updated as evidence changes; the research date is recorded in the document itself.

The working rule: pick the language that lets the topic's mechanism be observed most directly and tested most reliably, and where a domain clearly favors a language in production, study it there.

---

## 5. Complete Learning Roadmap

The active roadmap covers fifteen backend engineering domains. Each domain has its own directory and README with the topic checklist and priority classification.

| # | Domain | Directory |
|---|---|---|
| 00 | Engineering Foundations | [00-engineering-foundations](00-engineering-foundations/README.md) |
| 01 | Programming Languages and Runtime Internals | [01-programming-languages-and-runtimes](01-programming-languages-and-runtimes/README.md) |
| 02 | Computer Networking | [02-computer-networking](02-computer-networking/README.md) |
| 03 | HTTP and API Engineering | [03-http-and-api-engineering](03-http-and-api-engineering/README.md) |
| 04 | Database Engineering | [04-database-engineering](04-database-engineering/README.md) |
| 05 | Caching Systems | [05-caching-systems](05-caching-systems/README.md) |
| 06 | Concurrency and Parallelism | [06-concurrency-and-parallelism](06-concurrency-and-parallelism/README.md) |
| 07 | Messaging and Event-Driven Systems | [07-messaging-and-event-driven-systems](07-messaging-and-event-driven-systems/README.md) |
| 08 | Security Engineering | [08-security-engineering](08-security-engineering/README.md) |
| 09 | Software Architecture | [09-software-architecture](09-software-architecture/README.md) |
| 10 | Distributed Systems | [10-distributed-systems](10-distributed-systems/README.md) |
| 11 | Reliability Engineering | [11-reliability-engineering](11-reliability-engineering/README.md) |
| 12 | Testing Engineering | [12-testing-engineering](12-testing-engineering/README.md) |
| 13 | Performance and Observability Engineering | [13-performance-and-observability](13-performance-and-observability/README.md) |
| 14 | Infrastructure and DevOps | [14-infrastructure-and-devops](14-infrastructure-and-devops/README.md) |

The sequence, phases, and dependencies between domains are laid out in **[ROADMAP.md](ROADMAP.md)**.

---

## 6. Learning Priorities and Depth

Not every topic is equally important, and not every topic deserves the same depth. Each topic in a domain is classified into one of four priorities. The classification is documented per topic inside the domain READMEs.

### Core
Essential knowledge for building and maintaining backend applications. Build this first and be able to apply it confidently before moving on.

### Deep Dive
Subjects that require significantly deeper understanding because they directly affect correctness, reliability, security, or performance. Study after the Core foundation is in place.

### Advanced Exploration
Deeper engineering knowledge approached after the prerequisites are established. These are subjects where understanding the internals pays off for specific problems, but are not required to build competent backend applications.

### Optional
Useful for specialization but not required for the initial backend engineering path.

### Depth guidance

| Priority | Typical depth | When deeper study becomes worthwhile |
|---|---|---|
| Core | Practical fluency: can use it, explain it, and debug common failures | Immediately — Core underpins everything else. |
| Deep Dive | Mechanism-level: can reason about what happens inside, predict edge cases | Once the Core prerequisite is solid and a real problem demands it. |
| Advanced Exploration | Implementation-level: can build or closely inspect a version of it | After Deep Dive prerequisites; best attached to a project or experiment. |
| Optional | Survey-level knowledge, expanded only if the path requires it | Only when a specific specialization or project requires it. |

Guiding principle:

> Learn the internal mechanisms of a technology deeply enough to make correct engineering decisions, understand its trade-offs, and diagnose its failures.

---

## 7. Current Learning Focus

The learning sequence is intended to start with **00 Engineering Foundations**, then **02 Computer Networking**, then **03 HTTP and API Engineering**, followed by **04 Database Engineering**. Foundations and networking come before everything else because HTTP, APIs, databases, and distributed systems are all built on them.

The single first recommended task is:

> **00 Engineering Foundations → Git workflow and debugging methodology.** Establish the daily working loop: how I commit, how I branch and experiment, how I revert, and how I debug a problem methodically before changing code.

This is listed as the current focus only as a starting point. It is marked Not Started until the work is actually done and recorded in this repository.

**Evidence-informed priority.** The 2026-12-05 case studies of existing projects ([project-case-studies](project-case-studies/README.md), [knowledge gaps](project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md)) found that the recurring weak points are transaction and concurrency correctness, observability, and reliability primitives (timeouts, retries, breakers). These sit earliest in the practical sequence after the networking/HTTP/database foundations: the relevant domain topics are marked with a case-study link in each domain README, and the sequencing is reflected in [ROADMAP.md](ROADMAP.md#working-sequence).

**Current focus (2026-12-05): retry failure-handling, in two real projects.**

1. *Scheduling* — Gawe's LLM retry delay was linear with no jitter; changed to exponential + full jitter with `Retry-After` (`2204058`). Measured at 50 ms resolution: peak retry bucket at 500 callers 500 → 139. [Topic page](11-reliability-engineering/retry-backoff-and-jitter.md) · [experiment](experiments/retry-backoff-jitter/README.md).
2. *Classification* — AgroLedger's `withRetry` read `error.status`, which `BadRequestException` hard-codes to 400, so real 503s never retried; fixed to read `httpStatus` first (`abd602b`). [Experiment](experiments/retry-contract-mismatch-agroledger/README.md).

**Current focus (2026-12-06): Phase 0 curriculum.** [00 Engineering Foundations → curriculum](00-engineering-foundations/curriculum/README.md) restructures Phase 0 into a progressive path (first principles → mechanisms → edge cases → practice) across all 13 topics, with one document per topic, guided examples, exercises in their v1 numbering, a separate [answer key](00-engineering-foundations/curriculum/phase-0-answers.md), and project claims verified by read-only source inspection. Packet v1 is kept untouched as the reference. No exercise or topic page has been done yet. Open debt carried from the retry round (Gawe cancellation/breaker, AgroLedger deploy guard) is recorded in [ROADMAP.md](ROADMAP.md#evidence-update-2026-12-06).

---

## 8. Progress Tracking

Progress is tracked with Markdown checkboxes and status labels. A box is only checked when the work exists in this repository. Nothing is marked Validated by default.

### Status definitions

| Status | Definition |
|---|---|
| **Not Started** | The topic has not been actively studied in this repository. |
| **In Progress** | The topic is currently being studied or implemented. |
| **Revisiting** | The topic has been encountered before but is being reviewed or strengthened. |
| **Validated** | I can independently explain the subject, implement it where applicable, test my understanding, and discuss the practical trade-offs. |

### Domain progress

Every domain below is at **Not Started** as an active topic. Some of the subjects within these domains were encountered before, and will be marked **Revisiting** once review begins. No topic has been marked Validated.

| Domain | Status | Checkbox |
|---|---|---|
| 00 Engineering Foundations | In Progress — Git workflow: bisect, reflog, conflict reproduction | - [ ] |
| 01 Programming Languages and Runtime Internals | Not Started | - [ ] |
| 02 Computer Networking | Not Started | - [ ] |
| 03 HTTP and API Engineering | Not Started | - [ ] |
| 04 Database Engineering | Not Started | - [ ] |
| 05 Caching Systems | Not Started | - [ ] |
| 06 Concurrency and Parallelism | Not Started | - [ ] |
| 07 Messaging and Event-Driven Systems | Not Started | - [ ] |
| 08 Security Engineering | Not Started | - [ ] |
| 09 Software Architecture | Not Started | - [ ] |
| 10 Distributed Systems | Not Started | - [ ] |
| 11 Reliability Engineering | In Progress — Exponential backoff: Implemented in Gawe `2204058` | - [ ] |
| 12 Testing Engineering | Not Started | - [ ] |
| 13 Performance and Observability Engineering | Not Started | - [ ] |
| 14 Infrastructure and DevOps | Not Started | - [ ] |

Topic-level checklists live in each domain README. The README-level table above changes only when the domain as a whole has been worked through and its individual topics tracked in its own README.

---

## 9. Completed Topics

Nothing has been completed in this repository yet. This section is intentionally empty and will list only topics that have been studied, recorded, and demonstrated in this repository.

Implementation evidence from the project case studies (2026-12-05) is recorded in [ENGINEERING-KNOWLEDGE-GAPS.md §A](project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md). It does not mark any topic completed.

---

## 10. Topics Being Revisited

Subjects encountered during academic study, previous projects, or independent learning that I will work through from the fundamentals to reinforce understanding and find gaps.

The case studies identify the first candidates for **Revisiting** — topics the projects already implement but that still need deeper study (transactions and isolation levels, lock ordering, idempotency, JWT revocation, CSRF, upload validation).

First topic actually revisited: **11 → Exponential backoff** (2026-12-05). Implemented in Gawe `2204058` after measuring the old behaviour; the topic page and experiment record what is understood and what remains (retry budgets, cancellation, a breaker).

---

## 11. Upcoming Topics

The next topics in the learning sequence, in dependency order:

1. **00 Engineering Foundations** — development workflow, Git, Linux command line, shell scripting, debugging methodology.
2. **02 Computer Networking** — TCP/IP, TCP connection lifecycle, DNS, TLS, HTTP/1.1 → HTTP/3.
3. **03 HTTP and API Engineering** — request lifecycle, REST design, validation, authentication, authorization, rate limiting.
4. **04 Database Engineering** — SQL, schema design, indexing, transactions, isolation, PostgreSQL basics.
5. **12 Testing Engineering** — introduced alongside the first implementation work, not as an afterthought.
6. **06 Concurrency and Parallelism** and **05 Caching Systems** — once the request path and data model are understood.

---

## 12. Future Learning Plans

The following Computer Science subjects are intentionally deferred from the active roadmap. They remain in my long-term learning vision. They are not part of the initial active learning schedule, have no detailed checklists or exercises yet, and are not marked completed or abandoned. Their relevance, depth, and timing will be reassessed once the core backend engineering foundation is established.

| Subject | Planned Learning Depth | Status |
|---|---|---|
| Operating Systems | Intermediate to Advanced | Future Learning |
| Algorithms and Data Structures | Intermediate to Advanced | Future Learning |
| Compiler Internals | Basic to Intermediate | Future Learning |
| CPU Architecture | Basic to Intermediate | Future Learning |
| GPU Programming | Optional Exploration | Future Learning |

These may be revisited sooner if practical requirements or a specific knowledge gap makes them necessary. They are kept visible here so they are not forgotten.

---

## 13. Major Engineering Projects

Projects are the place where separate mechanisms have to work together: an HTTP layer, a data model, concurrency, failure handling, tests, and observability. They are built only when their prerequisite topics have been studied, not to fill out the repository.

The project ladder and the prerequisites that gate each project are in **[projects/](projects/README.md)**. Every substantial project documents its problem statement, requirements, architecture, technology choices, data model, API contracts, security considerations, failure scenarios, testing strategy, performance considerations, observability, trade-offs, and lessons learned, using **[templates/engineering-project.md](templates/engineering-project.md)**.

No project has been started **in this repository**.

### Project Case Studies

Work I built before this repository has been analysed from source and documented as case studies — not as portfolio pieces, but as evidence of what is implemented and what is still to learn:

| Project | Main Engineering Focus | Case Study |
|---|---|---|
| AgroLedger | Backend, database, financial data integrity, lock ordering | [project-case-studies/agroledger](project-case-studies/agroledger/README.md) |
| TryoutSim | API, exam workflows, transactional state transitions | [project-case-studies/tryoutsim](project-case-studies/tryoutsim/README.md) |
| Raccoon Coffee | Full-stack architecture, authentication, upload security | [project-case-studies/raccoon-coffee](project-case-studies/raccoon-coffee/README.md) |
| Gawe | Python/FastAPI runtime, CSRF, SSRF, background-job recovery | [project-case-studies/gawe](project-case-studies/gawe/README.md) |

Consolidated views: [PROJECT-ENGINEERING-MATRIX.md](project-case-studies/PROJECT-ENGINEERING-MATRIX.md) and [ENGINEERING-KNOWLEDGE-GAPS.md](project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md). A project implementing a feature is evidence of practical work, not of mastery; learning status in this repository is tracked separately.

---

## 14. Technical Experiment Methodology

Every substantial experiment and benchmark follows the same structure so the result means something later:

1. **Question** — a specific, testable question.
2. **Why it matters** — the engineering decision it informs.
3. **Variables** — what is compared, and what is held constant.
4. **Environment** — hardware, OS, runtime, compiler, and library versions.
5. **Methodology** — the procedure, including warm-up, repetitions, and measurement method.
6. **Reproduction** — the commands or scripts needed to run it.
7. **Results** — actual recorded numbers, never invented.
8. **Limitations and error sources** — what could make the measurement misleading.
9. **Conclusion supported by the evidence** — including the conditions under which each option is appropriate.

Templates: **[templates/technical-experiment.md](templates/technical-experiment.md)** and **[templates/benchmark-report.md](templates/benchmark-report.md)**. Records live under **[experiments/](experiments/README.md)** and **[benchmarks/](benchmarks/README.md)**. Loose research notes live under **[notes/](notes/README.md)**.

---

## 15. Learning Resources and References

References are recorded per topic and in **[references/](references/README.md)**. The main cross-cutting document is the language selection research. External sources I rely on include official language and protocol specifications, database documentation, industry developer surveys, published engineering case studies, and research papers. Each claim in a topic page cites its source.

No external resource is treated as authoritative without checking it against the mechanism or measurement it describes.

---

## 16. Repository Structure Overview

```text
effective-octo-journey/
├── README.md
├── ROADMAP.md
├── CONTRIBUTING.md
├── LICENSE
├── .gitignore
│
├── 00-engineering-foundations/
├── 01-programming-languages-and-runtimes/
├── 02-computer-networking/
├── 03-http-and-api-engineering/
├── 04-database-engineering/
├── 05-caching-systems/
├── 06-concurrency-and-parallelism/
├── 07-messaging-and-event-driven-systems/
├── 08-security-engineering/
├── 09-software-architecture/
├── 10-distributed-systems/
├── 11-reliability-engineering/
├── 12-testing-engineering/
├── 13-performance-and-observability/
├── 14-infrastructure-and-devops/
│
├── projects/            # progressively challenging engineering projects
├── project-case-studies/ # source-verified analyses of existing projects
├── benchmarks/          # reproducible benchmark reports and scripts
├── experiments/         # technical experiments and failure investigations
├── notes/               # loose working notes and scratch thinking
│
├── references/          # cross-cutting research and source indexes
│   └── programming-language-selection.md
│
└── templates/           # consistent document structures
    ├── learning-topic.md
    ├── technical-experiment.md
    ├── benchmark-report.md
    ├── research-notes.md
    └── engineering-project.md
```

---

## 17. Personal Learning Notes

- The fastest way to find a gap is to try to explain something to the point where an implementation detail is required, then go find it.
- A failing test or a failed experiment is information. It is kept, not hidden.
- I do not mark something Validated because I read it. Validation means I can explain it, build it, test it, and discuss the trade-offs.
- The repository is committed to intentionally and with meaningful changes, not for activity graphs.
- If a topic turns out to be less important than expected, I adjust the priority and record why.
