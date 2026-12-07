# Curriculum scope reconciliation — 157 topics vs the "~300" estimate

Date: 2026-12-07. Read-only investigation: nothing in `curriculum/inventory.md` was changed. No commits.

## 1. Where the "~300" estimate came from

**It did not come from the original specification, and the original specification never contains the number.**

| Source checked | Result |
|---|---|
| Session transcript record 12 (`…a0bbd5e7….jsonl`), the original request | `grep -c '300'` → **0**. The request says "approximately 300 topics" **nowhere**; it says "Every topic must have a domain, tier, learning phase…" and then enumerates a list. |
| `.migration/user-spec-verbatim.md` (byte-identical copy of record 12, sha256 `12278c55…`) | `grep -c '300'` → **0**. |
| `.migration/topics-source.md` | 157 lines, `total topics: 157`. |
| `.migration/domain-map.md`, `.migration/record.md`, `curriculum/inventory.md` | all state 157. |
| Session transcript, other records | The first occurrence of "~300" is **this assistant, in the REDESIGN-PLAN** (`~300 topics; no file in the repo currently enumerates them`). It is an **estimate from memory, made before the list was extracted**, and it propagated into later messages. |

**Conclusion — the 300 figure is an unsupported planning estimate, not a requirement and not a reconstruction target.** The enumerations below confirm that no list of 300 topics exists in any source: the original request lists 157.

## 2. Verification of the 157-topic source

- The ten domain headings were given without per-topic counts in the request; the request gave only the ten domain *names* (Database, Backend, Software Architecture & Design, Testing, Cybersecurity, DevOps, Reliability, Performance, Production, System Design) followed by a list of 157 bullet topics.
- `.migration/topics-source.md` reproduces the 157 bullets **verbatim and in order**, grouped under those ten domains. `curriculum/inventory.md` preserves IDs, names, order and domains (machine check: exact order match).
- No consolidation or omission happened during extraction: the extraction is a straight split on `- ` lines between the two anchor sentences in the request.

**There were no "300 topics" to omit from — the source list contains 157.**

## 3. Coverage analysis against the original intended scope

Two checks were done:

1. **Request coverage:** every bullet in the request is present exactly once (done at Gate A; `check_coverage` PASS, 157/157).
2. **Legacy-repository coverage:** the pre-existing repository (the state before this redesign) had its own 15-domain checklists totalling ~247 checkbox rows. They are **not** the requested scope; they are the author's earlier, broader plan. Comparing them against the 157 finds concepts that the request omitted but the author's own earlier curriculum contained.

### Legacy-only concepts, by domain

| Domain | Concepts in the legacy checklists that are **not** in the 157 | Assessment |
|---|---|---|
| Database | MVCC, B-tree/WAL/buffer-pool internals, storage engines, replication, partitioning, PostgreSQL/MySQL internals | **Engine internals were deliberately removed** by the request ("do not expand into unrelated low-level subjects"). Replication/partitioning is a real production gap for multi-instance systems. |
| Backend / networking | DNS, TCP/TLS handshake detail, load balancing, HTTP/2 (Charles), GraphQL, gRPC, API gateways, OAuth 2.0, OpenID Connect, CORS | **OAuth/OIDC** and **CORS** are standard backend security competency and are absent. **gRPC and GraphQL** are optional styles. |
| Architecture | Hexagonal architecture, CQRS, bounded contexts, service boundaries | Architectural styles; the request carries Clean/DDD/Patterns; hexagonal and CQRS are variants. |
| Testing | Property-based testing, fuzz testing, API testing, test data management, CI automation | Property-based/fuzzing are not in the 157; API testing is covered by integration; CI automation by Test Automation. |
| Security | OAuth, OIDC, CORS, encryption at rest/in transit, CSP, ABAC | **CORS and OAuth/OIDC are the material gaps** (OAuth is how third-party and service-to-service auth is done); CSP is a mitigation inside XSS. |
| DevOps | Subnetting, UDP, nginx config, Kubernetes, orchestration, IaC depth, network troubleshooting | **Load balancing** and **DNS** surface in the request only inside domain names, not as topics (DNS is absent as a topic in the 157; load balancing is absent entirely). |
| Reliability | **Bulkheads, SLI/SLO/SLA, error budgets, postmortems**, failure modes (crash/hang/slow/partial/corrupt), readiness/liveness, redundancy, resilience testing | **Bulkheads, SLO/error budgets, postmortems** are senior reliability competencies and are absent from the 157. |
| Performance | Percentile analysis (p50/p95/p99), saturation, capacity planning, performance regression detection, OTel | **Percentile analysis and saturation analysis** are core performance reasoning and are only implicitly inside "Performance Fundamentals". Capacity planning sits in System Design. |
| Production | Readiness/liveness specifics, deployment monitoring, incident communication, runbook automation | Covered partly by Incident Management (Pro-011), Alerting (Pro-006) and Production Debugging (Pro-003). |
| System design | CAP/PACELC, consistency models, partitioning, sharding, replication, saga, distributed locking, quorum | **The 157 deliberately have no distributed-systems topics** (the request says "a place to collect technologies merely because they are popular" is not the goal, and the ten domains exclude distributed systems). |

## 4. Classification of every identified gap

