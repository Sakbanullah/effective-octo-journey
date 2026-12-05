# Software Architecture

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Architecture is the set of decisions that are expensive to change. This domain covers the principles and patterns that shape backend systems — separation of concerns, dependency direction, layered and modular monoliths, service boundaries, domain modeling, and the documentation of decisions — with the explicit position that architectural complexity must be justified by requirements and evidence.

**Language:** Architecture is language-independent. Examples in this domain use the language chosen for the project being discussed per [language selection](../references/programming-language-selection.md).

## Prerequisites

Phases 1 and 2. Architecture is deliberately studied after several systems have been built and have failed in specific ways, so that the choices are learned in response to observed constraints.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — SOLID principles (each principle, and the cases where it is over-applied)
- [ ] **Core** — Separation of concerns (what a boundary should separate)
- [ ] **Core** — Layered architecture (presentation, application, domain, infrastructure; typical leaks)
- [ ] **Deep Dive** — Clean Architecture (the dependency rule, use cases, costs in small services)
- [ ] **Deep Dive** — Hexagonal Architecture (ports and adapters, testability benefit)
- [ ] **Deep Dive** — Modular monolith (module boundaries, in-process integration, the default that scales far)
- [ ] **Deep Dive** — Microservices (independent deployability, the operational cost, network failure)
- [ ] **Deep Dive** — Domain-Driven Design (bounded contexts, aggregates, domain events, ubiquitous language)
- [ ] **Deep Dive** — CQRS (read/write model separation, when the split pays off)
- [ ] **Deep Dive** — Event-driven architecture (coupling and contract implications; see [07](../07-messaging-and-event-driven-systems/README.md))
- [ ] **Core** — Dependency injection (wiring, testability, the cost of frameworks)
- [ ] **Core** — Design patterns (the patterns that appear in backend code, and the ones that are just indirection)
- [ ] **Deep Dive** — Domain modeling (entities, value objects, invariants enforced in code)
- [ ] **Core** — Service boundaries (drawing them, churn, shared data, cross-boundary transactions)
- [ ] **Core** — Architectural trade-offs (recording the options, criteria, and decision)
- [ ] **Core** — Architecture Decision Records (ADRs: context, decision, consequences)

## Why This Domain Matters

Architecture determines how expensive the next feature is. The failure modes are well known: over-abstracted layers that hide nothing, microservices extracted before the domain was understood, boundaries drawn along technical rather than domain lines. This domain is about making decisions with evidence and recording them so they can be revisited honestly.

## When Deeper Study Becomes Worthwhile

- Clean/Hexagonal: when tests are hard to write because dependencies are entangled.
- Microservices: when a domain's independent scaling, deployment, or team ownership genuinely differs.
- DDD: when a domain model (not a data model) is the source of business complexity.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Every architectural decision in this repository is recorded as an ADR under the relevant project directory.

## Project Evidence

- Hexagonal Architecture: AgroLedger's `src/llm` (domain/application/infrastructure/interface) is real ports-and-adapters, and `src/ai` shows where it leaks. [Architecture](../project-case-studies/agroledger/architecture.md) §3.
- Separation of concerns: all three use Nest modules or a modular router; AgroLedger's service size is the cost of thin layering. [Architecture](../project-case-studies/agroledger/architecture.md) §2.
- Domain modeling: Raccoon Coffee's photo moderation has no transition rule; TryoutSim's session has one enforced by trigger. [Matrix](../project-case-studies/PROJECT-ENGINEERING-MATRIX.md).
