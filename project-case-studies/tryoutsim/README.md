# TryoutSim — Engineering Case Study

> Part of the [Backend Engineering Lab](../README.md) · Source: `D:\tryoutsim` (local checkout, **~30 modified files uncommitted**, see §4) · GitHub: <https://github.com/Sakbanullah/tryoutsim>
> Inspected: 2026-12-05. Read-only; nothing in the project was changed.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary, git state |
| [exam-workflow.md](exam-workflow.md) | The exam workflow traced stage by stage, with the holes |
| [database-and-api.md](database-and-api.md) | PostgreSQL schema, raw SQL guards, API layer, errors |
| [lessons-learned.md](lessons-learned.md) | Strengths, weaknesses, links to learning topics |

---

## 1. Purpose

TryoutSim is a local exam-practice application for Indonesian CPNS (civil-service) tryouts. It stores examination configurations, question packages, competency taxonomies and question banks, runs timed exam sessions, saves answers, scores submissions against frozen answer keys and thresholds, and shows results with per-subtest and per-competency breakdowns. It also has an AI question-generation pipeline (provider configuration, generation jobs, validation of generated questions).

Architecture is explicitly local-first: single user, single OS account, loopback binding, PostgreSQL, Node.js with no framework — `node:http` plus a small hand-written router.

## 2. Stack (verified)

| Layer | Technology | Evidence |
|---|---|---|
| Language | JavaScript (ESM), JSDoc types | `backend/src/**/*.js` |
| Runtime | Node.js, native `node:http`, native `fetch` | `src/http/server.js` |
| Framework | None — hand-written router and validation | `src/http/router.js`, `src/domain/validate.js` |
| ORM | Prisma 7 (`@prisma/client` + `@prisma/adapter-pg`) | `backend/package.json` |
| Database | PostgreSQL 18 | `prisma/schema.prisma` header |
| Migrations | Two migrations, the second mostly hand-written SQL | `prisma/migrations/` |
| Tests | `node:test`-style suites in `backend/test/` (27 files) | `backend/test/` |
| Frontend | Next.js app in `frontend/` (not inspected) | — |

## 3. Scope of inspection

Inspected: `backend/src/` (routes, repositories, domain, db, http, secrets, prompts), `backend/prisma/schema.prisma`, both migrations, `backend/test/` file list, `backend/main.js`, and the project's own documentation under `docs/` — read as **claims** and checked against source where they mattered.

Not inspected: the frontend, the generation runner in depth, actual runtime behavior, the database.

## 4. Git state

`git status --porcelain` shows roughly 30 modified files, mixing source (`backend/src/routes/index.js`, `backend/src/domain/question-validation.js`, `backend/src/repositories/question-validation.js`, `backend/test/d4-db.test.js`, `backend/scripts/refill-bank.js`) and documentation (`docs/AUDIT.md`, `docs/ai/*`, `docs/architecture/DATA_FLOW.md`, …). Last commits include bugfix progress reports.

**Consequence for this study:** the inspected code is the **working tree**, which is ahead of the last commit. Nothing here should be assumed to be on the remote. The project is under active iteration; findings may be fixed in the working tree already.

## 5. Verified implementation summary

Strong, verified:

- **Server-owned scoring.** `src/domain/scoring.js` `scoreSession` is pure: it reads only the frozen snapshot and the submitted sheets, never the clock, network, live bank or database. Correct answers are read from the session's frozen snapshot (`SessionSnapshot.answerKeysJson`), not from the live question table — so editing a question after an exam starts cannot change the result.
- **Pre-flight before scoring.** `src/domain/preflight.js` `preflight` returns structured failures (`PREFLIGHT_FAILED`, threshold and regulatory codes) and `submitSession` writes nothing when pre-flight blocks (`204`/`422` paths in `sessions.js`).
- **Database-level integrity.** The second migration adds `CHECK` constraints for config state, provenance, pathway, thresholds mode and question lifecycle, **append-only triggers** on audit tables, a **`session_transition_guard`** trigger making `submitted` terminal, and an `answer_sheet_guard`. The schema header states explicitly that generated Prisma migrations would drop these and must be reviewed.
- **Answer save is an upsert.** `saveAnswer` uses `prisma.answerSheet.upsert({ where: { sessionId_questionId } })` inside a `$transaction`, and re-checks the open status with `updateMany({ where: { status: 'open' } })`.
- **Default-deny binding and no auth by decision.** `main.js` binds `config.host` (`127.0.0.1` default) and `docs/backend/AUTHENTICATION.md` documents the decision (ADR-009) and the conditions under which it changes. That is a considered decision, not an omission.

Weak or incomplete (evidence in linked docs):

- **The server's own time limit is not enforced at submit.** `submitSession` calls `assertSubmittable(session)` (status only) and never checks expiry, although `saveAnswer` does. See [exam-workflow.md](exam-workflow.md).
- **Submit state is split across two writes** without a transaction: `score_result` is written (`skipDuplicates`) and then the `open→submitted` claim is made separately, so a failed claim can leave an `open` session with a stored score. See [exam-workflow.md](exam-workflow.md).
- **The THK/TIU answer key is synthesized by the app from model output** in the generation path (`aiAnswerKey` in `routes/index.js`); the "correct" option is whichever the model scored highest. That is a deliberate design (`SCORING_METHODOLOGY`), but it means generated SHK/SKD questions are only as correct as the model.
- **No CORS headers, no `Cache-Control` on responses.** The session route file records that a `200` is cacheable by default as an "open item".
- **No authentication** — by design for local-first, but the documented trigger conditions have not been re-verified against how the app is used today.

## 6. Known limitations

- Static inspection only; no test was run (the suite may need a live PostgreSQL, and running it could touch the database).
- Findings about time limits and races describe what the code allows; reproducing them requires the frontend's clock behavior and a real database.
- The project is being actively edited; the working tree may already address some items.

## 7. Links

- Original project: <https://github.com/Sakbanullah/tryoutsim>
- Related learning domains: [04 Database Engineering](../../04-database-engineering/README.md), [03 HTTP and API Engineering](../../03-http-and-api-engineering/README.md), [06 Concurrency and Parallelism](../../06-concurrency-and-parallelism/README.md), [12 Testing Engineering](../../12-testing-engineering/README.md), [08 Security Engineering](../../08-security-engineering/README.md)
- Consolidated: [Engineering matrix](../PROJECT-ENGINEERING-MATRIX.md), [Knowledge gaps](../ENGINEERING-KNOWLEDGE-GAPS.md)
