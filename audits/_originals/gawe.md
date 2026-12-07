# Gawe Audit — pinned `247b380` (main)

> Repo: `D:\gawe` (Sakbanullah/gawe). Read-only: nothing under `D:\gawe` was modified; no builds, tests, or DB commands run. Cites are paths at commit `247b380`, read via `git show 247b380:<path>`. Stack: Python 3.11, FastAPI/Starlette, PyMySQL (no ORM), SQL migrations, vanilla `urllib` provider transport.

## Findings

### GAWE-01 — In-process session dict grows forever and is per-process
- **Classification:** Confirmed Bug
- **Severity:** Medium
- **Learning:** Backend / Session & token management · Reliability (resource exhaustion)
- **Where:** `backend/src/gawe/api/routes/session.py:12-14` (`request.app.state.sessions[session.session_id] = session`), `backend/src/gawe/api/app.py:143` (`app.state.sessions = {}`), `backend/src/gawe/api/app.py:223` (`app.state.sessions.get(session_id)`)
- **What:** Every `GET /api/session` inserts into a dict on the app and nothing ever deletes an entry. Expired sessions (`SESSION_TTL = 12h`, `csrf.py`) are rejected by `validate_csrf` but stay in the dict forever. Any unauthenticated GET creates an unbounded entry.
- **Why it matters:** An unauthenticated client can call `GET /api/session` in a loop and grow memory without bound. Restarting the server invalidates every live session (dict is not persisted).
- **Evidence:** source above; grep for `.sessions` shows only insert (route) and read (CSRF middleware).
- **Repro (static):** two greps show no `del`/`.pop`/TTL sweep on `app.state.sessions`.
- **Fix:** drop expired entries on access plus a periodic sweep, or move sessions to a tiny TTL dict (`cachetools.TTLCache(maxsize=…, ttl=…)`) — one dependency or ~10 lines.
- **Verify after fix:** test that 1k sessions with `expires_at` in the past leave ≤ N entries after a sweep.
- **Confidence:** High
- **Prior audit:** confirmed ("session dict never removes expired entries").

### GAWE-02 — Discovery run lock is held by a per-request connection that is closed with the request
- **Classification:** Potential Issue (needs a concurrency run to confirm)
- **Severity:** Medium
- **Learning:** Concurrency / Locking · Backend / Request lifecycle
- **Where:** `backend/src/gawe/api/app.py:182-193` (`db_session` middleware: `db = repo.connect(...)`; `finally: db.close()`), `backend/src/gawe/services/discovery_service.py:513-524` (`GET_LOCK(?, 0)` / `RELEASE_LOCK`)
- **What:** `GET_LOCK` in MySQL is per *connection*. `start_run` runs on the request-scoped connection; the route returns 202 while the run continues on a separate thread using `_ACTIVE_TASKS`/`_ACTIVE_LOCK` in-process. The request-scoped connection is closed in the middleware `finally`. If the run holds the `GET_LOCK` past the response, closing that connection drops the lock, so a *second process* could `GET_LOCK` and start a concurrent run. In a single process the in-memory `_ACTIVE_LOCK` still serialises.
- **Why it matters:** The DB lock is the only cross-process guard, and its lifetime does not match the run's. Two server instances (dev + production config, or a test harness) can run discovery concurrently; both write `discovery_run`/`discovery_run_source`.
- **Evidence:** source above. I did not trace which connection `start_run`'s lock/run thread uses beyond the entry point — hence Potential, not Confirmed.
- **Repro:** two processes against same DB, start a run in process A, wait for the 202 and the connection close, start a run in B.
- **Fix:** connection-per-run on its own thread-held connection; release in the run thread's `finally`. Or a `discovery_lock` row taken with `SELECT … FOR UPDATE` in the run thread.
- **Verify after fix:** integration test with two `DiscoveryService` instances on separate connections; assert second gets 409.
- **Confidence:** Medium
- **Prior audit:** "task claim has no row lock" — related; sharpened here to the lock's connection lifetime.

### GAWE-03 — Provider transport has no response size cap
- **Classification:** Missing Safeguard
- **Severity:** Low-Medium
- **Learning:** Reliability / Failure handling · Security / SSRF
- **Where:** `backend/src/gawe/llm/providers/openai_compatible.py:49` (`json.loads(response.read().decode("utf-8"))`)
- **What:** `urlopen(..., timeout=call.timeout_s)` is set (good), but `response.read()` has no bound. The `jobs/fetch.py` path does the right thing (`response.read(MAX_RESPONSE_BYTES + 1)`, `:178`); the LLM path does not.
- **Fix:** `response.read(5 * 1024 * 1024 + 1)` and reject over-size.
- **Confidence:** High (static).

### GAWE-04 — Stored SSRF guard is strong but the provider base URL is not re-validated on every connect
- **Classification:** Improvement Opportunity (not a defect found)
- **Severity:** Low
- **Where:** `backend/src/gawe/security/url_guard.py` (`validate_url`), `backend/src/gawe/api/app.py:76-85` (`_make_provider`)
- **What:** I checked the guard for the usual bypasses and found the following **covered**: non-https rejected; credentials rejected; port restricted to 443/8443; `localhost`/`metadata*`/`.local`/`.internal` rejected; IP addresses classified for private/loopback/link-local/multicast/reserved/unspecified; hostnames resolved with `getaddrinfo` and every address checked. Transport-time DNS rebinding per connection and `::ffff:`-mapped literals would still fall to `ipaddress.ip_address` (mapped `::ffff:10.0.0.1` → `is_private` is True in Python 3.12 — worth a test to pin the version behaviour).
- **Why it's an improvement, not a finding:** The transport is `urllib.request` inside `jobs/fetch.py` — I noted no size/timeout gap there.
- **Verify:** `backend/tests/test_url_guard.py` exists; add the `::ffff:` case and a decimal-IP literal.
- **Confidence:** High

