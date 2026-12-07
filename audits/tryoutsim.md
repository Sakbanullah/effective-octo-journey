# TryoutSim Audit — pinned `c304fce` (+ working-tree code deltas)

> Source: delegated audit of `D:\tryoutsim` (Sakbanullah/tryoutsim). Read-only. The subagent's output file was lost; this document is reconstructed **verbatim from its hand-back summary** on 2026-12-07. Per-finding evidence fields below are what the summary contained — the full file-path/line cites for items 2–6 were summarized, not reproduced; treat those as **needs source re-check** before this becomes the authoritative per-repo report.

## Findings

### TS-01 — `submitSession` writes score outside a transaction, then claims status
- **Classification:** Confirmed Bug
- **Severity:** High
- **Where:** `backend/src/repositories/session.js:616-685`
- **What:** `score_result` is written before the `open→submitted` status claim, and outside a transaction. A second concurrent submit reads the pre-claim snapshot, merges its own body over the *old* stored answers, and `createMany({skipDuplicates:true})` silently discards the duplicate: the stored score can disagree with the submit that won the status claim.
- **Why it matters:** partial state on failure; two writers → stored result not attributable to a single submit. Not just "non-atomic" — the winning submit's score can be lost.
- **Evidence:** source read of `submitSession`; absence of `$transaction` around score write + claim.
- **Repro:** static reasoning; two concurrent submits against the same open session.
- **Fix:** one `$transaction` covering answer merge, score write, and status claim (claim first with conditional update, or lock the row).
- **Verify after fix:** submit-race test (two concurrent submits; assert one wins and the stored score matches the winner).
- **Confidence:** High
- **Prior audit:** "submit not atomic" was correct but understated; prior repro #1 is stale — a late submit returns 200, not 409.

### TS-02 — Server-side expiry skipped at submit (and pause/resume)
- **Classification:** Confirmed Bug
- **Severity:** High
- **Where:** submit / pause / resume handlers (file cite not captured)
- **What:** No server-side expiry check at submit. `SAVING_METHODOLOGY §8.1 rule 4` says the *server* submits on expiry; `autoSubmitOnExpiry` is frozen true but no trigger exists.
- **Why it matters:** the client controls the time rule — a client can submit arbitrarily late.
- **Fix:** decide expiry (e.g. `409 session_expired` when `durationMs !== null && activeNow >= durationMs`) or a server auto-submit job.
- **Verify after fix:** test that a submit after expiry is refused (or auto-submitted) by the server.
- **Confidence:** High
- **Note:** needs a product ruling; flagged in the hand-back ceiling.

### TS-03 — Config resolution ignores `durationMinutes`
- **Classification:** Potential Issue
- **Severity:** Medium
- **What:** Every session snapshots a `test` config; `resolveConfig` / `currentScoringVersion` / `scoringVersionFor` never filter on `durationMinutes`. A test with a duration-less config creates 500-question tryouts that never expire.
- **Confidence:** Medium

### TS-04 — Unmounted route, unpaginated list, double-reject
- **Classification:** Missing Safeguard / Potential Issue
- **Severity:** Medium
- **Where:** `backend/src/main.js:122`; `GET /questions`; `readJson`
- **What:** `POST /purge` never mounted (`main.js:122` omits `purge:true`); `GET /questions` unpaginated; `readJson` re-`reject`s on every chunk after the 1 MiB cap (unhandled-rejection risk).
- **Confidence:** Medium

### TS-05 — Working tree: `candidateHash` strips digits from stem only
- **Classification:** Confirmed Bug (working tree, not in `c304fce`)
- **Severity:** Medium
- **What:** New `candidateHash` strips digits from the **stem only**; candidates differing only in numeric option text / constant explanation hash identically and the second is `rejected` → data loss. `refill-bank.js` now hard-stops after 3 empty jobs.
- **Fix:** normalise numbers in options and explanation too, or hash the raw content for dedup and keep the coarse hash as a separate near-dup signal.
- **Verify after fix:** test that two candidates differing only in numeric options are both stored.
- **Confidence:** Medium

### TS-06 — Low-severity items (some speculative)
- **Classification:** Potential Issue
- **Severity:** Low
- **Learning:** DevOps / Configuration · Reliability Engineering
- **Confidence:** Low — the agent marked some items speculative; none was reproduced.
- **Evidence:** reconstructed from the subagent hand-back; line cites lost with the subagent file.
- Loopback enforced only by default (`HOST` env can set 0.0.0.0, no guard). **Low**
- Provider retry honouring `Retry-After` sleeps unbounded (no cap). **Low**
- `question.taxonomyVersion:''` makes PF-10's taxonomy check dead. **Low**
- `feedback` uses a frozen `answerKeysJson` that stored rows may not populate. **Low — speculative per agent**

## Verified strengths
- No SQL injection found: all queries parameterised; `$queryRaw` tags correctly split.
- Loopback default real in `main.listen(port, host)`.
- CHECK / trigger guards real and `ENABLE ALWAYS`.

## Testing limitations
- `session-roster.db.test.js` (working tree) calls `createSession(prisma, {pkg,version}, mode, now)` with 4 args; signature needs 5 (`nowIso`) → `snapshotVersion` undefined → DB NOT NULL → test cannot pass (high confidence, static).
- `d2-db` AUD-85 test asserts `timed` untouched while `add_session_verdict` rewrites them.
- No tests for: 3 consecutive empty jobs, hash stability, digit stripping in valid constants.

## Prior-claim check
- ADR and cache-control fixed — **not stale**.
- "427 files, 2 migrations, 27 tests" — **stale** (5 migrations; longer list).
- "generation advisory lock serialises duplicates" — **may be false**: `INSERT` never meets an advisory lock.

## Open questions
- Expiry-at-submit product ruling (409 vs auto-submit).
- Whether the working-tree `candidateHash` change is a deliberate trade-off.

## Known ceiling
Submit can be made transactional with one `$transaction`. Expiry needs a product decision.
