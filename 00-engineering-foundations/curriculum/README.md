# Phase 0 — Curriculum

> Domain: [00 Engineering Foundations](../README.md) · Phase 0 in the [roadmap](../../ROADMAP.md) · **Status: Not Started** (material issued 2026-12-06)
> Supersedes [study packet v1](../study-packets/phase-0-foundations.md) as the learning path. **v1 is kept untouched** as the reference and the source record. The answers to every exercise are in [phase-0-answers.md](phase-0-answers.md).

This is the structured path through Phase 0. It teaches each topic from first principles, then deepens it, then applies it — and it separates what you *do* (exercises), what you *test* (selfchecks), and what you *record* (evidence).

## Definition of done for the phase

> I can work efficiently from the command line, manage a branch-and-commit loop, debug a failing program methodically, and record work consistently.

(ROADMAP Phase 0 exit criteria, quoted verbatim.) Every topic below exists to make one of those four true.

## How a topic is organised

Every topic document has the same sections, in the same order. Read them in order; the order is the curriculum.

| Section | What it is | Level |
|---|---|---|
| A. Learning objectives | what you will be able to do | — |
| B. Prerequisites | what to read/understand first, with links | — |
| C. Fundamentals | what it is, why it exists, what it would break — no jargon before definition | L1 |
| D. Mental models and analogies | an image per concept, and where the image stops being true | L1 |
| E. Technical deep dive | how it actually works, edge cases, trade-offs, misconceptions | L2–L3 |
| F. Worked examples (guided) | complete examples: the command, each argument, the expected output, why that output, variations | L1 → L3 |
| G. Real-world engineering applications | project source checked read-only, `file:line`, verified vs hypothetical | L4 |
| H. Guided practice | predicted-then-run steps with expected observations | L2 |
| I. Independent exercises | basic / intermediate / advanced, numbered as in v1 | L1 → L3 |
| J. Solutions | in the separate answer key | — |
| K. Self-assessment | recall plus scenarios; no answers printed | L4 |
| L. Definition of done | measurable conditions, conceptual **and** practical | — |

**Levels.** L1 Beginner (name and use it), L2 Intermediate (how the mechanism works), L3 Advanced (edge cases, failure modes, trade-offs), L4 Practical (apply it and justify the choice). A topic is worked through L1 → L4; the advanced material is never removed, only placed where it belongs.

## Learning order

The topics are numbered as in the repository's source list; the **working order** differs, because later topics use the vocabulary of earlier ones.

| Order | Topic | Priority | Notes |
|---|---|---|---|
| 1 | [4. Linux command line](topic-04-linux-command-line.md) | Core | processes, FDs, permissions, signals, pipes; vocabulary for 2 and 5 |
| 2 | [5. Shell scripting](topic-05-shell-scripting.md) | Core | exit codes, quoting, `set -e`, traps, idempotency |
| 3 | [3. Git and version control](topic-03-git-and-version-control.md) | Core, **In Progress** | graph, branch, merge → bisect, reflog, conflict; topic page exists |
| 4 | [6. Debugging methodology](topic-06-debugging-methodology.md) | Core | reproduce, hypothesise, test; uses the shell |
| 5 | [7. Error handling](topic-07-error-handling.md) | Core | retryable vs terminal; verified AgroLedger case |
| 6 | [2. Development workflow (branching, code review, change management)](topic-02-development-workflow.md) | Core | process on top of topic 3's mechanics |
| 7 | [1. Software engineering fundamentals](topic-01-software-engineering-fundamentals.md) | Core | requirements, coupling, cohesion; needs no tools |
| 8 | [10. Configuration management](topic-10-configuration-management.md) | Core | sources, precedence, startup validation; verified Raccoon Coffee case |
| 9 | [11. Environment management](topic-11-environment-management.md) | **Deep Dive** | isolation, `-I`, locks, containers |
| 10 | [8. Documentation practices](topic-08-documentation-practices.md) | Core | README, ADR, docstring, comment |
| 11 | [9. Technical problem-solving](topic-09-technical-problem-solving.md) | Core | decomposition, constraints, estimates |

