# AgroLedger Audit — pinned `abd602b` (master)

> Repo: `D:\agroledger` (Sakbanullah/agroledger). Read-only: nothing under `D:\agroledger` was modified; no builds, tests, or DB commands run. All cites below are paths at commit `abd602b`, read via `git show abd602b:<path>`. Working-tree deltas (5 uncommitted files) are reported separately at the end.
>
> Stack: TypeScript, NestJS 12, Prisma 7 + `@prisma/adapter-mariadb`, MariaDB/MySQL. 21 Prisma models in `backend/prisma/schema.prisma`.

## Findings

### AGRO-01 — `Sale.status` accepted from the client on create (mass assignment)
- **Classification:** Confirmed Bug
- **Severity:** High
- **Learning:** Backend / Input validation · Database schema · Software architecture (server-owned state)
- **Where:** `backend/src/sales/dto/create-sale.dto.ts` (`status?: string`), `backend/src/sales/sales.service.ts:125` (`status: createSaleDto.status ?? 'PENDING'`)
- **What:** The create-sale DTO accepts an arbitrary string `status` and the service writes it straight to the row. `status` is the state machine that every later path branches on (`:159`, `:203`, `:436`, `:764`, `:979`), and there is no CHECK constraint on the column (`status String @default("PENDING")`, schema line 103).
- **Why it matters:** Expected: a new sale is always `PENDING` and only server transitions move it. Actual: a client can create a sale directly as `COMPLETED`/`CANCELLED`/anything. A `COMPLETED` sale never gets settlements; a `CANCELLED` sale skips the cancellation path that writes the money reversal row; an unknown string makes every status branch fall through.
- **Evidence:** source of DTO + service above; `grep -n 'status' sales.service.ts` shows all transitions read this column.
- **Repro:** `POST /sales` body `{ farmId, commodityId, saleDate, status: "COMPLETED" }` (whitelist validation passes; `status` is a declared, non-forbidden field).
- **Fix:** drop `status` from `CreateSaleDto`; add a DB CHECK on `Sale.status` enumerating the legal values.
- **Verify after fix:** e2e test — body with `status` → 400 (forbidNonWhitelisted) and created row is `PENDING`.
- **Confidence:** High
- **Prior audit:** already noted ("client sets `Sale.status`") — confirmed.

### AGRO-02 — Opening balance is read-then-create with no constraint behind it
- **Classification:** Confirmed Bug (race)
- **Severity:** Medium
- **Learning:** Concurrency / Race conditions · Database constraints
- **Where:** `backend/src/money-transactions/money-transactions.service.ts:188-220` (`createOpeningBalance`)
- **What:** `findFirst({ type: 'IN', category: 'OPENING_BALANCE' })` then `create(...)` — two statements, no transaction, no unique constraint on (type, category).
- **Why it matters:** Two concurrent calls both see "none", both insert. The cash position then counts the opening balance twice. The guard is advisory only.
- **Evidence:** source above; schema `MoneyTransaction` has only plain indexes (`@@index([type])`, `@@index([category])`).
- **Repro:** two parallel `POST` calls to the opening-balance route, or a DB-backed test issuing two `Promise.all` calls.
- **Fix:** a partial/functional unique constraint (MySQL: a generated column `opening_key` = `CASE WHEN category='OPENING_BALANCE' THEN 1 END`, `UNIQUE`), or a single `INSERT ... SELECT ... WHERE NOT EXISTS` inside a transaction.
- **Verify after fix:** concurrent test asserting exactly one row survives.
- **Confidence:** High
- **Prior audit:** confirmed.

