# Software Architecture & Design

> Part of the [curriculum](../README.md) · 14 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

How to keep a backend maintainable as it grows: boundaries, dependency direction, domain models, and when a pattern earns its cost. This domain is deliberately late (Phase 4) because architecture decisions are only defensible after systems have failed in specific ways.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Arc-001 | Separation of Concerns | Core | 4 | Gawe shows real layers; AgroLedger puts domain and persistence in the same class. | Partially Implemented |
| Arc-002 | SOLID Principles | Core | 4 | Ports-and-adapters in AgroLedger's llm module and Gawe's provider Protocol are SOLID-shaped; no deliberate application of the principles is documented or tested. | Used but Not Verified |
| Arc-003 | Dependency Injection | Core | 4 | Two NestJS projects use the framework container; Gawe injects collaborators by constructor for testability. | Implemented |
| Arc-004 | Layered Architecture | Core | 4 | Two layers exist; TryoutSim's router is shared (TS-04/global), limiting the boundaries. | Partially Implemented |
| Arc-005 | Modular Architecture | Core | 4 | Both Nest apps are modular by framework convention; the module map is not documented anywhere. | Partially Implemented |
| Arc-006 | Clean Architecture | Supporting | 4 | Only the LLM layer follows ports-and-adapters; the rest of each app does not. | Used but Not Verified |
| Arc-007 | Domain Modeling | Core | 4 | TryoutSim has explicit domain modules; AgroLedger has sale-status helpers; Raccoon has no state machine for moderation. | Needs Improvement |
| Arc-008 | Domain-Driven Design Fundamentals | Supporting | 4 | Domain concepts exist as modules/helpers, not as aggregates, repositories or ubiquitous language in the DDD sense. | Used but Not Verified |
| Arc-009 | Design Patterns | Core | 4 | Patterns are used without being named in docs, so their application is not verified as intended. | Used but Not Verified |
| Arc-010 | Modular Monolith | Supporting | 4 | Both Nest apps are single deployables with module boundaries; nobody has documented the module graph or its contracts. | Used but Not Verified |
| Arc-011 | Event-Driven Architecture | Advanced | 6 | No domain events, outbox or pub/sub in any of the five. | Not Found |
| Arc-012 | Microservices Fundamentals | Advanced | 6 | All five are single services. | Not Found |
| Arc-013 | Refactoring & Technical Debt | Core | 4 | All five carry debt informally (unbuilt checks, an uncommitted test suite, temporary directories, a technical-debt document). | Partially Implemented |
| Arc-014 | Architecture Decision Records (ADR) | Core | 4 | TryoutSim has an ADR directory with several decisions; no other repo records decisions as ADRs. | Partially Implemented |

**Tier mix:** Core 9 · Supporting 3 · Advanced 2.
**Phase mix:** Phase 4: 12 · Phase 6: 2.
**Evidence mix:** Implemented: 1 · Needs Improvement: 1 · Not Found: 2 · Partially Implemented: 5 · Used but Not Verified: 5.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **01, 02** (a service to architect) and **Phase 2** failures. Feeds **10-system-design**.

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `09-software-architecture/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Architecture is the set of decisions that are expensive to change. This domain covers the principles and patterns that shape backend systems — separation of concerns, dependency direction, layered and modular monoliths, service boundaries, domain modeling, and the documentation of decisions — with the explicit position that architectural complexity must be justified by requirements and evidence.

**Language:** Architecture is language-independent. Examples in this domain use the language chosen for the project being discussed per [language selection](../../references/programming-language-selection.md).

## Prerequisites

Phases 1 and 2. Architecture is deliberately studied after several systems have been built and have failed in specific ways, so that the choices are learned in response to observed constraints.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Architecture determines how expensive the next feature is. The failure modes are well known: over-abstracted layers that hide nothing, microservices extracted before the domain was understood, boundaries drawn along technical rather than domain lines. This domain is about making decisions with evidence and recording them so they can be revisited honestly.

## When Deeper Study Becomes Worthwhile

- Clean/Hexagonal: when tests are hard to write because dependencies are entangled.
- Microservices: when a domain's independent scaling, deployment, or team ownership genuinely differs.
- DDD: when a domain model (not a data model) is the source of business complexity.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Every architectural decision in this repository is recorded as an ADR under the relevant project directory.

## Project Evidence

- Hexagonal Architecture: AgroLedger's `src/llm` (domain/application/infrastructure/interface) is real ports-and-adapters, and `src/ai` shows where it leaks. [Architecture](../../projects/case-studies/agroledger.md) §3.
- Separation of concerns: all three use Nest modules or a modular router; AgroLedger's service size is the cost of thin layering. [Architecture](../../projects/case-studies/agroledger.md) §2.
- Domain modeling: Raccoon Coffee's photo moderation has no transition rule; TryoutSim's session has one enforced by trigger. [Matrix](../../projects/README.md).

### From `01-programming-languages-and-runtimes/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 2 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend services are programs running on a runtime. The runtime determines how concurrency works, how memory is allocated and reclaimed, what pauses occur, and what the cost of the next abstraction is. This domain builds the model needed to explain behavior that the language's syntax does not show.

The **languages studied** are chosen per the [language selection research](../../references/programming-language-selection.md): Go and Rust as the primary service and systems languages, with Python and TypeScript where the roadmap uses them, and C for reading real systems and database implementations.

## Prerequisites

[00 Engineering Foundations](../../foundations/README.md). A Core-level familiarity with at least one of Go or Rust.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Most mysterious backend failures trace to the runtime: a GC pause showing up in p99, a buffer that grows because a goroutine never exits, a request blocked because an event loop was busy with a CPU-bound task, a thread pool exhausted by synchronous calls. Without a runtime model, these become folklore instead of explanations.

## When Deeper Study Becomes Worthwhile

- GC internals: when tail latency matters or heap growth is the observed symptom.
- Scheduler internals: when concurrency does not scale as expected.
- Profiling: as soon as the first performance measurement is taken; profiling and metrics belong together.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md).

## Project Evidence

- All three projects are Node.js services. None records event-loop behavior, GC or allocation measurements. [Gaps §C](../../progress.md).
- Money computed in JavaScript `Number` in AgroLedger (`reports.calculator.ts`) is a concrete reason to study numeric representation. [AgroLedger db](../../projects/case-studies/agroledger.md) §6.

- **First Python runtime evidence: Gawe.** FastAPI sync `def` handlers on an AnyIO thread pool, a blocking PyMySQL driver, a `ThreadPoolExecutor` used only for network I/O (the GIL is irrelevant to it). This is the concrete case for the event loop, scheduler and thread-pool topics below. [Gawe backend](../../projects/case-studies/gawe.md) §3.

