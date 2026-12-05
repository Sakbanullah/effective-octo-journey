# TryoutSim — Database and API

> Back to [case study](README.md). Evidence: `backend/prisma/schema.prisma`, `prisma/migrations/`, `backend/src/http/`, `backend/src/domain/validate.js`, `backend/src/errors.js`, `backend/test/`. Read 2026-12-05.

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

**Learning connection:** [12 → Integration testing](../../12-testing-engineering/README.md#topics), [12 → Concurrency testing](../../12-testing-engineering/README.md#topics).