Deep Dive topics outside the main order (preserved in the index, not taught in this pass):

| Topic | Priority | Scope |
|---|---|---|
| Software design principles | Deep Dive | SOLID, dependency direction, YAGNI, composition |
| Code organization | Deep Dive | module boundaries, package layout, the cost of indirection |

They are not dropped and not merged; they are the next pass, after the Core topics above.

## Three things that are kept separate

1. **Learning exercises** (section I) — make you understand and apply a concept.
2. **Automated selfchecks** — prove a *mechanically testable* behaviour reproducibly, with explicit assertions, in an isolated temp fixture, non-zero exit on failure. They exist only where the behaviour is code: Linux signals and exit codes, shell exit semantics, git bisect, config precedence, import isolation. For the conceptual topics (1, 8, 9, and parts of 2 and 6) the evidence is a **written explanation plus one demonstration you ran**; a Python selfcheck is not created just to make the topic look measurable.
3. **Learning evidence** (section L) — what you did, what you observed, what you got wrong, pasted verbatim onto the topic page created from `templates/learning-topic.md`. A box in a domain README is ticked only after that page exists.

## Exercises and answers

- Exercise numbers are the ones from packet v1 (E4.2 is the same exercise in both). The wording is retained; only the order and the level labels are new.
- **Answers are in [phase-0-answers.md](phase-0-answers.md)**, never next to an exercise. Read an answer only after attempting: it explains the correct approach, two common wrong answers, why each is wrong, and what the exercise teaches.
- Section K self-assessments are not answered in writing; discuss them, so the answer is yours.

## Evidence and status

A topic is complete when section L's boxes are all true: conceptual explanation written, a demonstration actually run, the selfcheck (where one applies) passing, and the evidence recorded on the topic page. Only then is the topic page status moved to Validated and only then is the box in `../README.md` ticked. Nothing in this curriculum is marked done; it is material, not work.

## What v1 material is kept where

This curriculum retains every v1 objective, table, trap, exercise and verified output. The mapping from v1 sections to the new documents is listed at the end of each topic document under *retained*:

| v1 topic | New document | Verified v1 outputs carried over | v1 items changed |
|---|---|---|---|
| 1 | topic-01 | requirement contrast example | selfcheck replaced by written evidence (conceptual) |
| 2 | topic-02 | `4f452ed` rebase line; `wc -l` edge | — |
| 3 | topic-03 | bisect 4-probe linear case (topic page); two v1 traps | — |
| 4 | topic-04 | WSL permission/mode/signal script; `104`/`143`; `strace` absent | F3 re-run from a clean directory; F1 `$!` trap added |
| 5 | topic-05 | `set -e` contexts; substitution failure; trap output; `printf \| wc -l` | output verified in WSL; trap table corrected |
| 6 | topic-06 | Node/Python stack traces; `let`/`var` closure | Python trace order corrected |
| 7 | topic-07 | AgroLedger mismatch shape | source lines added; cancellation example added |
| 8 | topic-08 | ADR example | selfcheck replaced by written evidence |
| 9 | topic-09 | retry estimate example (verbatim) | selfcheck replaced by written evidence |
| 10 | topic-10 | defaults→file→env example | example re-run with the file present |
| 11 | topic-11 | hijack output; venv `sys.prefix` | containerisation wording kept from the corrected version |

Anything not carried over is stated in the topic document; nothing technically important was dropped to make a topic fit.

## Building the PDFs

```bash
python curriculum/build_all.py          # generates one PDF per topic and phase-0-answers.pdf
```

Source of truth is the Markdown; the PDFs are generated and are **not** committed as learning material (regenerate them when you want to read offline). The answer key PDF is **not** generated by default — pass `--answers` when you want it.

*Curriculum index v1 · 2026-12-06 · generated from the audit at `.claude/plans/curriculum-redesign-phase-0.md` (local, not committed).*
