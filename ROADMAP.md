# ROADMAP

Learning order for the 166-topic curriculum. Phases are dependency gates, not deadlines. Topic membership comes from [`curriculum/inventory.md`](curriculum/inventory.md); status is in [`progress.md`](progress.md) only.

## Phase 0 — Foundations (preserved)

The 11 worked Phase 0 topics in [`foundations/`](foundations/README.md): Linux CLI, shell scripting, Git and version control, debugging methodology, error handling, configuration, environment management, documentation, technical problem solving, development workflow and software engineering fundamentals. Worked through with a runnable Git self-check and an answer key.

**Exit criteria (unchanged from the original roadmap):** I can work efficiently from the command line, manage a branch-and-commit loop, debug a failing program methodically, and record work consistently.

## Phase 1 — One correct, tested, authenticated service (45 topics, 34 Core)

| Domain | Content |
|---|---|
| Database Engineering | relational model, schema design, SQL, indexing and plans, constraints, connection pooling, migrations, pagination, N+1, query optimisation |
| Backend Engineering | HTTP and request lifecycle, REST, validation and errors, middleware, business-logic organisation, authN/authZ, sessions and tokens, configuration |
| Testing & Quality | fundamentals, unit/integration/e2e, doubles, isolation, regression, code coverage, review, automation, test data |
| Cybersecurity | fundamentals, principles, Authentication Security, Authorization & Access Control, SQL Injection, Password Security & Hashing |

**Exit criteria:** a CRUD service with a real database, constraints enforced in the database, a validation boundary, an error contract, authentication and a per-resource authorization check, and tests at unit, integration and database level.

## Phase 2 — Correct under concurrency and failure (26 topics, 19 Core)

Transactions and isolation, locking, race conditions and deadlocks, idempotency, background jobs, external API integration and webhooks, timeouts, retries and backoff, circuit breakers, bulkheads, graceful shutdown, background-job reliability, structured logging, metrics, tracing, failure handling, database testing, concurrent and contract testing.

**Exit criteria:** reproduce a race in isolation, fix it with a transaction or a lock and prove the fix with a concurrency test; make one external call timeout-safe and retry-safe.

## Phase 3 — Safe under an attacker (20 topics, 12 Core)

Threat modelling, OWASP Top 10, RBAC design, broken access control and IDOR, XSS, CSRF, SSRF, CORS, OAuth/OIDC, session and JWT security, API security, rate limiting, secure file upload, secrets management, encryption, TLS, dependency vulnerabilities, security testing, infrastructure and cloud security fundamentals.

**Exit criteria:** a threat model for one of my services, and two audit findings fixed in an isolated copy with tests proving the fix.

## Phase 4 — Architecture with evidence (13 topics, 9 Core)

Separation of concerns, SOLID, dependency injection, layering, modularity, clean architecture, domain modelling, DDD, design patterns, modular monolith, ADRs, refactoring and technical debt, safe refactoring.

**Exit criteria:** an ADR for a real decision in one of my repositories, with alternatives and consequences.

## Phase 5 — Operate it (46 topics, 23 Core)

DevOps (Git workflow, Linux ops, configuration, environments, Docker, Compose, CI/CD, GitHub Actions, testing and deployment pipelines, deployment and rollback strategies, migrations at deploy time, load balancing, DNS, reverse proxy, TLS certificates, IaC), production engineering (deployment, debugging, log aggregation, monitoring, alerting, health checks, resource monitoring, backups, disaster recovery, incident management, postmortems, maintenance), performance (profiling, bottlenecks, database performance, caching, Redis, invalidation, queues, load and stress testing, scaling, benchmarking, latency percentiles and saturation).

**Exit criteria:** CI runs the tests, health checks and structured logs exist, one bottleneck measured and improved, one rollback rehearsed, one backup restored.

## Phase 6 — System design and engineering judgment (16 topics, 9 Core)

Requirements, functional and non-functional requirements, API and database design, component and architecture design, capacity estimation, scalability, consistency/availability trade-offs, multi-tenancy, event-driven design, failure-scenario analysis, trade-offs, technical decision making, event-driven architecture and microservices fundamentals.

**Exit criteria:** a design document for a real system reviewed against a failure scenario, with capacity numbers and a decision log.

## Current focus

See the *Current focus* line of [`progress.md`](progress.md) — it is the only status statement in the repository.
