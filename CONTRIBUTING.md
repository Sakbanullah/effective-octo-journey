# Contributing to effective-octo-journey

This repository has a single author. This document is the working contract I hold myself to so that the record stays honest and consistent across years. It covers where things go, how they are written, how they are committed, and what is never done.

## Structure rules

| Content | Location |
|---|---|
| Cross-cutting research and source indexes | `references/` |
| Domain theory and topic pages | `NN-domain-name/` |
| Runnable code for a topic | Inside that topic's page directory, or a sibling `code/` directory |
| Multi-domain engineering work | `projects/<project-name>/` |
| Benchmarks with recorded measurements | `benchmarks/<benchmark-name>/` |
| One-off investigations and failure analyses | `experiments/<experiment-name>/` |
| Scratch thinking and open questions | `notes/` |

Do not create nested Git repositories. Do not create empty placeholder directories or files to enlarge the structure. A directory earns its place when it holds real content.

## Document rules

- Substantive topic pages follow **[templates/learning-topic.md](templates/learning-topic.md)**.
- Experiments follow **[templates/technical-experiment.md](templates/technical-experiment.md)**.
- Benchmarks follow **[templates/benchmark-report.md](templates/benchmark-report.md)**.
- Loose research notes follow **[templates/research-notes.md](templates/research-notes.md)**.
- Projects follow **[templates/engineering-project.md](templates/engineering-project.md)**.
- Every claim that comes from an external source cites it.
- Every benchmark records environment and versions.
- Known limitations are documented honestly, including things I did not get to.

## Progress rules

Status labels are defined in [README §8](README.md#8-progress-tracking).

- A topic is **Not Started** until work begins.
- It moves to **In Progress** or **Revisiting** when the work actually begins, with the date recorded in the topic page.
- It moves to **Validated** only when I can independently explain the subject, implement it where applicable, test my understanding, and discuss the trade-offs. The topic page must contain the evidence: the explanation, the implementation, the test, and the trade-off discussion.
- Never mark something Validated because it was read. Never check a box on a domain README for a topic whose page does not exist.

## Engineering rules

- Prefer first-principles implementations when practical.
- Do not copy tutorial code as if it were my own; if a tutorial is adapted, say so.
- Write tests. A nontrivial implementation leaves at least one runnable check behind.
- Record runtime, compiler, and dependency versions.
- Keep examples independently runnable where practical.
- Avoid unnecessary dependencies.
- Prioritize correctness before performance.
- Document complexity where it matters.
- Document trade-offs explicitly. Avoid presenting one option as universally best.
- Never fabricate benchmark results, progress, or mastery.
- Never claim something was tested unless the test was actually run; include the output.

## Git rules

Use Conventional Commits with one of these prefixes:

| Prefix | Use |
|---|---|
| `learn` | A topic page, study notes, or understanding recorded |
| `feat` | New project code or a new capability |
| `test` | Adding or changing tests, or test infrastructure |
| `bench` | A benchmark report, script, or recorded result |
| `docs` | Repository documentation: README, ROADMAP, templates, references |
| `fix` | A correction to code, a factual error, or a broken link |
| `refactor` | Restructuring without changing behavior |

Examples:

```text
learn(database): document transaction isolation levels
feat(project): implement a basic rate limiter
test(api): add integration tests for authentication
bench(runtime): compare concurrent request handling
docs(roadmap): update database engineering progress
refactor(experiment): simplify benchmark implementation
```

Rules:

- Commit meaningful changes only. Do not create commits to maintain activity.
- Do not rewrite history that has already been shared.
- Do not amend or replace existing commits unless explicitly requested.
- Do not change the configured author or committer identity.
- Do not commit generated data, secrets, large binaries, or dependency directories; the `.gitignore` covers the common cases.
- Verify before pushing. A push is reported only from actual Git output.

## Security and privacy

Never commit credentials, tokens, private keys, `.env` files, personal data, or anything that could be used to access an account. If something sensitive is committed by accident, report it and fix it in the same change, including revoking the exposed secret where applicable.
