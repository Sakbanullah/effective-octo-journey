# Backend Engineering

> Part of the [curriculum](../README.md) · 14 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

The domain closest to daily work: turning an HTTP request into a correct, validated, authenticated, observable response, and organising the code that does it. My five projects cover the full range from a hand-written HTTP server (TryoutSim) to NestJS and FastAPI, which is why the evidence here is rich.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Bac-001 | HTTP Fundamentals & Request Lifecycle | Core | 1 | Three framework-based, one hand-written HTTP server (TryoutSim) — the strongest evidence for the request lifecycle. | Implemented |
| Bac-002 | REST API Design | Core | 1 | Five REST surfaces; Raccoon Coffee and TryoutSim have explicit envelopes, AgroLedger uses Nest defaults (AGRO-07). | Implemented |
| Bac-003 | API Validation & Error Handling | Core | 1 | Global validation pipes exist in AgroLedger/Raccoon/Gawe; error contracts exist in TryoutSim/Gawe; Bapas returns raw `err.message`. | Needs Improvement |
| Bac-004 | Middleware & Interceptors | Core | 1 | Four independent middleware patterns; Gawe's ordering of middleware is the most explicit. | Implemented |
| Bac-005 | Business Logic Organization | Core | 1 | Layerings range from explicit api/services/db layers (Gawe) and Nest modules (AgroLedger, Raccoon) to one shared router (TryoutSim). | Partially Implemented |
| Bac-006 | Authentication & Authorization | Core | 1 | The full range: none → deliberate none → flawed JWT → hardened JWT. | Needs Improvement |
| Bac-007 | Session & Token Management | Core | 1 | Three designs, three different weaknesses. | Needs Improvement |
| Bac-008 | File Upload & Processing | Supporting | 1 | Raccoon Coffee validates upload bytes; Bapas stores and serves unvalidated uploads; AgroLedger validates declared MIME only. | Needs Improvement |
| Bac-009 | Background Jobs | Core | 2 | Gawe has task lifecycle, heartbeat and reaping; TryoutSim has generation jobs. | Implemented |
| Bac-010 | External API Integration | Core | 2 | Outbound HTTP with timeouts and provider-specific adapters. | Implemented |
| Bac-011 | Webhooks | Supporting | 2 | No inbound webhook endpoint in any repo. | Not Found |
| Bac-012 | API Versioning | Supporting | 1 | No versioned API path or header in any of the five. | Not Found |
| Bac-013 | API Documentation | Supporting | 1 | Gawe ships a DRAFT OpenAPI contract; Bapas has an API reference document; no repo has a generated, tested spec. | Partially Implemented |
| Bac-014 | Backend Application Configuration | Core | 1 | Gawe and Raccoon validate config and fail fast; AgroLedger hardcodes; TryoutSim's loopback guard is bypassable. | Needs Improvement |