### AGRO-03 — SSRF guard misses private ranges, multicast gap, and the decimal-IP form
- **Classification:** Confirmed Vulnerability
- **Severity:** Medium
- **Learning:** Cybersecurity / SSRF · Reliability (outbound control)
- **Where:** `backend/src/llm/domain/base-url.rules.ts` (`BLOCKED_V4_PREFIXES`, `BLOCKED_V6_PREFIXES`, `isBlockedAddress`); `backend/src/llm/infrastructure/guarded-transport.ts` (`resolve`)
- **What:** (a) `BLOCKED_V4_PREFIXES = ['0.', '169.254.', '224.', '240.']` does not cover RFC1918 (`10/8`, `172.16/12`, `192.168/16`), loopback, `100.64/10`, or the rest of multicast (`224–239` only `224.` is covered; `225.`–`239.` pass). (b) IPv6 list is only `fe80:` and `ff0` — `::1`, `::`, `fc00::/7` (ULA), `::ffff:` mapped forms pass. (c) `resolve()` returns a numeric hostname unchanged when it matches `^\d{1,3}(\.\d{1,3}){3}$`, so decimal (`2130706433`) and octal/hex (`0x7f.1`) spellings of `127.0.0.1` go to the OS resolver and connect as loopback; the comment says loopback over http is "legitimately" allowed (Ollama), so the *combination* of "loopback allowed" + "any base-url can be set unauthenticated" is the actual exposure. (d) `isBlockedAddress('172.16.0.1')` returns false; `isBlockedAddress('[::1]')` returns false.
- **Why it matters:** The LLM-provider base URL is settable via the `llm-providers` admin surface, which has **no authentication** (see AGRO-05). So any client can point the backend at an arbitrary internal address and read error bodies. On a developer laptop the firewall matters; in any shared/preview deployment this is a direct internal network read. Severity is Medium rather than High because loopback is the only path that works without `LLM_ALLOW_INSECURE_URLS=true`, and the app is local-first.
- **Evidence:** source above; `guarded-transport.ts` pins the resolved address (good) and refuses redirects (good) — the weakness is only in the classification table.
- **Repro (static):** `isBlockedAddress("172.17.0.5") === false`, `isBlockedAddress("::ffff:127.0.0.1") === false`. A unit test calling these functions needs no network.
- **Fix:** replace the prefix list with a real classifier (`net.BlockList` for IPv4/IPv6, or `ipaddr.js` with `range()` — both stdlib/one dependency). Normalise hostnames through `new URL()` (which already canonicalises decimal/octal IPs) before classifying.
- **Verify after fix:** table-driven unit test over ~20 addresses including the four above, plus a decimal-IP URL.
- **Confidence:** High on the classification gap; Medium on the end-to-end exploit reachability (needs a deployed instance plus an `allowInsecure` flip for private ranges).
- **Prior audit:** already noted as "incomplete private-range policy, no auth" — confirmed and sharpened.

