# TryoutSim — Lessons Learned

> Back to [case study](README.md).

## 1. What is genuinely strong

1. **Score against a frozen snapshot.** `SessionSnapshot` holds questions, keys, thresholds, config, approval and timing at session start; `scoreSession` is a pure function over it. This makes a score reproducible and immune to later edits. This is the single best engineering idea in the three projects and directly maps to [04 → Database schema design](../../04-database-engineering/README.md#topics) and [12 → Testing](../../12-testing-engineering/README.md#topics).
2. **Integrity in the database.** CHECK constraints, append-only triggers and a `session_transition_guard` live in migration SQL, with the explicit rule that generated Prisma migrations must not drop them. See [database-and-api.md](database-and-api.md) §2.
3. **A small, disciplined API layer with no framework.** One error registry, one envelope, unknown fields rejected, a 1 MiB body cap, request ids on 500. Hand-rolled and readable.
4. **Secrets delegated to the OS.** `src/secrets/` uses the Windows credential store through a seam instead of a home-grown cipher.
5. **Autosave idempotency.** `answerSheet.upsert` keyed by `@@id([sessionId, questionId])` plus `updateMany where status='open'` means repeated autosaves converge.
6. **A written "no auth" decision.** `docs/backend/AUTHENTICATION.md` records the reasoning (ADR-009) and the conditions that would change it. A decision with a trigger is better than an omitted feature.

## 2. What is weak

| Weakness | Shape | Where it shows |
|---|---|---|
| Time limit enforced only in autosave | Rule exists in one path, not in the one that matters | `submitSession` vs `saveAnswer` ([exam-workflow.md](exam-workflow.md)) |
| Submit split into two writes | Side effect before the state claim | `scoreAndStore` then `updateMany` ([exam-workflow.md](exam-workflow.md)) |
| Uncommitted working tree | Source ahead of remote | `git status` (§4 of README) |
| Documentation drift | ~60 KB of `docs/` describing behavior that may not match the working tree | Not individually checked; docs were treated as claims |

## 3. What to study next, from this evidence

| Learning topic | Evidence | Depth |
|---|---|---|
| [06 → Concurrent state transitions](../../06-concurrency-and-parallelism/README.md#topics) | Submit claim ordering | Core |
| [04 → Constraints](../../04-database-engineering/README.md#topics), [Triggers](../../04-database-engineering/README.md#topics) | Hand-written guards | Deep dive |
| [12 → Concurrency testing](../../12-testing-engineering/README.md#topics) | `exam-config-concurrency.test.js` as a model to read | Core |
| [03 → Request lifecycle](../../03-http-and-api-engineering/README.md#topics) | Server-owned vs client-owned state (time limit) | Core |

## 4. Experiments this project makes possible (not run)

1. **Expiry bypass at submit.** Advance the session clock past `durationMs` (insert a session with `runningSince` far in the past), call `PATCH /answers` (expect 409) and `POST /submit` (observe it succeeds). Confirms the half-enforcement.
2. **Submit claim failure.** Inject a failure into the `updateMany` after `writeScoreResult` (temporary trigger or fake client); assert the session is `open` with a score row.
3. **Snapshot isolation.** Change a question's key after session start; score the session; assert the score uses the frozen key.

All three can run against a disposable database, the same shape the project's own test suite uses.