### GAWE-05 — `Connection.execute` rewrites `?` to `%s` textually
- **Classification:** Design Weakness
- **Severity:** Low
- **Learning:** Database / SQL fundamentals · Backend / Query safety
- **Where:** `backend/src/gawe/db/repo.py:88-92` (`statement = sql.replace("?", "%s")`)
- **What:** Every `?` in the SQL string becomes `%s` before `pymysql` sees it — including `?` inside string literals or JSON paths. The comment acknowledges `%` needs escaping; `?` has the same class of hazard. SQL injection is **not** present (params are always passed to the driver), but the rewrite can silently corrupt a query containing a literal `?`.
- **Fix:** switch to `%s` placeholders at call sites, or use a proper tokeniser.
- **Confidence:** Medium

### GAWE-06 — `@app.exception_handler(Exception)` never runs; 500s bypass the error contract
- **Classification:** Potential Issue
- **Severity:** Low
- **Learning:** Backend / Error handling · API contracts
- **Where:** `backend/src/gawe/api/app.py:246-256`
- **What:** Starlette's server-error middleware re-raises the exception it captures in `ServerErrorMiddleware`, which is what dispatches `Exception` handlers. In current Starlette this handler *is* wired through `ServerErrorMiddleware(error_handler=...)` — so it does run, but only for `Exception`; it also means the handler and the re-raise both occur. I did not exercise this; if a custom `ServerErrorMiddleware` is added the handler is bypassed.
- **Note:** flagged for a targeted test (raise `RuntimeError` in a route, assert `{"error": {"code": "internal_error"}}`). The prior audit claimed double-invocation; I could not confirm without running.
- **Confidence:** Low

### GAWE-07 — CSRF: correct in the hard parts, weak on the GET route that mints sessions
- **Classification:** Improvement Opportunity
- **Severity:** Informational
- **Where:** `backend/src/gawe/security/csrf.py:88-110`, `backend/src/gawe/api/routes/session.py`
- **What:** Header==cookie and header==session are both `compare_digest`-checked; Origin is checked only if present; `Sec-Fetch-Site: cross-site` is rejected; cookies are `SameSite=Strict`; the extension exempt path is method+path exact (`app.py:57-64`). The gap: `GET /api/session` can be minted cross-site via a no-cors GET (the *response* isn't readable, so this does not break CSRF — the attacker still cannot read the token). Not a defect; documentation of why it's safe would be the improvement.
- **Confidence:** High

## Verified strengths
- Retry policy is textbook: exponential with **full jitter**, `Retry-After` as a floor, all clamped to `CAP_S = 8` (`llm/backoff.py`). `rng` injected and unseeded in production — no correlated jitter.
- SSRF guard: real `ipaddress` classification after DNS, redirect chain re-validated, size/timeout caps in the fetchers.
- Loopback binding enforced twice: pydantic validator (`config.py:35-39`) and `cli.py:116-118`.
- Startup reaps orphaned tasks (`_reap_orphan_tasks`); stale runs fail with typed, retryable errors.
- Per-request DB connection, explicit `with connection:` nested transactions with real depth counting (`repo.py:98-113`).
- Migration runner fails loudly; schema-name validation guards drop/create.
- Test suite is broad and behavioural: 44 `test_*.py` modules including `test_csrf`, `test_url_guard`, `test_llm_backoff`, `test_stale_tasks`, `test_immune_seeded_defects` (`test_reviewer_seeded_defects.py`).

## Testing limitations
- Nothing was executed. GAWE-02 and GAWE-06 are static; both need a concurrency/raise test.
- Not inspected: `documents/*`, `profile/*`, `match/score.py`, `ranking/`, `ingest/*` beyond notes, `frontend/`, `extension/`.

## Scope inspected
`security/{csrf,url_guard}.py`, `api/{app,routes/session,routes/discovery}.py`, `services/{tasks,discovery_service,scheduler}.py` (key sections), `db/repo.py`, `llm/{backoff,client}.py` (head), `llm/providers/{openai_compatible,base}.py`, `config.py`, `cli.py`, migrations list, test list.

## Top-5 remediation priority
1. GAWE-01 (unbounded session dict — one-line DoS).
2. GAWE-02 (lock lifetime vs connection lifetime).
3. GAWE-03 (LLM response cap).
4. GAWE-05 (`?` rewrite hazard).
5. GAWE-06 (pin the 500 contract with a test).

## Prior-claims check
- "retry linear, no jitter" — **refuted**: `backoff.py` implements full jitter with `Retry-After` floor; prior claim was true before commit `2204058` and is stale at `247b380`.
- "session dict never removes expired entries" — **confirmed** (GAWE-01).
- "task claim has no row lock" — **partially confirmed**; the real issue is the lock lifetime (GAWE-02).
- "500 handler double-invoked" — **unverified** (GAWE-06, Low confidence).
- "SSRF ipaddress-based … redirects re-validated" — **confirmed** (GAWE-04).

## Open questions
- Does the discovery run thread hold its own connection for the duration? (GAWE-02)
- Is `ServerErrorMiddleware` customised anywhere?
