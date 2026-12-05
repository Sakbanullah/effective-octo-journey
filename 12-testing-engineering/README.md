# Testing Engineering

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 1 and deepened through Phase 3 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Tests are a statement about what a system is supposed to do, and the only repeatable evidence that it still does. This domain covers the levels of testing and what each level actually proves, test doubles and their limits, property-based and fuzz testing, concurrency testing, and the practice of testing in CI.

The guiding idea: a test does not prove the system works. It proves the system behaves as specified for the cases written. Knowing the difference is the point of this domain.

**Language:** The test framework of the implementation language (Go's `testing`, Rust's built-in harness, Python's `pytest`, TypeScript's `vitest`/`node:test`) per [language selection](../references/programming-language-selection.md).

## Prerequisites

[00 Engineering Foundations](../00-engineering-foundations/README.md). A language Core-level familiarity. Testing is introduced alongside the first implementation work rather than deferred.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Unit testing (scope, speed, isolation, naming tests after behavior)
- [ ] **Core** — Integration testing (real dependencies: a real database, real HTTP server)
- [ ] **Core** — End-to-end testing (the full path from client to database and back; cost and flakiness)
- [ ] **Core** — Contract testing (what a service promises a consumer, and enforcing it)
- [ ] **Core** — API testing (status codes, headers, bodies, auth, negative cases)
- [ ] **Core** — Database testing (transactions in tests, migrations, fixtures, isolation between tests)
- [ ] **Core** — Test doubles (mocks, stubs, fakes, spies; when each is appropriate)
- [ ] **Deep Dive** — Mocking and stubbing (what a mock proves and what it conceals; mocks working against the wrong contract)
- [ ] **Deep Dive** — Property-based testing (properties, generators, shrinking, finding inputs the author did not think of)
- [ ] **Deep Dive** — Fuzz testing (coverage-guided fuzzing for parsers, protocol code, input boundaries)
- [ ] **Core** — Concurrency testing (race detector, stress tests, deterministic scheduling)
- [ ] **Core** — Regression testing (every fixed bug leaves a test)
- [ ] **Deep Dive** — Load testing (measuring behavior under load, not just latency at idle)
- [ ] **Core** — Security testing (authorization tests, boundary input, injection cases)
- [ ] **Core** — Test isolation (tests independent of order, of shared state, of leftover data)
- [ ] **Core** — Test data management (fixtures, factories, seeded data, data that does not leak between runs)
- [ ] **Core** — CI test automation (running the suite on every change, failure visibility, cache and time budget)

## Why This Domain Matters

Tests are the mechanism that makes change safe and refactoring possible. A codebase without meaningful tests cannot be changed with confidence, and backend systems change constantly. Equally, a test suite full of mocks that pass while production fails is worse than no suite, because it creates false confidence.

## When Deeper Study Becomes Worthwhile

- Property-based testing: when input space is large and manual cases miss it.
- Fuzzing: for parsers, protocol decoders, and untrusted input.
- Contract testing: when multiple services consume the same API.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Tests added in this repository are named after the behavior they verify.

## Project Evidence

- TryoutSim: 27 test files including DB-backed and concurrency suites. [Database/API](../project-case-studies/tryoutsim/database-and-api.md) §5.
- AgroLedger: zero `*.spec.ts` in `src`; behavioral checks live outside the build tree in `tempoary/backend`. [Lessons](../project-case-studies/agroledger/lessons-learned.md).
- Raccoon Coffee: an e2e suite that fakes the very auth component a guard test should exercise, and `backend/test/` is git-ignored. [Security review](../project-case-studies/raccoon-coffee/security-review.md) §7.
- Rolled-back-transaction checks (AgroLedger `sawit-flow.check.ts`) are a reusable fixture pattern.

- Gawe: ~45 pytest modules, with a dedicated module per security mechanism (`test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_consent.py`, `test_stale_tasks.py`). [Gawe backend](../project-case-studies/gawe/backend-engineering.md) §7.
