# TryoutSim — Exam Workflow Trace

> Back to [case study](README.md). The flow `Package selection → Start exam → Answer → Submit → Score → Result` traced through the code. Evidence: `backend/src/routes/sessions.js`, `repositories/session.js`, `domain/session-state.js`, `domain/session-clock.js`, `domain/scoring.js`. Read 2026-12-05.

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

**Learning connection:** [06 → Race conditions](../../06-concurrency-and-parallelism/README.md#topics) (submit claim), [03 → Request lifecycle](../../03-http-and-api-engineering/README.md#topics) (server vs client authority), [12 → Testing](../../12-testing-engineering/README.md#topics) — a concurrency test for two concurrent submits is a natural experiment.
