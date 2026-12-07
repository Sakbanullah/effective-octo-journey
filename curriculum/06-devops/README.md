# DevOps & CI/CD

> Part of the [curriculum](../README.md) · 19 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Getting code from a commit to a running, reversible deployment. None of my five projects has CI or a Dockerfile, so this domain is mostly Phase 5 — learned by adding the missing pieces to one real service.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Dev-001 | DevOps Fundamentals | Core | 5 | No deployment, no CI, no environment automation. | Not Found |
| Dev-002 | Git Workflow & Branching Strategies | Core | 1 | Git histories only (branching is main/master, no feature-branch strategy recorded); no repository applies a workflow policy. | Used but Not Verified |
| Dev-003 | Linux Command Line for Application Operations | Core | 1 | No ops runbook, service unit or deploy script in any of the five (index search). | Not Found |
| Dev-004 | Environment & Configuration Management | Core | 1 | Gawe and Raccoon validate; AgroLedger hardcodes. | Needs Improvement |
| Dev-005 | Docker Fundamentals | Core | 5 | No Dockerfile. | Not Found |
| Dev-006 | Docker Compose | Supporting | 5 | No compose file. | Not Found |
| Dev-007 | Container Networking & Storage | Supporting | 5 | No containers used. | Not Found |
| Dev-008 | CI/CD Fundamentals | Core | 5 | No CI in any of the five. | Not Found |
| Dev-009 | GitHub Actions | Core | 5 | No `.github/workflows` in any of the five. | Not Found |
| Dev-010 | Automated Testing Pipeline | Core | 5 | Inventoried; no project evidence. | Not Found |
| Dev-011 | Build & Deployment Pipeline | Core | 5 | —. | Not Found |
| Dev-012 | Development, Staging & Production Environments | Core | 5 | Only local development exists. | Not Found |
| Dev-013 | Deployment Strategies | Supporting | 5 | —. | Not Found |
| Dev-014 | Rollback Strategies | Supporting | 5 | —. | Not Found |
| Dev-015 | Database Migration During Deployment | Supporting | 5 | Gawe runs migrations at process start and fails fast; TryoutSim and Raccoon document migration steps in deployment docs; none runs migrations as a separate, versioned deployment step. | Partially Implemented |
| Dev-016 | Infrastructure as Code Fundamentals | Advanced | 5 | —. | Not Found |
| Dev-017 | Reverse Proxy | Supporting | 5 | Raccoon Coffee ships Nginx configuration templates and a deployment README; no other repo has a proxy config. | Implemented |
| Dev-018 | Domain & DNS Fundamentals | Supporting | 5 | —. | Not Found |
| Dev-019 | TLS Certificate Management | Supporting | 5 | —. | Not Found |
| Dev-020 | Load Balancing & Health Checking | Supporting | 5 | No load balancer; Raccoon ships one Nginx upstream config as an example. | Partially Implemented |
| Dev-021 | DNS Resolution & Failure Modes | Supporting | 5 | No DNS configuration or failure handling in any of the five. | Not Found |

**Tier mix:** Core 10 · Supporting 10 · Advanced 1.
**Phase mix:** Phase 1: 3 · Phase 5: 18.
**Evidence mix:** Implemented: 1 · Needs Improvement: 1 · Not Found: 16 · Partially Implemented: 2 · Used but Not Verified: 1.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **04-testing** (a pipeline needs tests) and **Phase 0** (shell). Independent of application architecture.

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `14-infrastructure-and-devops/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 3 and completed in Phase 4 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend code is only useful once it is deployed, observed, and operated. This domain covers Linux administration, containers and the mechanisms underneath them, reverse proxies, CI/CD, deployment strategies, and container orchestration. Complexity is introduced progressively: Docker and CI come before Kubernetes.

**Language:** Go for tooling; shell for scripts; YAML for configuration per [language selection](../../references/programming-language-selection.md).

## Prerequisites

[00 Engineering Foundations](../../foundations/README.md) (Linux, shell). [02 Computer Networking](../../curriculum/README.md) (proxies, ports). [11 Reliability Engineering](../../curriculum/README.md) (deployment safety).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

A service is only as good as its ability to be deployed, rolled back, and debugged in production. Most production incidents have an infrastructure-shaped component: a container killed by a limit, a proxy buffering a stream, a DNS failure in the cluster, a deploy that half-rolled out.

## When Deeper Study Becomes Worthwhile

- Namespaces and cgroups: when container behavior or limits are surprising.
- Infrastructure as Code: when manual provisioning becomes a source of drift.
- Kubernetes: after the application is containerized and its deployment layout is understood.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Infrastructure changes that are part of a project are recorded with the project.

## Project Evidence

- Raccoon Coffee: `TRUST_PROXY`-gated forwarded headers, loopback binding, graceful shutdown, Next.js rewrite to the API — the most deployment-aware of the three. [Security review](../../projects/case-studies/raccoon-coffee.md) §5.
- TryoutSim: single-instance lock, startup DB check, migration status check. [README](../../projects/case-studies/tryoutsim.md) §5.
- None of the three is containerized; this is a Gaps §C item.

