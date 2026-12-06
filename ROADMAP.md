# ROADMAP

This roadmap defines the long-horizon learning sequence for this repository. It is the authoritative plan. [README.md](README.md) describes the repository's purpose, the status model, and the current focus. If the two documents ever disagree, this file is corrected first and the README updated to match.

The roadmap is phased. Each phase builds on the previous one. A phase is not a deadline; it is a dependency gate. Topics inside a phase can be studied in parallel where the domain READMEs do not state a dependency.

Prerequisites and topic-level detail live in the domain READMEs. Priority classification (Core / Deep Dive / Advanced Exploration / Optional) is defined in [README §6](README.md#6-learning-priorities-and-depth) and applied per topic in each domain README.

---

## Phase 0 — Working Foundations

Goal: build the daily engineering loop and the minimum tooling fluency that every later phase depends on.

| Domain | Focus | Status |
|---|---|---|
| 00 Engineering Foundations | Development workflow, Git, Linux CLI, shell scripting, debugging methodology, error handling, configuration, documentation | Not Started |

**Exit criteria:** I can work efficiently from the command line, manage a branch-and-commit loop, debug a failing program methodically, and record work consistently.

---

## Phase 1 — The Core Request Path

Goal: understand what happens to a request from the packet to the response, and build small services that handle it correctly and securely.

| Domain | Focus | Status |
|---|---|---|
| 02 Computer Networking | TCP/IP, DNS, TCP lifecycle, TLS, HTTP/1.1 → HTTP/3, WebSockets, UDS | Not Started |
| 03 HTTP and API Engineering | REST design, middleware, validation, pagination, idempotency, authN/authZ, rate limiting, gRPC | Not Started |
| 04 Database Engineering | SQL, schema design, constraints, indexing, transactions, isolation, PostgreSQL basics | Not Started |
| 12 Testing Engineering | Unit, integration, contract, test doubles — introduced alongside the first implementation work | Not Started |
| 08 Security Engineering | Security fundamentals, password hashing, sessions, JWT, injection, XSS, CSRF, SSRF, CORS | Not Started |

**Projects unlocked:** CLI utility, HTTP server from scratch, REST API application, URL shortener, authentication service, rate limiter.

**Exit criteria:** A small API with a real database, tested at more than one level, with security-relevant behavior deliberately designed rather than defaulted.

---

## Phase 2 — Correct Under Concurrency and Load

Goal: understand the failure modes that appear once more than one request arrives at a time.

| Domain | Focus | Status |
|---|---|---|
| 06 Concurrency and Parallelism | Race conditions, mutexes, atomics, worker pools, async I/O, backpressure, deadlocks | Not Started |
| 05 Caching Systems | Cache-aside, TTL, eviction, invalidation, stampede, Redis | Not Started |
| 01 Programming Languages and Runtime Internals | Execution model, memory, GC, type systems, concurrency model of the chosen language(s) | Not Started |
| 13 Performance and Observability Engineering | Structured logging, metrics, tracing, profiling, benchmarking | Not Started |
| 12 Testing Engineering | Concurrency testing, property-based and fuzz testing, load testing | Not Started |

**Projects unlocked:** worker pool, background job processing system, event-driven application, file processing service.

**Exit criteria:** I can explain and demonstrate a race condition, fix it, prove the fix with a test, and profile the result.

---

## Phase 3 — Reliable, Scalable Systems

Goal: build systems where partial failure is normal and correctness must survive it.

| Domain | Focus | Status |
|---|---|---|
| 07 Messaging and Event-Driven Systems | Queues, pub/sub, delivery guarantees, retries, DLQs, outbox, idempotent consumers | Not Started |
| 11 Reliability Engineering | Timeouts, retries/backoff, circuit breakers, bulkheads, health checks, SLI/SLO, postmortems | Not Started |
| 09 Software Architecture | Separation of concerns, layered/clean/hexagonal, modular monolith, service boundaries, ADRs | Not Started |
| 10 Distributed Systems | CAP, consistency models, replication, leader election, consensus, distributed locking, sagas | Not Started |
| 14 Infrastructure and DevOps | Linux administration, Docker, Nginx, CI/CD, deployment strategies | Not Started |

**Projects unlocked:** notification system, payment processing simulator, key-value database, mini SQL engine, distributed key-value store.

**Note on architecture:** Phase 3 deliberately places architecture after systems have been built and failed in specific ways. Architecture choices are made in response to observed constraints, not in advance of them. Microservices are not assumed to be better than a modular monolith; the roadmap treats them as separate tools with separate costs.

**Exit criteria:** I can design a system with documented failure behavior, inject a failure, and show that the system degrades in a way I predicted.

---

## Phase 4 — Production-Grade Platform

Goal: combine everything into a platform-like system and run it with real operational discipline.

| Domain | Focus | Status |
|---|---|---|
| 08 Security Engineering | Threat modeling, OAuth 2.0/OIDC, secrets management, dependency security | Not Started |
| 11 Reliability Engineering | Disaster recovery, recovery testing, incident response | Not Started |
| 13 Performance and Observability Engineering | Capacity planning, bottleneck analysis, regression detection | Not Started |
| 14 Infrastructure and DevOps | Kubernetes, IaC, production troubleshooting | Not Started |
| [16 Engineering Research and Experiments](experiments/README.md) | Cross-domain experiments and measurements on the running system | Not Started |

**Project unlocked:** production-like backend platform.

**Exit criteria:** A running system with SLOs, dashboards, alerting, a tested recovery procedure, and a documented incident review.

---

## Working Sequence

```text
Phase 0  Foundations
   │
   ▼
Phase 1  Networking → HTTP/API → Databases → Testing + Security basics
   │
   ▼
Phase 2  Concurrency → Caching → Runtime internals → Observability
   │
   ▼
Phase 3  Messaging → Reliability → Architecture → Distributed systems → DevOps
   │
   ▼
Phase 4  Production platform + cross-cutting experiments
```

Domains 13, 12, and 08 are introduced early and deepened continuously. They are not "finish and move on" subjects.

### Evidence update (2026-12-05)

The [project case studies](project-case-studies/README.md) found three recurring gaps across existing work: transaction/concurrency correctness, observability, and reliability primitives. Consequences for this sequence, applied without renumbering phases:

- **Observability (13)** moves from the phase-4 tail to a Phase 2 must-do, because no existing project has any metrics or tracing.
- **Reliability (11)** primitives (timeouts, backoff, circuit breakers) are taught in Phase 3 but practised as soon as a project has an outbound dependency.
- **Transactions and idempotency (04, 03, 06)** stay in Phases 1–2 and are marked as immediate `Revisiting` candidates; see [ENGINEERING-KNOWLEDGE-GAPS.md](project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- **Messaging and distributed systems (07, 10)** remain Phase 3 and are not brought forward.

### Evidence update (2026-12-06)

- **Phase 0 packet issued.** [Study packet](00-engineering-foundations/study-packets/phase-0-foundations.pdf) covers the 11 open Core topics of domain 00. It is material only; no topic page, check script or exercise has been done yet, so Phase 0 stays Not Started.
- **Curriculum redesign issued.** [Phase 0 curriculum](00-engineering-foundations/curriculum/README.md) replaces packet v1 as the learning path (v1 kept untouched): 11 Core topic documents plus 2 Deep Dive entries in the index, answer key separate, learning order starting at Linux → Shell → Git. No exercise, selfcheck or topic page is done yet, so Phase 0 stays Not Started.
- **Open debt from the retry round, carried but not worked:** Gawe's retry loop has no cancellation and no circuit breaker, and its retry budget is unspecified; AgroLedger's corrected retry contract is not guarded against a redeploy without migrations.

---

## Progress Summary

| Phase | Status |
|---|---|
| Phase 0 — Working Foundations | Not Started |
| Phase 1 — The Core Request Path | Not Started |
| Phase 2 — Correct Under Concurrency and Load | Not Started |
| Phase 3 — Reliable, Scalable Systems | Not Started |
| Phase 4 — Production-Grade Platform | Not Started |

Status follows the definitions in [README §8](README.md#8-progress-tracking). Nothing is marked Validated until it has been demonstrated in this repository.

---

## Future Learning Plans

The following Computer Science subjects are deferred from the active roadmap. They are kept here so the long-term learning vision is visible, but they are not scheduled, not broken into topics, and not assigned exercises.

| Subject | Planned Learning Depth | Status |
|---|---|---|
| Operating Systems | Intermediate to Advanced | Future Learning |
| Algorithms and Data Structures | Intermediate to Advanced | Future Learning |
| Compiler Internals | Basic to Intermediate | Future Learning |
| CPU Architecture | Basic to Intermediate | Future Learning |
| GPU Programming | Optional Exploration | Future Learning |

Rules for these subjects:

- They are not part of Phase 0–4.
- They are not marked completed or abandoned.
- Their depth and timing can change based on practical requirements and identified gaps.
- Reassess when the core backend engineering foundation is sufficiently established.

Some of these subjects are inseparable from backend work in practice. When a domain genuinely requires one, that dependency is stated inside the relevant domain README rather than added to this roadmap.
