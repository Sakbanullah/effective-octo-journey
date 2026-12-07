# System Design & Engineering Judgment

> Part of the [curriculum](../README.md) · 14 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

The capstone: turning a vague requirement into requirements, a data model, components, capacity estimates and documented trade-offs — and analysing how the design fails. Every other domain contributes.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Sys-001 | Requirement Analysis | Core | 6 | TryoutSim and Bapas have PRDs/requirements documents; implementation-to-requirement traceability is not demonstrated. | Partially Implemented |
| Sys-002 | Functional & Non-Functional Requirements | Core | 6 | Non-goals and some NFRs are stated; NFRs are not measurable or verified. | Partially Implemented |
| Sys-003 | API Design | Core | 6 | Design decisions exist and differ between projects — the contrast is the material. | Implemented |
| Sys-004 | Database Design | Core | 6 | Design exists in each; weaknesses recorded as AGRO-01/02, BAPAS-08/09. | Needs Improvement |
| Sys-005 | Component Design | Core | 6 | Component boundaries exist; no component diagram or interface contract. | Used but Not Verified |
| Sys-006 | System Architecture Design | Core | 6 | Gawe's layered API/service/db structure is the documented architecture in source; nothing records a designed architecture. | Used but Not Verified |
| Sys-007 | Capacity Estimation | Supporting | 6 | No capacity estimate in any repo. | Not Found |
| Sys-008 | Scalability Considerations | Supporting | 6 | Single-process only. | Not Found |
| Sys-009 | Consistency & Availability Trade-offs | Supporting | 6 | No replication or partitioning decisions were made. | Not Found |
| Sys-010 | Multi-Tenant Architecture | Advanced | 6 | All five are single-tenant or single-user. | Not Found |
| Sys-011 | Event-Driven System Design | Advanced | 6 | Inventoried; no project evidence. | Not Found |
| Sys-012 | Failure Scenario Analysis | Core | 6 | Failure reviews exist in two repos (Raccoon's readiness review is the strongest) but no systematic failure-scenario matrix. | Partially Implemented |
| Sys-013 | Engineering Trade-offs | Core | 6 | Trade-offs are mentioned in docs; rarely recorded as decisions with alternatives. | Used but Not Verified |
| Sys-014 | Technical Decision Making | Core | 6 | TryoutSim records decisions in ADRs; the others decide informally with no decision log. | Partially Implemented |

**Tier mix:** Core 9 · Supporting 3 · Advanced 2.
**Phase mix:** Phase 6: 14.
**Evidence mix:** Implemented: 1 · Needs Improvement: 1 · Not Found: 5 · Partially Implemented: 4 · Used but Not Verified: 3.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on all of **01–09**. Nothing depends on it.

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `10-distributed-systems/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Once a system spans more than one machine, new failure modes appear: partial failure, partitions, clock skew, split brain. This domain covers the consistency models and coordination algorithms needed to explain real production failures, and the patterns used to build distributed systems that are *correct under those failures* — not merely working when everything is healthy.

**Language:** Go for coordination and consensus implementations per [language selection](../../references/programming-language-selection.md). Algorithm study references classic papers.

## Prerequisites

[06 Concurrency and Parallelism](../../curriculum/README.md). [02 Computer Networking](../../curriculum/README.md). [04 Database Engineering](../../curriculum/README.md) (replication and durability).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Most production incidents in distributed systems come from assumptions that hold on one machine and stop holding on more than one. Understanding partial failure, timeouts, quorums, and clocks is what separates a system that survives a network blip from one that corrupts data.

## When Deeper Study Becomes Worthwhile

- Consensus: when implementing or operating a system that depends on agreement.
- Sagas and 2PC: when a transaction must span services.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Raft experiments follow [templates/technical-experiment.md](../../templates/technical-experiment.md).

## Project Evidence

- All three are single-database applications. No evidence for replication, consensus or partial failure. [Gaps §C](../../progress.md).
- The closest lesson is AgroLedger's partial-write and read-then-act problems — single-node versions of the same reasoning. [Transactions](../../projects/case-studies/agroledger.md).