| # | Proposed topic | Domain | Tier | Phase | Classification | Why | Overlaps |
|---|---|---|---|---|---|---|---|
| 1 | CORS & browser security model | Cybersecurity | Core | 3 | **Competency gap** | Any browser-facing API needs it; Bapas has a live CORS defect (BAPAS-05); the request omits it but its own "API Security" topic does not cover the browser origin model. | Partially inside API Security (Sec-015) and CSRF (Sec-011) |
| 2 | OAuth 2.0 & OpenID Connect flows (incl. refresh rotation) | Cybersecurity | Supporting | 3 | **Competency gap** | Standard third-party/social login and token delegation; "Session & JWT Security" does not cover the flow models (authorization code + PKCE, client credentials). | Overlaps Session & JWT (Sec-014), Session & Token (Bac-007) |
| 3 | Load balancing & health checking | DevOps & CI/CD | Supporting | 5 | **Competency gap** | Every deployed service sits behind one; Reverse Proxy (Dev-017) covers proxy config but not upstream selection, stickiness, or health-based removal. | Partial overlap Reverse Proxy |
| 4 | DNS resolution & failure modes | DevOps & CI/CD | Supporting | 5 | **Competency gap** | Names are how clients reach a service and how an outage starts; not otherwise addressed. | None |
| 5 | Bulkheads & resource isolation | Reliability Engineering | Core | 2 | **Competency gap** | The mechanism that stops one slow dependency from taking down the service; senior reliability work. Absent. | Complementary to Fault Tolerance (Rel-002) |
| 6 | SLI / SLO / SLA & error budgets | Reliability Engineering | Core | 5 | **Competency gap** | The language of production reliability decisions; absent. | Partial overlap Alerting/Metrics |
| 7 | Postmortems & incident review | Production Eng. | Supporting | 5 | **Competency gap** | Learning from incidents; absent (Incident Management covers response, not review). | Overlaps Incident Management, Incident Investigation |
| 8 | Latency percentiles (p50/p95/p99) & saturation analysis | Performance & Scalability | Core | 5 | **Competency gap** | The measurement vocabulary; "Performance Fundamentals" and "Bottleneck Identification" depend on it but do not name it. | Partial overlap Benchmarking, Bottleneck Identification |
| 9 | Property-based & fuzz testing | Testing & Quality | Supporting | 2 | **Optional extension** | Strong tool but not required for the target; TryoutSim-style parsers would benefit. | Overlaps Unit Testing |
| 10 | Test data management (fixtures, factories, seeding) | Testing & Quality | Supporting | 1 | **Competency gap** | Every DB-backed test needs it; not named. | Overlaps Database Testing, Test Isolation |
| 11 | Readiness vs liveness distinction | Production Eng. | — | — | **Already covered** by Health Checks (Pro-007) — no addition. | — | Health Checks (Pro-007) |
| 12 | MVCC, WAL, buffer pool, storage engines, DB internals | Database | — | — | **Not justified** | Deliberately out of scope per the request ("do not expand into unrelated low-level subjects"). | — |
| 13 | Replication, partitioning, sharding | Database | Advanced | — | **Not justified for this curriculum** | The author's projects are single-instance; distributed systems are explicitly not one of the ten domains. Record as documented non-goal. | Consistency & Availability Trade-offs |
| 14 | gRPC, GraphQL, API gateways | Backend | — | — | **Optional extension** | Protocol style choices; not needed to design correct APIs. | REST, API Design |
| 15 | Hexagonal, CQRS, bounded contexts | Architecture | — | — | **Already covered** (Clean Architecture / DDD / Design Patterns) | Variants of what the request lists. | — |
| 16 | Kubernetes & orchestration | DevOps | — | — | **Optional extension / not justified now** | Too heavy for a solo learner; Docker is the requested depth. | Docker, Compose |
| 17 | CAP/PACELC, consensus, sagas, distributed locks | System Design | — | — | **Not justified for this curriculum** | The request's ten domains exclude distributed systems; inclusion would be an expansion the request prohibits. | — |
| 18 | Percentile-based performance tests (load testing depth), capacity planning | Performance / System Design | — | — | **Already covered** | Load Testing (Per-011), Capacity Estimation (Sys-007). | — |

**Confirmed omissions from the *request***: **none.** The request's own bullets are all present.

**Competency gaps worth adding** (items 1, 2, 3, 4, 5, 6, 7, 8, 10) — 9 topics. **Optional extension** (9) may be added for testing depth, or kept as a reading list.

## 5. Proposed additions (not applied)

If approved, these rows would be appended to `curriculum/inventory.md` as new IDs (`Sec-025`, `Sec-026`, `Dev-020`, `Dev-021`, `Rel-018`, `Rel-019`, `Pro-013`, `Per-015`, `Tes-015`, `Tes-016`) — appended, never reordering the existing 157, with tier/phase per the table above.

## 6. Recommendation — three numbers

| # | Number | Value |
|---|---|---|
| 1 | Original explicitly specified topic count | **157** |
| 2 | Confirmed omissions from the specification | **0** |
| 3 | Recommended final curriculum size | **166** if the nine competency gaps are accepted; **157** if the decision is to honour the specification exactly. |

**My recommendation: 166.** The nine additions are not "interesting topics"; each closes a gap where a Senior Backend Engineer would be expected to operate (browser origin model, delegated auth, load balancing, DNS, bulkheads, SLOs, postmortems, latency percentiles, test data). None duplicates an existing topic; 3 of them (CORS, OAuth, bulkheads) map directly to defects or near-defects in the author's own projects.

Expanding to ~300 is **not** justified: the extra volume would come from database engine internals, distributed systems, and infrastructure that the author's own request deliberately excluded ("do not expand into unrelated low-level subjects", ten-domain list without distributed systems).

## 7. Decision needed

- Accept **166** (append 9 rows), or
- Hold **157** and record the nine as "documented competency gaps, deliberately deferred" in `curriculum/README.md`.

Either way, the existing 157 rows are untouched, and all learning materials (the full-assignment request) can start immediately; the 9 additional rows, if accepted, add only ~9 pages.
