# Engineering Foundations

> Part of the [Backend Engineering Lab](../README.md). Phase 0 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

This domain establishes the working loop everything else depends on: how I use Git, how I work on Linux and the command line, how I handle errors and configuration, how I debug, and how I record what I learn. Nothing here is glamorous, but every later domain is harder without it.

## Prerequisites

None. This is the starting domain.

## Priority Classification

Every topic below carries a priority badge. Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

- **Core** — needed every day, build first.
- **Deep Dive** — studied deeply once a real problem demands it.
- **Advanced Exploration** — approached after the Core prerequisites.
- **Optional** — only if a specific need arises.

## Topics

- [ ] **Core** — Software engineering fundamentals (requirements, design, modularity, coupling, cohesion)
- [ ] **Core** — Development workflow (branching, code review, change management)
- [ ] **Core** — Git and version control (commit hygiene, history manipulation, conflict resolution, bisect, reflog) — [topic page](git-workflow/README.md), **In Progress**, bisect/reflog/conflict reproduced
- [ ] **Core** — Linux command-line fundamentals (files, processes, permissions, pipes, signals, `strace`/`lsof`/`ss`)
- [ ] **Core** — Shell scripting fundamentals (quoting, exit codes, `set -euo pipefail`, traps, idempotency)
- [ ] **Core** — Debugging methodology (reproduce, isolate, hypothesize, test, observe; the scientific method applied to bugs)
- [ ] **Core** — Error handling (failure propagation, error types, context, retryable vs terminal failures)
- [ ] **Deep Dive** — Software design principles (SOLID, dependency direction, YAGNI, composition)
- [ ] **Deep Dive** — Code organization (module boundaries, package layout, the cost of indirection)
- [ ] **Core** — Documentation practices (READMEs, decision records, API docs, docstrings that earn their place)
- [ ] **Core** — Technical problem-solving (decomposition, constraint analysis, estimation)
- [ ] **Core** — Configuration management (config sources, precedence, validation at startup)
- [ ] **Deep Dive** — Environment management (tool versions, reproducibility, containerized dev environments)

**Learning path: [curriculum/](curriculum/README.md).** One document per topic, taught from first principles (L1 → L4), with guided examples, exercises, a separate [answer key](curriculum/phase-0-answers.md), and a written definition of done. Generated PDFs: `python curriculum/build_all.py` (answer key with `--answers`). Exercise numbers are the v1 numbers.

**Study packet v1 (reference):** [phase-0-foundations.pdf](study-packets/phase-0-foundations.pdf), source [study-packets/phase-0-foundations.md](study-packets/phase-0-foundations.md). Kept untouched as the source record, superseded as the learning path by `curriculum/`; it contains no solutions.

## Why This Domain Matters

A fast, reliable working loop is what makes the rest of the roadmap possible. Debugging methodology, in particular, is a Core skill that is often listed as if it were obvious. It is not: "add a print statement and change things until the test passes" is the default, and it is the cause of most lost time in software engineering.

## When Deeper Study Becomes Worthwhile

- Git: when branching strategy starts to matter for a real project.
- Debugging: when I face a failure that is not reproducible on demand (intermittent concurrency, data corruption, memory growth).
- Error handling: when a service needs to decide correctly between retrying, failing fast, and degrading.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). When a topic begins, record the date and move it from Not Started to In Progress or Revisiting.

## Project Evidence

- Configuration management: Raccoon Coffee validates configuration **before** the framework boots (`backend/src/main.ts` `validateConfig`). [Case study](../project-case-studies/raccoon-coffee/README.md).
- Error handling: AgroLedger relies on Nest defaults with no exception filter; TryoutSim has a closed error registry (`backend/src/errors.js`). [Gaps §B](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
