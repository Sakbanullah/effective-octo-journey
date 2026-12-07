# Testing & Quality Engineering

> Part of the [curriculum](../README.md) · 14 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Tests are the only mechanism that proves behaviour survives change; their absence is the most repeated weakness across my projects (RC-01, AGRO-10, BAPAS-11). Testing starts in Phase 1 alongside the first database-backed service. **Database Testing is Core and Phase 1** because a service whose data model is untested cannot be trusted; **Concurrent Testing stays Phase 2** because there is nothing to test concurrently until transactions and request concurrency are in play.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Tes-001 | Software Testing Fundamentals | Core | 1 | Two repos test seriously, Raccoon tests locally but ships none, two don't test at all. | Implemented |
| Tes-002 | Unit Testing | Core | 1 | AgroLedger has colocated `.check.ts` domain checks; Gawe and TryoutSim have focused unit modules. | Implemented |
| Tes-003 | Integration Testing | Core | 1 | DB-backed integration tests exist in TryoutSim (5 `*.db.test.js`) and Gawe. | Implemented |
| Tes-004 | End-to-End Testing | Core | 1 | Raccoon's e2e exists only locally; TryoutSim's is mostly API-level; Bapas has none. | Partially Implemented |
| Tes-005 | Database Testing | Core | 1 | Real DB-backed tests exist in TryoutSim and Gawe; concurrency tests in TryoutSim. | Implemented |
| Tes-006 | Mock, Stub & Fake | Core | 1 | Gawe makes doubles first-class (fake and synthetic providers). | Implemented |
| Tes-007 | Test Isolation | Core | 1 | Gawe's disposable-schema guard is strong; TryoutSim's DB tests need a live DB; Raccoon's suite isn't shipped. | Partially Implemented |
| Tes-008 | Concurrent Testing | Core | 2 | TryoutSim has explicit concurrency tests; the others do not. | Implemented |
| Tes-009 | Regression Testing | Core | 1 | No repo has a documented regression-test policy; Gawe's existing suite is the only backstop. | Partially Implemented |
| Tes-010 | Contract Testing | Supporting | 2 | No consumer/provider contract test or contract-testing tool in any of the five (index search: pact/contract). | Not Found |
| Tes-011 | Code Coverage | Supporting | 1 | No coverage tool in any of the five (index search: coverage/nyc/c8/jacoco); coverage was never measured. | Not Found |
| Tes-012 | Code Review | Core | 1 | No CODEOWNERS, PR template or review checklist in any of the five (index search). | Not Found |
| Tes-013 | Safe Refactoring | Supporting | 4 | No refactoring log or before/after test evidence in any repo. | Not Found |
| Tes-014 | Test Automation | Core | 1 | No `.github/workflows` in any of the five (index search). | Not Found |
| Tes-015 | Test Data Management: Fixtures & Factories | Supporting | 1 | Gawe uses disposable schemas and scripted providers; TryoutSim seeds fixtures in each DB test. | Partially Implemented |

**Tier mix:** Core 11 · Supporting 4 · Advanced 0.
**Phase mix:** Phase 1: 12 · Phase 2: 2 · Phase 4: 1.
**Evidence mix:** Implemented: 6 · Not Found: 5 · Partially Implemented: 4.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **01, 02**. Feeds everything — especially **07-reliability** (concurrency tests) and **06-devops** (CI runs the suite).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `12-testing-engineering/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 1 and deepened through Phase 3 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Tests are a statement about what a system is supposed to do, and the only repeatable evidence that it still does. This domain covers the levels of testing and what each level actually proves, test doubles and their limits, property-based and fuzz testing, concurrency testing, and the practice of testing in CI.

The guiding idea: a test does not prove the system works. It proves the system behaves as specified for the cases written. Knowing the difference is the point of this domain.

**Language:** The test framework of the implementation language (Go's `testing`, Rust's built-in harness, Python's `pytest`, TypeScript's `vitest`/`node:test`) per [language selection](../../references/programming-language-selection.md).

## Prerequisites

[00 Engineering Foundations](../../foundations/README.md). A language Core-level familiarity. Testing is introduced alongside the first implementation work rather than deferred.

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

Tests are the mechanism that makes change safe and refactoring possible. A codebase without meaningful tests cannot be changed with confidence, and backend systems change constantly. Equally, a test suite full of mocks that pass while production fails is worse than no suite, because it creates false confidence.

## When Deeper Study Becomes Worthwhile

- Property-based testing: when input space is large and manual cases miss it.
- Fuzzing: for parsers, protocol decoders, and untrusted input.
- Contract testing: when multiple services consume the same API.

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Tests added in this repository are named after the behavior they verify.

## Project Evidence

- TryoutSim: 27 test files including DB-backed and concurrency suites. [Database/API](../../projects/case-studies/tryoutsim.md) §5.
- AgroLedger: zero `*.spec.ts` in `src`; behavioral checks live outside the build tree in `tempoary/backend`. [Lessons](../../projects/case-studies/agroledger.md).
- Raccoon Coffee: an e2e suite that fakes the very auth component a guard test should exercise, and `backend/test/` is git-ignored. [Security review](../../projects/case-studies/raccoon-coffee.md) §7.
- Rolled-back-transaction checks (AgroLedger `sawit-flow.check.ts`) are a reusable fixture pattern.

- Gawe: ~45 pytest modules, with a dedicated module per security mechanism (`test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_consent.py`, `test_stale_tasks.py`). [Gawe backend](../../projects/case-studies/gawe.md) §7.

