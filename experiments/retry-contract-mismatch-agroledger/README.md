# Experiment: Retry Contract Mismatch (in AgroLedger)

> **Date:** 2026-12-05 · **Author:** Sakbanullah · **Related domain:** [11 Reliability](../../11-reliability-engineering/README.md) · **Status:** Concluded — fixed
> **Real-project source:** AgroLedger `backend/src/ai/ai.service.ts` · **Fix commit:** `abd602b` (agroledger `master`, pushed)

Investigated and fixed **inside AgroLedger**, not as a simulation. The learning repo records the evidence.

## Question

Does `AiService.withRetry` ever retry a provider HTTP 503, given that the HTTP adapters throw an error whose real status lives on a different property than the one `withRetry` reads?

## Why It Matters

`scanRubberNote` relies on this retry to survive a transient provider failure while digitising a handwritten rubber note. If the retry never fires, every temporary 503 surfaces to the farmer as a hard failure — and nobody knows, because the code *looks* like it retries 503.

## Hypothesis (as filed)

`withRetry` reads `error.status`; the adapter throws `LlmHttpError` with `httpStatus`. Therefore 503 is not recognised as retryable.

## What was found (the mechanism was subtler than the hypothesis)

| Layer | Property | Value for an upstream 503 |
|---|---|---|
| `HttpException` (NestJS) | sets `this.status = <constructor arg>` | — |
| `BadRequestException` | always passes `HttpStatus.BAD_REQUEST` | **`status = 400`** |
| `LlmHttpError extends BadRequestException` | sets `this.httpStatus = status` | `httpStatus = 503` |
| `withRetry` | reads **`.status`** | sees **`400`** |

So `status` is **not `undefined`** as assumed — it is always `400`. `withRetry` therefore takes "not 503 → rethrow" on the first attempt for **every** provider HTTP error. The 503 retry branch was dead code. Runtime probe (real classes): `{ httpStatus: 503, statusProp: 400, withRetrySees: 400, retries: false }`.

## Baseline (pre-fix) — 10-case runtime check against the real `withRetry`

Calls the production method through `(svc as any).withRetry`, with the real `LlmHttpError`, a stubbed `setTimeout` (records `ms`, fires at 0), no DB, no network.

| # | case | calls | delays | expected |
|---|---|---|---|---|
| 1 | real `LlmHttpError(503)` | **1** | `[]` | 3 / [2000,4000] — **FAIL** |
| 2 | real `LlmHttpError(429)` | 1 | `[]` | pass |
| 3 | real `LlmHttpError(400)` | 1 | `[]` | pass |
| 4 | `ECONNREFUSED` | 1 | `[]` | pass |
| 5 | success | 1 | `[]` | pass |
| 6 | `{status: 503}` | 3 | `[2000,4000]` | pass — the loop **works** when given the property it reads |
| 7 | `{httpStatus: 503}` | **1** | `[]` | FAIL |
| 8 | `{status:400, httpStatus:503}` | **1** | `[]` | FAIL — `.status` wins |
| 9 | `{httpStatus:'503', status:503}` | 3 | `[2000,4000]` | FAIL — a string was coerced by the old code |
| 10 | `{httpStatus:700, status:503}` | 3 | `[2000,4000]` | FAIL — no range validation |

**5 failed.** The bug is proven, and case 6 proves the failure is the contract, not the loop.

## Fix (`abd602b`)

`withRetry` reads `httpStatus` first; falls back to `status` **only when `httpStatus` is absent**; accepts the value only if it is a `number`, an integer, and `100–599`; otherwise `undefined` (no fallback, no coercion). Unchanged: only 503 retryable, delays `[2000,4000]`, 3 attempts, same `console.error`, original error rethrown.

Post-fix: 5 failures → **10/10 pass** (cases 7/8 now 3 calls; 9/10 now 1 call because the invalid `httpStatus` correctly suppresses the fallback). `tsc -p tsconfig.build.json --noEmit` clean.

## Why this shape of fix

- **`httpStatus` first** because it is the only place the real code lives; the inherited value is a constant.
- **Fallback kept** for errors that legitimately carry `.status` (case 6), preserving existing behaviour for other callers.
- **Validation** stops a string or out-of-range value from silently retrying; case 9 is a real behaviour change (the old code would have coerced `'503'`), documented deliberately.
- **Policy untouched** — no jitter, no 429/502 retry. Whether those *should* retry is a separate decision; silently broadening retry from a "fix the property name" change would be a hidden policy change.

## Financial-safety audit

Only two callers: `testConnection` (`retries:false`) and `scanRubberNote` (`retries:true`). `scanRubberNote` → `generateText` → `withRetry` → adapter; on success → parse → validate → `attachWorkerMatches` → `RubberWorkersService.fuzzyMatch` (a `person.findMany` read). No create/update/delete/`$transaction` on the path → retrying is idempotent; no financial write is reachable before, during or after the retry.

## Limitations / what is not verified

- **No permanent test:** the 10-case check was temporary and deleted. The fix is not guarded against future regression; a Jest `ai.service.spec.ts` is a recommended follow-up (the `tempoary/backend` Jest setup is stale after a folder move).
- **Full `npm test` not run** (MySQL not running locally). No evidence of regressions elsewhere, and none was sought.
- **No live 503 exercised** — deliberate: the contract bug is testable with stubs.
- The fix is committed and pushed; the rest of the app is not re-validated.

## Lessons

1. **Read the error contract at the boundary, not just the property name.** "The adapter sets `httpStatus`" was true; "so `.status` is missing" was false — inheritance supplied a misleading value.
2. **A retry that never fires is invisible.** Case 6 (the loop works) vs case 1 (real error) isolates it instantly.
3. **Same family as the Gawe experiment:** both were retry bugs. One was *scheduling* (no jitter), this one was *classification* (wrong property). A retry is only as good as its failure detection.

## References

- AgroLedger commit `abd602b` — `fix(ai): read httpStatus so real 503 errors retry`
- `backend/src/ai/ai.service.ts` `withRetry`; `backend/src/llm/infrastructure/adapters/openai-compatible.adapter.ts` `LlmHttpError`
- NestJS `HttpException` / `BadRequestException` (`node_modules/@nestjs/common/exceptions/`)
- Parallel experiment: [retry backoff and jitter (Gawe)](../retry-backoff-jitter/README.md)
