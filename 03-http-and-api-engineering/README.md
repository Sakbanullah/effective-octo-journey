# HTTP and API Engineering

> Part of the [Backend Engineering Lab](../README.md). Phase 1 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

This is the domain closest to daily backend work: turning HTTP requests into correct, secure, observable, maintainable responses. It covers the request lifecycle, API contract design, input validation, authentication and authorization, rate limiting, and the protocol-level choices (REST, gRPC, GraphQL) that determine how a service is consumed.

**Language:** Go for service and middleware implementation; TypeScript where the [language selection](../references/programming-language-selection.md) calls for it. gRPC is explored in Go.

## Prerequisites

[02 Computer Networking](../02-computer-networking/README.md), especially HTTP semantics and TLS. [00 Engineering Foundations](../00-engineering-foundations/README.md).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

### Fundamentals

- [ ] **Core** — HTTP fundamentals (methods, status codes, headers, caching semantics, content negotiation, conditional requests)
- [ ] **Core** — Request lifecycle (accept, parse, route, middleware, handler, serialize, write, connection reuse)
- [ ] **Core** — Middleware (composition, ordering, panic recovery, request context, cross-cutting concerns)
- [ ] **Core** — Input validation (validation at the boundary, schema validation, rejecting early, errors that are safe to return)
- [ ] **Core** — Serialization and deserialization (JSON, encoding rules, strictness, large payloads)
- [ ] **Deep Dive** — Request context (deadlines, cancellation, values; what belongs in context and what does not)

### API Design

- [ ] **Core** — REST API design (resources, actions, status codes, error bodies, naming)
- [ ] **Core** — API contracts (the API as a promise; how a contract is documented and enforced)
- [ ] **Core** — Pagination (offset, cursor, keyset; trade-offs under concurrent writes)
- [ ] **Core** — Filtering and sorting (query design, index implications)
- [ ] **Core** — Idempotency (idempotency keys, safe retries, duplicate prevention)
- [ ] **Core** — API versioning (URI, header, media type; backward compatibility)
- [ ] **Deep Dive** — Rate limiting (algorithms: fixed window, sliding window, token bucket, leaky bucket; where the limiter lives)
- [ ] **Deep Dive** — GraphQL (queries, mutations, N+1, complexity limits, when it solves a real problem)
- [ ] **Deep Dive** — gRPC (protocol buffers, streaming, deadlines, status codes, proxy support)
- [ ] **Optional** — API gateways (routing, aggregation, the cost of an extra hop)

### Security and Delivery

- [ ] **Core** — Authentication (password, token, session — how the server identifies the caller)
- [ ] **Core** — Authorization (RBAC/ABAC, ownership checks, doing the check on every resource access)
- [ ] **Core** — API security (input trust, resource-level authorization, mass assignment, enumeration)
- [ ] **Core** — API documentation (OpenAPI, generated vs hand-written, keeping docs and code in sync)
- [ ] **Core** — API testing (contract tests, integration tests against a real server, negative cases)

## Why This Domain Matters

This is where most backend bugs and security issues live. An API is judged by how it behaves at its boundaries, under failure, and when a caller sends something the author did not expect.

## When Deeper Study Becomes Worthwhile

- gRPC vs REST: when service-to-service performance and schema evolution matter.
- GraphQL: when many clients need different views of the same data and HTTP round-trips are the cost.
- Idempotency: as soon as an API exposes writes that clients will retry.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md).

## Project Evidence

- Middleware: Raccoon Coffee's `JwtAuthGuard` also enforces CSRF — a guard doing two jobs. [Security review](../project-case-studies/raccoon-coffee/security-review.md) §3.
- Request lifecycle / server-owned state: TryoutSim validates a client-sent time but ignores it; the server clock wins. [Exam workflow](../project-case-studies/tryoutsim/exam-workflow.md).
- Pagination: AgroLedger's CSV export mixes keyset keys — a confirmed defect to study. [Transactions](../project-case-studies/agroledger/transactions-and-concurrency.md) §5.
- Idempotency: AgroLedger `paySettlement` retry, TryoutSim autosave upsert.

- Middleware: Gawe's CSRF and DB-session middleware order (security before resource acquisition) and a 500 handler that is invoked twice by Starlette's two exception layers. [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §1.
- Input validation: Gawe uses Pydantic `ConfigDict(extra="forbid")` and bounded `Field(max_length=50)` on request models.
