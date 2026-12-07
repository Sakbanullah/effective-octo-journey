# TryoutSim — project case study

> Consolidated from the six pre-redesign case-study files (2026-12-05/06) during the 2026-12-07 redesign. Every heading is preserved, in file order; the "Source" note under each heading names the original file. Findings referenced here are audited in [`audits/tryoutsim.md`](../../audits/tryoutsim.md).

## Contents

- [File README.md](#README)
- [File database-and-api.md](#database-and-api)
- [File exam-workflow.md](#exam-workflow)
- [File lessons-learned.md](#lessons-learned)

---

## README

<sub>Source: `project-case-studies/tryoutsim\README.md`</sub>

> Part of the [Backend Engineering Lab](../../README.md) · Source: `D:\tryoutsim` (local checkout, **~30 modified files uncommitted**, see §4) · GitHub: <https://github.com/Sakbanullah/tryoutsim>
> Inspected: 2026-12-05. Read-only; nothing in the project was changed.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary, git state |
| [exam-workflow.md](#exam-workflow) | The exam workflow traced stage by stage, with the holes |
| [database-and-api.md](#database-and-api) | PostgreSQL schema, raw SQL guards, API layer, errors |
| [lessons-learned.md](#lessons-learned) | Strengths, weaknesses, links to learning topics |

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

- **The server's own time limit is not enforced at submit.** `submitSession` calls `assertSubmittable(session)` (status only) and never checks expiry, although `saveAnswer` does. See [exam-workflow.md](#exam-workflow).
- **Submit state is split across two writes** without a transaction: `score_result` is written (`skipDuplicates`) and then the `open→submitted` claim is made separately, so a failed claim can leave an `open` session with a stored score. See [exam-workflow.md](#exam-workflow).
- **The THK/TIU answer key is synthesized by the app from model output** in the generation path (`aiAnswerKey` in `routes/index.js`); the "correct" option is whichever the model scored highest. That is a deliberate design (`SCORING_METHODOLOGY`), but it means generated SHK/SKD questions are only as correct as the model.
- **No CORS headers, no `Cache-Control` on responses.** The session route file records that a `200` is cacheable by default as an "open item".
- **No authentication** — by design for local-first, but the documented trigger conditions have not been re-verified against how the app is used today.

## 6. Known limitations

- Static inspection only; no test was run (the suite may need a live PostgreSQL, and running it could touch the database).
- Findings about time limits and races describe what the code allows; reproducing them requires the frontend's clock behavior and a real database.
- The project is being actively edited; the working tree may already address some items.

## 7. Links

- Original project: <https://github.com/Sakbanullah/tryoutsim>
- Related learning domains: [04 Database Engineering](../../curriculum/README.md), [03 HTTP and API Engineering](../../curriculum/README.md), [06 Concurrency and Parallelism](../../curriculum/README.md), [12 Testing Engineering](../../curriculum/README.md), [08 Security Engineering](../../curriculum/README.md)
- Consolidated: [Engineering matrix](../../projects/README.md), [Knowledge gaps](../../progress.md)

---

## database-and-api

<sub>Source: `project-case-studies/tryoutsim\database-and-api.md`</sub>

> Back to [case study](#). Evidence: `backend/prisma/schema.prisma`, `prisma/migrations/`, `backend/src/http/`, `backend/src/domain/validate.js`, `backend/src/errors.js`, `backend/test/`. Read 2026-12-05.

## 1. Schema

PostgreSQL 18, 25+ models. The exam core:

```text
ExamConfig ─┬─ BasisRef
            ├─ Thresholds
            ├─ ProvisionalApproval
            └─ Session ─┬─ SessionSnapshot  (1:1, frozen content + keys + thresholds)
                        ├─ AnswerSheet[]    (@@id([sessionId, questionId]))
                        ├─ ScoreResult      (1:1)
                        └─ SessionDeletion  (audit)

Question ─┬─ QuestionVersion
          ├─ QuestionReport
          └─ ValidationRecord
Competency ─ ... question classification

Provider ─ SecretRef ─ AiRouting ─ GenerationJob ─ GenerationBatch ─ Notification
```

The design decision worth studying: **`SessionSnapshot` freezes everything scoring needs** — questions, answer keys, config, thresholds, approval, package binding, timing, roster, taxonomy version — as JSON columns. `scoreSession` then has no external dependencies. Editing a question, threshold or config after an exam starts cannot change that exam's score.

**Trade-off:** the snapshot duplicates data that also lives in normal tables. The duplication is what makes the result reproducible; the cost is that a bug fixed in the live config is not retroactively fixed in past scores, and storage grows with every session. That is the right trade-off for an exam-scoring system.

## 2. Database-level integrity (hand-written SQL)

Prisma cannot express most of these, so they live in `prisma/migrations/20261110000001_constraints_and_guards/migration.sql`:

| Guard | What it enforces |
|---|---|
| `CHECK ("state" IN ('official_verified', …))`, `CHECK ("dataProvenance" IN ('seed','legacy'))`, `CHECK ("pathway" = 'CPNS')` | Config state and provenance enum |
| `CHECK ("mode" IN ('per_subtest_and_total', …))` | Threshold evaluation mode |
| `CHECK ("test" IN ('TWK','TIU','TKP'))`, `CHECK ("lifecycle" IN ('draft', …))` | Question taxonomy and lifecycle |
| Append-only triggers (`BEFORE UPDATE OR DELETE OR TRUNCATE` → raise) on audit tables | Immutable audit history |
| `session_transition_guard` | `submitted` is terminal; `submittedAt` cannot be cleared |
| `answer_sheet_guard` | Answer rows follow the session's status rules |
| `provider_delete_guard` | A provider with dependants cannot be deleted |
| `pg_advisory_xact_lock(hashtext(hash))` in the generation insert | Two batches generating the same scene serialise and one is deduped |

The schema header states the rule: *"Prisma does not see those objects, so a generated migration that rebuilds a table would drop them: never accept one unreviewed."* That is the correct discipline, and it is worth copying into any project that mixes an ORM with raw constraints.

**Finding:** the guards are genuinely enforced by the database, not only by service code. This is the strongest integrity posture of the three projects. **Verified.**

**Risk:** the snapshot-before-guard design (`answer_sheet_guard`) is only as strong as the trigger's scope; audit tables that are append-only cannot be corrected, so a wrong write is permanent. Corrected data must go into a new row.

## 3. API layer

| Concern | Implementation | Verdict |
|---|---|---|
| Routing | Hand-written `createRouter()` with method + path, `:id` params, query parsing | Verified; small and readable (`http/router.js`) |
| Body parsing | `readJson` with a 1 MiB cap; malformed JSON → `VALIDATION_FAILED`, never a crash | Verified (`http/server.js`) |
| Validation | `parseBody(body, rules)` — declarative field rules (`string`, `int`, `enum`, `stringArray`, `min/max`, `minItems`), **unknown fields rejected** (`unknown_field`), every failure collected into one error | Verified (`domain/validate.js`) |
| Envelope | One success/failure envelope per response; request id on `500` | Verified (`http/envelope.js`, `request-id.js`) |
| Error registry | Closed set of codes with fixed HTTP statuses; unknown errors become `500` without internal detail | Verified (`errors.js`, `ERROR_STATUS`) |
| Status codes | 200/201, 400, 404, 409, 422, 426 (contract mismatch), 429/502/504 for provider errors, 501 | Verified |
| `Cache-Control` | **Not set** — a `200` is cacheable by default | Open item (recorded in `sessions.js` comment) |
| Binding | `127.0.0.1` by default; single-instance lock; startup checks DB and records `migrate status` | Verified (`main.js`) |
| Authentication | None — documented decision (ADR-009) for local-first single-user | Not implemented **by design** |
| Rate limiting | None (loopback only) | Not implemented, consistent with the ADR |

**Assessment:** the API layer is more disciplined than a framework default would be. The error registry (one code → one status), the unknown-field rejection and the envelope are deliberate and consistent. The missing cache control is a real gap but a minor one on loopback.

## 4. Secrets

- Provider API keys are stored in `SecretRef`, resolved through `src/secrets/secret-store.js`; on Windows the store is `CredentialStore.ps1` (DPAPI-backed OS credential store). Keys are never returned; `readKey(providerId)` is the only accessor and is passed into the transport as a seam.
- `docs/backend/SECRETS.md` documents the model. The structure (delegate to the OS store instead of inventing encryption) is the right call — the OS store is the one place an attacker with the user's session has less to gain from.

**Verdict:** structure verified as "OS store via a seam"; encryption details not inspected on Windows.

## 5. Testing

27 files in `backend/test/`, including:

- Contract tests: `d2-routes.test.js` (39.6 KB), `questions-materials-contract.test.js`, `exam-config-create-contract.test.js`
- Concurrency: `exam-config-concurrency.test.js` (17.4 KB), `package-retire-race.test.js`
- Generation/provider: `d4-generation.test.js`, `d4-provider-client.test.js`, `d4-secrets.test.js`, `provider-delete-cascade.test.js`
- Database-backed: `d2-db.test.js` (25.4 KB), `d4-db.test.js`, `session-roster.db.test.js`, `review-frozen-version-db.test.js`
- Fixtures/reuse: `fixture-cleanup.js`

**Strengths:** there are concurrency tests and database-backed tests, which is rare in hand-rolled projects. The test naming documents which subsystem each targets.

**Limitation:** with ~30 files modified in the working tree (including `d4-db.test.js`), the current test state may not match the current source. No tests were run (they may need a live PostgreSQL and could modify it).

**Learning connection:** [12 → Integration testing](../../curriculum/README.md), [12 → Concurrency testing](../../curriculum/README.md).

---

## exam-workflow

<sub>Source: `project-case-studies/tryoutsim\exam-workflow.md`</sub>

> Back to [case study](#). The flow `Package selection → Start exam → Answer → Submit → Score → Result` traced through the code. Evidence: `backend/src/routes/sessions.js`, `repositories/session.js`, `domain/session-state.js`, `domain/session-clock.js`, `domain/scoring.js`. Read 2026-12-05.

## Stage table

| Stage | Route | Function(s) | What is enforced | Holes found |
|---|---|---|---|---|
| Select package | `POST /sessions` (route registration in `routes/packages.js` → `createSession`) | `createSession` → `planRoster`, `resolveConfig`, `normaliseSnapshot`; one `$transaction` writes `Session`, `SessionSnapshot`, roster | Roster planned from the package definition; snapshot frozen so later edits to config/questions cannot leak in | — |
| Start exam | `createSession` (start clock) | `startClock` (`session-clock.js`) sets `activeMs = 0`, `runningSince = nowIso`, `durationMs` from timing | Time limit computed from snapshot timing | — |
| Answer / autosave | `PATCH /sessions/:id/answers` | `decodeAnswerBody` → `saveAnswer` | One answer per request; `questionId` must be in the snapshot; `selected` must be a snapshot option key; **expiry checked**: `assessWrite(...).expired → 409 session_expired`; upsert in a transaction; `updateMany` re-checks status = `open` | The client-supplied `elapsedActiveMs` is validated as a non-negative integer and then **ignored** in favor of the server clock — good. No other issue here. |
| Pause / resume | `POST /sessions/:id/pause`, `/resume` | `pauseSession`, `resumeSession` | `assertOpen`; `updateMany where status='open'`; resume returns `expired` | Pause persists active time; nothing stops repeated pause/resume to stay under the limit (by design, active time only). |
| Submit | `POST /sessions/:id/submit` | `submitSession` → `assertSubmittable`, `scoreAndStore` → `scoreOnce` → `preflight` → `scoreSession`, `writeScoreResult`, then `updateMany status='open'→'submitted'` | Only `open` sessions; a submit body is merged over stored answers and completed to one row per roster question; pre-flight can block with structured codes | **No expiry check at submit.** `assertSubmittable` checks status only. A session whose time ran out can still submit, and a `/result` page can still be produced. |
| Score | inside submit; `POST /sessions/:id/score` re-scores | `scoreOnce`, `scoreSession` (pure), `evaluateApproval` | Reads the frozen snapshot; integers only; thresholds and regulatory basis checked in pre-flight | **Score row written before the status claim.** `scoreAndStore` writes `score_result` (L618), *then* `submitSession` claims `open→submitted` (L674–683). `writeScoreResult` uses `createMany({ skipDuplicates: true })`, and `rescoreSession` explicitly prefers the stored row ("a concurrent submit may have written first; the stored row wins"), so the ordering is **tolerated, not atomic**. Residual hole: a submit that fails the pre-flight *after* another submit already stored a result cannot happen (pre-flight runs before the write); Residual hole: a submit whose score row commits and whose status claim then fails leaves the session `open` with a stored result; a later successful submit keeps the **first** result even if it carried different answers. |
| Result | `GET /sessions/:id/result` | `loadResult` | Returns the stored result, never recomputes | — |
| Review | `GET /sessions/:id/questions?ids=` | `loadReview` | Only after submit (`assertReviewable`) | — |

## Sequencing analysis

### The time limit is half-enforced

`saveAnswer` (L482):

```js
if (assessWrite(session, session.durationMs, nowMs).expired) {
  throw conflict('session', 'session_expired', 'The session has reached its time limit.');
}
```

`submitSession` (L659–660):

```js
const session = await requireSession(prisma, sessionId);
assertSubmittable(session);
```

`assertSubmittable` (`domain/session-state.js`) throws only if `status !== 'open'`. No `isExpired` call appears anywhere in the submit path, although `isExpired` is imported for `loadRunner` and `saveAnswer` responses.

Consequences:

1. A candidate can let the timer run out and still submit late; the score is accepted.
2. Whether this matters depends on the intended product rule. The frozen `timingJson` records evidence only (the code comments call `timing` "evidence-only"). But the *enforcement* of a time-limited exam lives entirely in the UI unless submit checks the clock.

**Classification:** Confirmed behavior; whether it is a defect depends on the intended rule, which is not stated in code. Treat as a **product rule that must be decided and enforced server-side**. A one-line `isExpired` check in `submitSession` would close it, and the decision of whether to strip unanswered questions on timeout would need to be written down.

### The submit is not atomic

Two writes happen in sequence without a shared transaction:
```text
scoreAndStore → writeScoreResult   (createMany skipDuplicates: first row wins)
submitSession → updateMany status  (claims open → submitted)
```

`createMany({ skipDuplicates: true })` means double scoring cannot produce two different results — the first row is kept. `rescoreSession` (L702–707) is written for exactly this: "a concurrent submit may have written first; the stored row wins." The residual gap is partial state: if the status claim fails (for any reason) after the score row commits, the session stays `open` while a result exists. The next successful submit keeps the old result, so the frozen answers scored need not be the answers the final submit carried.

The cleaner shape is one `$transaction` that claims the status first and writes the result only if the claim succeeded. The existing `saveAnswer` shows the claim pattern (`updateMany` → throw on `count === 0`), so the technique is already understood in the codebase.

**Classification:** Score ordering is deliberately idempotent (**verified**); partial state on claim failure is a **risk requiring testing** (needs a failure between the two writes — easiest to prove with a temporary trigger or a fault-injecting fake Prisma client).

### Scoring is correctly pure and snapshot-bound

`src/domain/scoring.js`:

> `scoreSession` reads only its argument — the frozen snapshot … never a clock, the network, the live bank or the database.

This is exactly the property that makes an exam score reproducible and auditable. `preflight` runs before it, and `scoreOnce` reads `thresholdsForDiff` from both the snapshot and the live thresholds to detect a mismatch. The design is clean:

```text
SessionSnapshot.answerKeysJson   (frozen) ──┐
SessionSnapshot.questionsJson    (frozen) ──┼─→ scoreSession()  → result
AnswerSheet[]                    (stored) ──┘
```

This is the best idea in the project and the one to learn from: **score against an immutable snapshot, not against mutable source data.**

### Roster and answer integrity

- `AnswerSheet` has a composite primary key `@@id([sessionId, questionId])` — a question cannot be answered twice within a session.
- `saveAnswer` validates `questionId ∈ snapshot.questions` and `selected ∈ question.optionKeys`, so an answer for another session's question or an out-of-range option is rejected at the boundary.
- `completeSheets` fills blanks for every roster question before scoring, so a skipped question is scored as blank rather than as missing data.

## Overall assessment

| Stage | Verdict |
|---|---|
| Package/start | Verified |
| Answer/autosave | Verified |
| Pause/resume | Verified |
| Submit | **Needs improvement** (no server-side expiry; not atomic) |
| Score | Verified (pure, snapshot-bound) |
| Result | Verified (stored, not recomputed) |

**Learning connection:** [06 → Race conditions](../../curriculum/README.md) (submit claim), [03 → Request lifecycle](../../curriculum/README.md) (server vs client authority), [12 → Testing](../../curriculum/README.md) — a concurrency test for two concurrent submits is a natural experiment.

---

## lessons-learned

<sub>Source: `project-case-studies/tryoutsim\lessons-learned.md`</sub>

> Back to [case study](#).

## 1. What is genuinely strong

1. **Score against a frozen snapshot.** `SessionSnapshot` holds questions, keys, thresholds, config, approval and timing at session start; `scoreSession` is a pure function over it. This makes a score reproducible and immune to later edits. This is the single best engineering idea in the three projects and directly maps to [04 → Database schema design](../../curriculum/README.md) and [12 → Testing](../../curriculum/README.md).
2. **Integrity in the database.** CHECK constraints, append-only triggers and a `session_transition_guard` live in migration SQL, with the explicit rule that generated Prisma migrations must not drop them. See [database-and-api.md](#database-and-api) §2.
3. **A small, disciplined API layer with no framework.** One error registry, one envelope, unknown fields rejected, a 1 MiB body cap, request ids on 500. Hand-rolled and readable.
4. **Secrets delegated to the OS.** `src/secrets/` uses the Windows credential store through a seam instead of a home-grown cipher.
5. **Autosave idempotency.** `answerSheet.upsert` keyed by `@@id([sessionId, questionId])` plus `updateMany where status='open'` means repeated autosaves converge.
6. **A written "no auth" decision.** `docs/backend/AUTHENTICATION.md` records the reasoning (ADR-009) and the conditions that would change it. A decision with a trigger is better than an omitted feature.

## 2. What is weak

| Weakness | Shape | Where it shows |
|---|---|---|
| Time limit enforced only in autosave | Rule exists in one path, not in the one that matters | `submitSession` vs `saveAnswer` ([exam-workflow.md](#exam-workflow)) |
| Submit split into two writes | Side effect before the state claim | `scoreAndStore` then `updateMany` ([exam-workflow.md](#exam-workflow)) |
| Uncommitted working tree | Source ahead of remote | `git status` (§4 of README) |
| Documentation drift | ~60 KB of `docs/` describing behavior that may not match the working tree | Not individually checked; docs were treated as claims |

## 3. What to study next, from this evidence

| Learning topic | Evidence | Depth |
|---|---|---|
| [06 → Concurrent state transitions](../../curriculum/README.md) | Submit claim ordering | Core |
| [04 → Constraints](../../curriculum/README.md), [Triggers](../../curriculum/README.md) | Hand-written guards | Deep dive |
| [12 → Concurrency testing](../../curriculum/README.md) | `exam-config-concurrency.test.js` as a model to read | Core |
| [03 → Request lifecycle](../../curriculum/README.md) | Server-owned vs client-owned state (time limit) | Core |

## 4. Experiments this project makes possible (not run)

1. **Expiry bypass at submit.** Advance the session clock past `durationMs` (insert a session with `runningSince` far in the past), call `PATCH /answers` (expect 409) and `POST /submit` (observe it succeeds). Confirms the half-enforcement.
2. **Submit claim failure.** Inject a failure into the `updateMany` after `writeScoreResult` (temporary trigger or fake client); assert the session is `open` with a score row.
3. **Snapshot isolation.** Change a question's key after session start; score the session; assert the score uses the frozen key.

All three can run against a disposable database, the same shape the project's own test suite uses.

---

## Bapas OKU Connect

Bapas OKU Connect was not covered by the pre-redesign case studies. Its audit is in [`audits/bapas-oku.md`](../../audits/bapas-oku.md).