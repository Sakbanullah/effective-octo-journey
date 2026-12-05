# Infrastructure and DevOps

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 3 and completed in Phase 4 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend code is only useful once it is deployed, observed, and operated. This domain covers Linux administration, containers and the mechanisms underneath them, reverse proxies, CI/CD, deployment strategies, and container orchestration. Complexity is introduced progressively: Docker and CI come before Kubernetes.

**Language:** Go for tooling; shell for scripts; YAML for configuration per [language selection](../references/programming-language-selection.md).

## Prerequisites

[00 Engineering Foundations](../00-engineering-foundations/README.md) (Linux, shell). [02 Computer Networking](../02-computer-networking/README.md) (proxies, ports). [11 Reliability Engineering](../11-reliability-engineering/README.md) (deployment safety).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Linux administration (processes, systemd, users, permissions, filesystems, resource limits)
- [ ] **Core** — Shell scripting (system administration scripts: idempotent, logged, `set -euo pipefail`)
- [ ] **Core** — Container fundamentals (image layers, build context, entrypoint vs command, volumes, networking)
- [ ] **Deep Dive** — Namespaces and cgroups (isolation and resource limits; what a container actually is)
- [ ] **Core** — Docker (Dockerfile best practices, multi-stage builds, image size, healthchecks)
- [ ] **Core** — Docker networking (bridge, host, port publishing, container-to-container)
- [ ] **Core** — Reverse proxies (forwarding, timeouts, buffering, TLS termination)
- [ ] **Core** — Nginx (upstreams, load balancing, caching headers, common misconfigurations)
- [ ] **Core** — CI/CD (pipeline stages, artifacts, caching, failure handling)
- [ ] **Core** — GitHub Actions (workflows, jobs, matrix builds, secrets, permissions)
- [ ] **Core** — Deployment strategies (rolling, blue/green, canary; rollback)
- [ ] **Core** — Environment management (dev, staging, production; parity, configuration differences)
- [ ] **Deep Dive** — Infrastructure as Code (Terraform or similar; declarative resources, state)
- [ ] **Deep Dive** — Kubernetes (pods, deployments, services, configmaps/secrets, probes, resource requests/limits)
- [ ] **Deep Dive** — Container orchestration (scheduling, autoscaling, what Kubernetes adds over Compose)
- [ ] **Core** — Production troubleshooting (logs, exec, resource state, common crashloop and OOM patterns)
- [ ] **Core** — Deployment monitoring (rollout status, error rates during and after a deploy)
- [ ] **Deep Dive** — Secrets and configuration management (secret stores, injection, rotation)

## Why This Domain Matters

A service is only as good as its ability to be deployed, rolled back, and debugged in production. Most production incidents have an infrastructure-shaped component: a container killed by a limit, a proxy buffering a stream, a DNS failure in the cluster, a deploy that half-rolled out.

## When Deeper Study Becomes Worthwhile

- Namespaces and cgroups: when container behavior or limits are surprising.
- Infrastructure as Code: when manual provisioning becomes a source of drift.
- Kubernetes: after the application is containerized and its deployment layout is understood.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Infrastructure changes that are part of a project are recorded with the project.

## Project Evidence

- Raccoon Coffee: `TRUST_PROXY`-gated forwarded headers, loopback binding, graceful shutdown, Next.js rewrite to the API — the most deployment-aware of the three. [Security review](../project-case-studies/raccoon-coffee/security-review.md) §5.
- TryoutSim: single-instance lock, startup DB check, migration status check. [README](../project-case-studies/tryoutsim/README.md) §5.
- None of the three is containerized; this is a Gaps §C item.