**Tier mix:** Core 10 · Supporting 4 · Advanced 0.
**Phase mix:** Phase 1: 11 · Phase 2: 3.
**Evidence mix:** Implemented: 5 · Needs Improvement: 5 · Not Found: 2 · Partially Implemented: 2.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **01-database** (persistence) and **Phase 0**. Feeds **04-testing** (you test what the backend does) and **07-reliability** (what happens when requests fail).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `03-http-and-api-engineering/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 1 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

This is the domain closest to daily backend work: turning HTTP requests into correct, secure, observable, maintainable responses. It covers the request lifecycle, API contract design, input validation, authentication and authorization, rate limiting, and the protocol-level choices (REST, gRPC, GraphQL) that determine how a service is consumed.

**Language:** Go for service and middleware implementation; TypeScript where the [language selection](../../references/programming-language-selection.md) calls for it. gRPC is explored in Go.

## Prerequisites

[02 Computer Networking](README.md), especially HTTP semantics and TLS. [00 Engineering Foundations](../../foundations/README.md).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

This is where most backend bugs and security issues live. An API is judged by how it behaves at its boundaries, under failure, and when a caller sends something the author did not expect.

## When Deeper Study Becomes Worthwhile

- gRPC vs REST: when service-to-service performance and schema evolution matter.
- GraphQL: when many clients need different views of the same data and HTTP round-trips are the cost.
- Idempotency: as soon as an API exposes writes that clients will retry.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md).

## Project Evidence

- Middleware: Raccoon Coffee's `JwtAuthGuard` also enforces CSRF — a guard doing two jobs. [Security review](../../projects/case-studies/raccoon-coffee.md) §3.
- Request lifecycle / server-owned state: TryoutSim validates a client-sent time but ignores it; the server clock wins. [Exam workflow](../../projects/case-studies/tryoutsim.md).
- Pagination: AgroLedger's CSV export mixes keyset keys — a confirmed defect to study. [Transactions](../../projects/case-studies/agroledger.md) §5.
- Idempotency: AgroLedger `paySettlement` retry, TryoutSim autosave upsert.

- Middleware: Gawe's CSRF and DB-session middleware order (security before resource acquisition) and a 500 handler that is invoked twice by Starlette's two exception layers. [Gawe backend](../../projects/case-studies/gawe.md) §1.
- Input validation: Gawe uses Pydantic `ConfigDict(extra="forbid")` and bounded `Field(max_length=50)` on request models.

### From `02-computer-networking/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 1 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Every backend service is a program that reads bytes off a socket, does something with them, and writes bytes back. This domain builds the understanding of what happens between the client's request and the server's handler: addressing, transport, encryption, framing, connection lifecycle, and the protocols layered on top.

**Language:** Go is used to build the protocol experiments (tracing handshakes, observing DNS, building a proxy) per [language selection](../../references/programming-language-selection.md). Reference behavior is checked against `tcpdump`, `openssl s_client`, `dig`, and `curl`.

## Prerequisites

[00 Engineering Foundations](../../foundations/README.md), especially Linux command-line fundamentals and shell scripting.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Latency, timeouts, connection failures, and TLS errors are the most common "it works on my machine" problems. They cannot be diagnosed by reading application code. Traffic capture, the TCP state machine, and TLS errors are part of everyday backend diagnosis.

## When Deeper Study Becomes Worthwhile

- Congestion control: when throughput over the internet is the bottleneck rather than the service.
- HTTP/3 and QUIC: when load time matters and TCP head-of-line blocking is the measured problem.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md).

## Project Evidence

- Raccoon Coffee binds loopback, trusts `X-Forwarded-For` only behind a configured proxy, and expects Nginx. [Security review](../../projects/case-studies/raccoon-coffee.md) §5.
- AgroLedger's LLM transport resolves and pins DNS addresses (SSRF defence). [API/security](../../projects/case-studies/agroledger.md) §4.

### From `07-messaging-and-event-driven-systems/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend systems increasingly communicate by messages and events rather than synchronous calls. This domain covers queues, brokers, delivery guarantees, retries, ordering, consumers, and the patterns that make event-driven systems correct (outbox, idempotent consumers, deduplication).

**Language:** Kafka and RabbitMQ are studied as production systems in Java/JVM ecosystems; message-producing and consuming code is written in Go per [language selection](../../references/programming-language-selection.md).

## Prerequisites

[06 Concurrency and Parallelism](../../curriculum/README.md). [04 Database Engineering](../../curriculum/README.md) for the transactional outbox. [11 Reliability Engineering](../../curriculum/README.md) for retry semantics.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Event-driven systems trade one set of failures (timeouts) for another (duplicates, ordering violations, lost events). The patterns in this domain exist specifically to handle those new failure modes, and are frequently skipped by teams that adopt a broker without adopting the patterns.

## When Deeper Study Becomes Worthwhile

- Outbox: as soon as a service changes state and emits an event.
- Event sourcing: when audit history and replay are genuine requirements.
- Exactly-once: only after understanding why it cannot be assumed across systems.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md).

## Project Evidence

- No project emits events or uses a broker. TryoutSim's `Notification` table is the closest structure and is a natural target for an outbox experiment. [Gaps §C](../../progress.md).

