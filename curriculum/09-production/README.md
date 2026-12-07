# Production Engineering & Observability

> Part of the [curriculum](../README.md) · 12 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Operating a service in production. **Backup Strategy (operating procedure) is Core and distinct from Database Backup & Recovery** (Dat-015): that topic is the database-side mechanics of taking and restoring a dump; this one is the operational policy — schedule, retention, off-host storage, restore drills, and the runbook an on-call engineer follows. Raccoon Coffee's `BACKUP.md` (a tested-restore procedure) is the only evidence in the five repos, and it is documentation, not automation.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Pro-001 | Production Environment Management | Core | 5 | No production deployment exists for any of the five. | Not Found |
| Pro-002 | Application Deployment | Core | 5 | Raccoon Coffee ships deployment configuration (systemd unit example, env example, README); no repo is actually deployed. | Partially Implemented |
| Pro-003 | Production Debugging | Core | 5 | No incident record, no production access. | Not Found |
| Pro-004 | Log Aggregation | Supporting | 5 | —. | Not Found |
| Pro-005 | Application Monitoring | Core | 5 | Inventoried; no project evidence. | Not Found |
| Pro-006 | Alerting | Core | 5 | No alert rules anywhere. | Not Found |
| Pro-007 | Health Checks | Core | 5 | Four repos have a health endpoint. | Implemented |
| Pro-008 | Resource Monitoring | Supporting | 5 | —. | Not Found |
| Pro-009 | Backup Strategy | Core | 5 | Operating procedure for backups: Raccoon Coffee has a tested-restore procedure; none is automated or scheduled in any repo. | Partially Implemented |
| Pro-010 | Disaster Recovery | Supporting | 5 | —. | Not Found |
| Pro-011 | Incident Management | Supporting | 5 | —. | Not Found |
| Pro-012 | Production Maintenance | Supporting | 5 | —. | Not Found |
| Pro-013 | Postmortems & Incident Review | Supporting | 5 | Raccoon ships a deployment-readiness review and Gawe a decisions log; neither is a postmortem process. | Not Found |

**Tier mix:** Core 7 · Supporting 6 · Advanced 0.
**Phase mix:** Phase 5: 13.
**Evidence mix:** Implemented: 1 · Not Found: 10 · Partially Implemented: 2.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **06** (deployment) and **07** (reliability). Feeds **10-system-design**.

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `13-performance-and-observability/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 2 and deepened in Phase 4 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

A backend service cannot be operated without knowing what it is doing. This domain covers the three pillars of observability (logs, metrics, traces), the profiling tools that explain where CPU and memory go, and the benchmarking and load-testing discipline that makes performance claims mean something. The operating rule is: measure before optimizing, identify the bottleneck, change one thing, measure again.

**Language:** Instrumentation in Go with OpenTelemetry per [language selection](../../references/programming-language-selection.md). Profiling with the runtime's own tools (`pprof`, `perf`).

## Prerequisites

[01 Programming Languages and Runtime Internals](../../curriculum/README.md) for profiling. [06 Concurrency and Parallelism](../../curriculum/README.md). [12 Testing Engineering](../../curriculum/README.md).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Without observability, failures are diagnosed by guessing, and performance is discussed in opinions. Profiles and traces convert questions about production behavior into evidence. This domain also makes every other domain's claims checkable.

## When Deeper Study Becomes Worthwhile

- Distributed tracing: as soon as more than one service participates in a request.
- Profiling: the moment a performance improvement is desired.
- Capacity planning: before the first traffic increase.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Every profiling session or load test that informs a decision is recorded as a benchmark report using [templates/benchmark-report.md](../../templates/benchmark-report.md) — never as a number without its environment and method.

## Project Evidence

- **No project has metrics or tracing.** This is the clearest cross-project gap ([Gaps §C](../../progress.md)).
- AgroLedger's `rowsUntil` loads the whole ledger into memory; the CSV cursor is a confirmed pagination defect. [Transactions](../../projects/case-studies/agroledger.md) §5 — a good first benchmark target.

- Gawe has request-id passthrough and error logging but no metrics or tracing; it is also the only project that bounds a whole run with a global deadline. [Gawe backend](../../projects/case-studies/gawe.md) §6.