### AGRO-04 — No maximum on LLM response body (memory exhaustion)
- **Classification:** Missing Safeguard
- **Severity:** Medium
- **Learning:** Reliability / Failure handling · Performance (resource limits)
- **Where:** `backend/src/llm/infrastructure/guarded-transport.ts` `dispatch` — `res.on('data', chunk => chunks.push(chunk))`
- **What:** The response is buffered with no size cap. `timeout` is set (good) but a server that streams slowly keeps the socket alive under the timeout (Node's `timeout` is socket-inactivity, so data trickles reset it).
- **Why it matters:** A malicious or buggy endpoint can exhaust process memory. Expected: a max response size (and an overall deadline). Actual: unbounded.
- **Fix:** cap at e.g. 1–4 MB, `res.destroy()` past it; add a wall-clock deadline (`AbortSignal.timeout`).
- **Verify after fix:** test with a server that writes 10 MB; expect an error, not OOM.
- **Confidence:** High (static).

### AGRO-05 — No authentication anywhere on the API
- **Classification:** Design Weakness
- **Severity:** Medium (High if ever exposed beyond loopback)
- **Learning:** Cybersecurity / Authentication · Architecture
- **Where:** `backend/src/main.ts` (`app.listen(3001)` — listens on all interfaces), `backend/src/auth/authenticated-actor.ts` (a type, not a guard)
- **What:** Every route, including LLM provider creation, money transactions, and sale cancellation, is unauthenticated. `listen(3001)` without a host binds `0.0.0.0`.
- **Why it matters:** Correctness relies entirely on the host firewall. Combined with AGRO-03 the SSRF is unauthenticated too.
- **Fix:** bind `127.0.0.1` explicitly in `listen`, and add a shared-secret or session guard before any non-local deployment.
- **Confidence:** High

### AGRO-06 — Hardcoded DB credentials and connection limit
- **Classification:** Design Weakness / Missing Safeguard
- **Severity:** Medium
- **Learning:** Cybersecurity / Secrets · Database / Connection pooling · DevOps / Configuration
- **Where:** `backend/src/prisma/prisma.service.ts:14-21` (`user: 'root', password: '', connectionLimit: 5`)
- **What:** Credentials are literals in source; the connection pool is capped at 5 with no configuration path. (The values themselves are a local dev default, so this is not a leaked secret — it is a configuration defect.)
- **Why it matters:** Every deployment must edit source; the 5-connection cap silently serialises load.
- **Fix:** read from `ConfigService`; validate at boot (fail fast on missing).
- **Confidence:** High
- **Prior audit:** confirmed.

### AGRO-07 — CORS origin hardcoded; no global exception filter
- **Classification:** Design Weakness
- **Severity:** Low
- **Learning:** Backend / API contracts · DevOps / Configuration
- **Where:** `backend/src/main.ts` (`origin: 'http://localhost:3000'`); no `APP_FILTER` in any module
- **What:** Origin is a source literal; unhandled errors fall through to Nest's default shape, so error responses differ from validation errors (`BadRequestException` messages in Indonesian, default 500 body).
- **Evidence:** `main.ts` CORS literal; no `APP_FILTER` provider in any module.
- **Prior audit:** confirmed ("nest defaults, no global filter, no docs").
- **Confidence:** Medium — static read of `main.ts`; module-level filter registration not exhaustively read.

### AGRO-08 — Documented lock order is not enforced
- **Classification:** Design Weakness
- **Severity:** Medium
- **Learning:** Concurrency / Deadlocks · Reliability
- **Where:** `backend/src/common/lock-order.ts:41` (`respectsLockOrder` exported, **zero call sites** — verified with `git grep` over `backend/src`)
- **What:** The header comment says "the order is fixed here and every lock site below follows it", but the checker is never called. Lock sites: `sales.service.ts:348,356,572,577`, `settlements.service.ts:221,364,374,439,470,587,600,946,1142`, `credit.service.ts:105,182,203`, `owner-settlements.service.ts:103`.
- **Why it matters:** A discipline documented but unenforced is a false sense of safety — the exact pattern the prior audit flagged, still true at `abd602b`.
- **Fix:** make each lock site call `assertLockOrder` (throw on violation) — the working-tree delta does this for `lock-order.ts`; carry it through every site.
- **Confidence:** High
- **Prior audit:** confirmed (R1).

### AGRO-09 — `getCashFlowSummary` / `getCashFlowByPeriod` load the whole range into memory
- **Classification:** Potential Issue
- **Severity:** Low
- **Learning:** Performance / Database performance · Pagination
- **Where:** `backend/src/money-transactions/money-transactions.service.ts:50-150`
- **What:** `findMany` over the range, then sum in JS. `getCashPosition` already uses `groupBy` (`:250`) — the better pattern exists in the same file.
- **Why it matters:** Unbounded row transfer as history grows. Amounts are `Decimal`, so summing in JS with `Number(...)` also loses exactness past 2^53 minor units (unlikely at these magnitudes but unnecessary).
- **Fix:** SQL `SUM` with `groupBy`/`queryRaw` per period.
- **Verify after fix:** compare against the JS result on a seeded fixture.
- **Confidence:** Medium (suspected, not measured)

### AGRO-10 — Zero `*.spec.ts` in `src`; checks live outside the build
- **Classification:** Missing Safeguard
- **Severity:** Medium
- **Learning:** Testing / Test strategy
- **Where:** `backend/package.json` (`test: jest`, but `test:e2e` points at `../tempoary/backend`); `src/**/*.check.ts` files (`sales/sawit-flow.check.ts`, `financial-explorer.calculator.check.ts`, `people.service.remove.check.ts`, `rubber-workers/finalize-draft.mutation.check.ts`, `sales/delete-draft-sale.check.ts`, `sales/sale-cancellation.mutation.check.ts`) are not picked up by jest's default `*.spec`/`*.test` match.
- **What:** The domain checks are good artifacts but nothing runs them in CI.
- **Fix:** rename to `*.spec.ts` or add a jest `testMatch`; add a CI workflow that runs them against a disposable MariaDB.
- **Confidence:** High
- **Prior audit:** confirmed.

### AGRO-11 — No logging, no shutdown hooks, no observability
- **Classification:** Missing Safeguard
- **Severity:** Low-Medium
- **Learning:** Production engineering / Observability
- **Where:** `main.ts` has no `app.enableShutdownHooks()`; prior audit records `console.log` only.
- **Note:** I did not inspect every module for `console`; treat the "no logging" half as prior-audit evidence (Medium confidence) and the missing shutdown hook as verified.
- **What:** No shutdown hooks; logging is `console.*` only (prior-audit evidence). A structured logger and graceful shutdown are both absent.
- **Evidence:** `main.ts` has no `enableShutdownHooks()`; `console.log` appears in services.
- **Fix:** `enableShutdownHooks()`, a structured logger, `GET /health` already exists (`health.controller.ts` runs `SELECT 1` — good).
- **Confidence:** Medium — shutdown hook absence verified; "no logging anywhere" rests on the prior audit.

### AGRO-12 — Hardcoded port 3001
- **Classification:** Improvement Opportunity
- **Severity:** Informational
- **Learning:** DevOps / Configuration
- **Where:** `agroledger:backend/src/main.ts:20`
- **What:** The listen port is a source literal.
- **Evidence:** `main.ts` line 20: `await app.listen(3001);`
- **Fix:** read `PORT` from config with a default.
- **Verify after fix:** start with `PORT=3010` and confirm the bound port.
- **Confidence:** High
- **Original note:** "Small config defect, `main.ts:22`. Informational." (the line is 20, not 22).

### AGRO-13 — AI retry: fixed delays, no jitter, no `Retry-After`, no circuit breaker
- **Classification:** Improvement Opportunity
- **Severity:** Low
- **Learning:** Reliability / Exponential backoff & jitter
- **Where:** `backend/src/ai/ai.service.ts:98-128` (`const delays = [2000, 4000]`)
- **What:** Two retries at exact 2 s and 4 s for HTTP 503 only; every client hitting a 503 retries on the same schedule (thundering herd); `Retry-After` is ignored. The `httpStatus` fix in `abd602b` is correct (the inherited `status` was always 400 so retries never fired) — this finding is about *how* it retries, not whether it does.
- **Fix:** reuse Gawe's `backoff.py` policy — `min(cap, base·2^(n-1))` with full jitter and a `Retry-After` floor.
- **Verify after fix:** statistical test over N draws for spread.
- **Confidence:** High
- **Prior audit:** "fixed in `abd602b` but no timeout/breaker" — confirmed; timeout exists (`request.timeoutMs`), jitter does not.

## Verified strengths
- Sale cancellations and settlements use `SELECT ... FOR UPDATE` on Sale → Settlement → CreditAccount in the intended order on the paths that were touched by the documented order (`settlements.service.ts:364,374,587`, `sales.service.ts:572`).
- LLM transport pins the validated IP via a custom `lookup` (DNS-rebinding resistant) and refuses redirects outright — both correct SSRF controls.
- Secrets cipher `aes-gcm-secret.cipher.ts` (not re-audited in depth).
- Person duplicate check uses parameterised `$queryRawUnsafe` (placeholders `?`) — not an injection.
- `MoneyTransaction` has sensible indexes on date/type/category/farmId.
- `retry` contract fix in `abd602b` ("read httpStatus so real 503 errors retry") is present at the pinned SHA.

## Testing limitations
- No test run was executed. "Zero spec files" is a static finding about jest's discovery; the `.check.ts` files were not executed.
- "No logging" is carried from the prior audit; not exhaustively re-verified.

## Scope inspected
Schema (`backend/prisma/schema.prisma`), all migrations (names only), `main.ts`, `prisma/prisma.service.ts`, `money-transactions/*.ts`, `owner-settlements/*.ts`, `sales/*` (service + DTOs, grepped), `people/people.service.ts` (raw query), `llm/domain/base-url.rules.ts`, `llm/infrastructure/guarded-transport.ts`, `common/lock-order.ts`, `health/*`. Grep map over all lock sites and `$queryRaw`. **Not inspected:** `ai/`, `financial-explorer/` calculators (logic), `reports/`, `harvests/`, `farms/`, `commodities/`, `credit/credit.service.ts` bodies, frontend `app/`, `tempoary/`, `docs/`.

## Working-tree deltas (not in `abd602b`)
`git diff` (5 tracked files): `common/lock-order.ts` replaces the never-called `respectsLockOrder` boolean with a throwing `assertLockOrder`; settlements/credit/sales services adopt `credit-account-lock.ts` (resolve → lock all CreditAccount rows in id order in one statement); `owner-settlements` comment records a commit-time deadlock retry. These directly address **AGRO-08** and the lock-order race. Working-tree also has untracked experiment dirs (`.tmp-race-build/`, `dist-race/`, `src-race-then/`). Not audited — reported as observed only.

## Top-5 remediation priority
1. AGRO-01 (client-set `Sale.status`) — silent state-machine corruption.
2. AGRO-03 (SSRF classification gap + unauthenticated provider config) — only High in combination with AGRO-05.
3. AGRO-02 (opening-balance race).
4. AGRO-10 + AGRO-11 (nothing runs the checks; no CI).
5. AGRO-04 / AGRO-06 (resource and config hardening).

## Prior-claims check
- "client sets `Sale.status`" — **confirmed** (AGRO-01).
- "lock-order exists but `respectsLockOrder` never called" — **confirmed** (AGRO-08); working tree fixes it.
- "read-then-act in `createOpeningBalance`" — **confirmed** (AGRO-02).
- "incomplete private-range policy, no auth" — **confirmed** (AGRO-03, AGRO-05).
- "0 `*.spec.ts`; checks outside the build" — **confirmed** (AGRO-10).
- "retry fixed in `abd602b`" — **confirmed present** at pinned SHA.

## Open questions
- Whether the LLM-provider routes have an implicit guard elsewhere (I read `llm-providers.controller.ts` only via the module list, not every decorator) — re-check before calling AGRO-05 a vulnerability rather than a design weakness.
- Whether `createSale` is reached by any other path that overwrites `status`.
- Production deployment: is the backend ever run behind a reverse proxy with auth?
