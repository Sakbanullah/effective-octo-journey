# Gawe — project case study

> Consolidated from the six pre-redesign case-study files (2026-12-05/06) during the 2026-12-07 redesign. Every heading is preserved, in file order; the "Source" note under each heading names the original file. Findings referenced here are audited in [`audits/gawe.md`](../../audits/gawe.md).

## Contents

- [File README.md](#README)
- [File backend-engineering.md](#backend-engineering)
- [File lessons-learned.md](#lessons-learned)
- [File security-and-data.md](#security-and-data)

---

## README

<sub>Source: `project-case-studies/gawe\README.md`</sub>

> Part of the [Backend Engineering Lab](../../README.md) · Source: `D:\gawe` (branch `main`, one untracked file `frontend/t4.txt`) · GitHub: <https://github.com/Sakbanullah/gawe>
> Inspected: 2026-12-05. Read-only; nothing in the project was changed or run.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary, git state |
| [backend-engineering.md](#backend-engineering) | FastAPI app, request lifecycle, connection model, async/threads |
| [security-and-data.md](#security-and-data) | CSRF, URL guard, browser token, consent, secrets, migrations |
| [lessons-learned.md](#lessons-learned) | Strengths, weaknesses, links to learning topics |

## 1. Purpose

Gawe is a local-first, single-user web app for the Indonesian job search: Master CV → job discovery → eligibility → fit scoring → application documents → approval → export. A React SPA (Vite) talks to a FastAPI backend; a browser extension feeds job postings into the local API; an LLM extracts requirements and drafts documents. Everything runs on one machine against a local MySQL.

Gawe is the **first Python project in this repository**, so it is also the first real evidence behind [01 → Python runtime](../../curriculum/README.md) and the language selection's Python recommendation for tooling/analysis.

## 2. Stack (verified)

| Layer | Technology | Evidence |
|---|---|---|
| Backend language | Python 3.11 (`>=3.11,<3.12`) | `backend/pyproject.toml` |
| Framework | FastAPI 0.142 + Uvicorn 0.54 | `pyproject.toml`, `api/app.py` |
| Validation | Pydantic v2.13 | `pyproject.toml`; `ConfigDict(extra="forbid")` in routes |
| Database | MySQL via **PyMySQL** (no ORM) + hand-written SQL migrations | `db/repo.py`, `db/migrations/*.sql` |
| Documents | PyMuPDF, python-docx | `pyproject.toml` |
| Browser automation | Playwright | `pyproject.toml` |
| Secrets | `keyring` (OS credential store) | `config.py` `resolve_api_key` |
| LLM | Custom `LLMClient` + provider adapters (OpenAI-compatible, synthetic) | `llm/` |
| Frontend | React 19.3 + Vite 8.3 + Vitest | `frontend/package.json` |
| Extension | Chrome extension (`chrome-extension://`, 32-char id) | `extension/`, `api/app.py` CORS regex |
| Tests | pytest 8.4 + httpx | `backend/tests/` (~45 test modules) |

**Scale:** 18,211 lines of Python in `backend/src/gawe` across 15 modules; 97 commits; docs-first project (`PLAN.md` 160 KB, `docs/` with ADRs, phases, domains, source-of-truth).

## 3. Scope of inspection

Inspected closely: `api/app.py` (the whole request pipeline), `security/{csrf,url_guard,browser_token}.py`, `db/repo.py` and all migration filenames, `services/tasks.py`, `services/discovery_service.py` `_fetch_all`, `jobs/fetch.py` (rate limiter, redirect policy), `llm/client.py` retry loop, `config.py` `resolve_api_key`, `api/routes/tasks.py`, test inventory.

Not inspected: most route handlers in depth, the document generation/export pipeline, Playwright flows, the frontend, the extension.

**Documentation caution:** `AGENTS.md` says "Status: Perencanaan. Belum ada implementasi" while `docs/README.md` says Phase 1–3 are running and the source tree has 18k lines. Per the repository's own rule ("verify implementation from source"), this case study reports from source. The AGENTS.md header is stale.

## 4. Git state

Branch `main`, clean except untracked `frontend/t4.txt` (a captured Vitest run output). 97 commits, latest `f3e8597 feat(ui): …`.

## 5. Verified implementation summary

Genuinely strong, verified:

- **CSRF that actually binds the token to a session.** `security/csrf.py` `validate_csrf` checks, in order: safe method, active non-expired session, Origin allowlist, `Sec-Fetch-Site` not cross-site, header **and** cookie present, header == cookie (constant-time), header == session's token, session cookie == session id. That is a complete double-submit *plus* server-side binding — stronger than Raccoon Coffee's unbound double-submit.
- **A per-request database connection, never shared.** `api/app.py` `db_session` middleware opens a connection per `/api/` request, rolls back on exception, closes in `finally`. `repo.py` states "The application never shares a connection between requests". PyMySQL connections are not thread-safe; this is the correct response to FastAPI running sync endpoints on a thread pool.
- **Workers never touch the connection.** `discovery_service._fetch_all` reads ETags "on the caller's thread: the fetch workers must not touch the shared MySQL connection", then fans out to a `ThreadPoolExecutor` with a global deadline.
- **SSRF guard with real semantics.** `security/url_guard.py`: HTTPS only, no credentials, blocks `.local`/`.internal` and metadata hostnames, resolves DNS and rejects any private/loopback/link-local/multicast/reserved/unspecified address, only ports 443/8443, and every redirect re-validated with a cap of 5.
- **Explicit extension trust boundary.** The `chrome-extension://` CORS regex is scoped to `POST /api/import/browser` only (`_is_extension_import` checks path **and** method), authenticated by a bearer token stored **as a SHA-256 hash** and compared with `hmac.compare_digest`.
- **Host rate limiting shared across requests** (`HostRateLimiter` on `app.state`), bounded by `MAX_WORKERS = 3`, `MIN_INTERVAL_S = 1.0`, plus an explicit registrable-domain check for redirects with a public-suffix list (`evil.co.id` ≠ `bank.co.id`).
- **Crash recovery for background work.** Tasks are rows with heartbeats; `reap_stale` fails `queued`/`processing` tasks whose heartbeat stopped; startup reaps every unfinished task ("nothing owns them yet").
- **Startup that fails loudly.** `lifespan` runs `ensure_schema` then `migrate` in a threadpool and lets a `MigrationError` propagate: "a failed migration raises; the server must not start serving".
- **Structured error contract.** One `ApiError`, one `error_payload`, one `RequestValidationError` handler with capped details (50), a catch-all 500 that logs only the exception type, and a request id passed through.
- **Consent gate for cloud LLM.** `LLMClient.generate` calls `consent_store.require()` when `cloud_consent_required`, and every call is logged to `llm_call` with metadata.
- **Safety rails around test schemas.** `validate_schema_name` / `require_test_schema`: only `gawe_test_*` may be dropped.

Weak or concerning (evidence in linked docs):

- **LLM retry backoff is linear with no jitter** (`self.sleep(0.2 * attempts)`), so retries synchronise across callers — the classic retry-storm shape. [lessons §2]
- **The discovery run is the long-running unit inside a request.** It fans out to threads from a sync route, holds one connection for the duration, and relies on the deadline rather than worker cancellation (`pool.shutdown(wait=False, cancel_futures=True)`). Blocked fetches are abandoned, not stopped. [backend-engineering §4]
- **There is no task-claim lock (`SELECT … FOR UPDATE`) in the inspected task code**; concurrency between a retry request and a running task relies on status checks. [backend-engineering §5]
- **AGENTS.md status contradicts the source** (documentation drift). [§3]

## 6. Known limitations

- Static only; no tests were run (they need MySQL test schemas and would create them).
- The route handlers were skimmed, not traced end-to-end; no workflow (discovery → match → document) was followed to the database.
- The frontend and extension were not audited.

## 7. Links

- Original project: <https://github.com/Sakbanullah/gawe>
- Related learning domains: [01 Programming Languages and Runtime Internals](../../curriculum/README.md), [02 Computer Networking](../../curriculum/README.md), [04 Database Engineering](../../curriculum/README.md), [06 Concurrency and Parallelism](../../curriculum/README.md), [08 Security Engineering](../../curriculum/README.md), [11 Reliability Engineering](../../curriculum/README.md), [12 Testing Engineering](../../curriculum/README.md)
- Consolidated: [Engineering matrix](../../projects/README.md), [Knowledge gaps](../../progress.md)

---

## backend-engineering

<sub>Source: `project-case-studies/gawe\backend-engineering.md`</sub>

> Back to [case study](#). Evidence: `backend/src/gawe/api/app.py`, `services/{tasks,discovery_service,scheduler}.py`, `jobs/fetch.py`, `db/repo.py`. Read 2026-12-05.

## 1. Request pipeline

`create_app` (`api/app.py`) builds the whole stack in one readable function:

```text
ASGI (Starlette)
  ├── CORSMiddleware            # chrome-extension:// regex, POST only
  ├── <routes>                  # session, overview, setup, settings, sources,
  │                             # discovery, matches, applications, documents,
  │                             # exports, tasks, import_browser
  └── SPA fallback (GET /*)     # only if dist/ exists
```

Two `@app.middleware("http")` functions are registered **after** the routes are included:

1. `db_session` — skips non-`/api/` paths; opens a per-request connection (or reuses the injected one in tests), rolls back on exception, closes in `finally`.
2. `csrf_guard` — validates every unsafe method except the extension import.

### Middleware order (verified against Starlette 1.9.0 source)

Starlette builds the final stack as `ServerErrorMiddleware → user middleware (outermost first) → ExceptionMiddleware → router`, and `add_middleware` inserts at the front. Since `csrf_guard` is registered last, the effective order is:

```text
ServerErrorMiddleware
  └── csrf_guard          ← runs first
        └── db_session
              └── ExceptionMiddleware (400 / ApiError handlers)
                    └── router (500 handler → ServerErrorMiddleware)
```

Three consequences, all checked in `starlette/middleware/{errors,base}.py`:

1. **A CSRF rejection never opens a database connection.** `csrf_guard` returns its own `JSONResponse` before `db_session` runs. Correct: security check before resource acquisition.
2. **The catch-all `Exception` handler runs twice per unhandled error.** `ExceptionMiddleware` calls the app's `500`/`Exception` handler and **re-raises**; `ServerErrorMiddleware` is also configured with that same handler and calls it again (both then re-raise so the server logs it). Each call runs `logger.error(...)` and builds a payload; only the first response is sent (`response_started` guard). If that handler ever developed a side effect (metrics, alerting, an audit row), it would double-count. **Needs improvement** — with `@app.middleware("http")` (BaseHTTPMiddleware) in the path, registering `app.add_exception_handler(Exception, …)` is the standard way to get double invocation.
3. **The error contract is formatted in two places:** the middleware builds `error_payload(...)` directly and `api/errors.py` `payload_for` formats `ApiError`s elsewhere. **Needs improvement** — one formatting function, used by both, keeps the contract in one file.

## 2. The database model: one connection per request, no ORM

| Decision | Implementation | Assessment |
|---|---|---|
| No ORM | Hand-written SQL via `PyMySQL` + `DictCursor` | Explicit; every query is visible; the cost is manual mapping and migration discipline |
| One connection per request | `db_session` middleware | Correct: PyMySQL connections are not thread-safe, and FastAPI sync endpoints run on a thread pool |
| Transactions | Explicit `with connection:` (5 sites) | The repository explicitly asks for this; most of the code is not in a transaction |
| Migrations | `NNNN_name.sql` applied in order, recorded in `schema_version`, run inside `lifespan` in a threadpool, **fatal on error** | Strong: the server refuses to serve on a half-migrated schema |
| Schema-name safety | `validate_schema_name`, `require_test_schema` (`gawe_test_*` for drops) | Strong: a test helper cannot drop the user's real database |
| Task recovery | heartbeat column + `reap_stale` at startup and on schedule | Strong: no task stays `processing` after a crash |

**Gap found by inspection:** the task claim path has no `SELECT … FOR UPDATE` and `TaskStore.get`/`retry` are plain reads/updates. Two retry requests for the same task can both pass the `status == failed` check before either writes. With a single user and a UI that disables the button this is unlikely, but the protection is *state check*, not *lock*. **Risk requiring testing.**

**Learning connection:** [04 → Transactions / Locking](../../curriculum/README.md), [04 → Connection handling](../../curriculum/README.md).

## 3. FastAPI and threads

FastAPI runs a `def` (sync) endpoint in a `AnyIO` thread pool (~40 threads by default). Every route uses sync `def` handlers that issue blocking PyMySQL and `urllib` calls. This is a deliberate, coherent model: *the whole app is sync, the event loop is only a dispatcher*. It works because nothing blocks the loop for long except the middleware's `run_in_threadpool` calls, which are correctly offloaded.

**What to study here (a Python-specific runtime lesson):**

- Why `async def` handlers must not call PyMySQL or `urllib.request` directly — a blocking call on the event loop stalls every other request.
- Why the sync-handler + threadpool model is safe here, and where it stops scaling (thread pool exhaustion under long discovery runs).
- The GIL is the reason the `ThreadPoolExecutor` in `_fetch_all` helps only because the work is **I/O bound** (network fetches), not CPU bound.

**Learning connection:** [01 → Event loops / Runtime scheduling](../../curriculum/README.md), [06 → Thread pools / Async I/O](../../curriculum/README.md).

## 4. The discovery fan-out (`_fetch_all`, discovery_service.py)

```text
caller thread:  read ETags for each source (DB) ── deadline = now + max_run_seconds
ThreadPoolExecutor(max_workers = 3)
  for each source: future = submit(_fetch_one)
  for each future:  remaining = deadline - now
                    future.result(timeout = remaining)   # bounded wait
  finally:          pool.shutdown(wait=False, cancel_futures=True)
```

Good: a single global deadline bounds the whole run; each source's failure is recorded individually (`_SourceResult`), not raised; workers never touch the database.

**Weakness:** `shutdown(wait=False, cancel_futures=True)` cancels only *queued* futures. A worker blocked in `fetch_source` keeps running until its own HTTP timeout (20 s) expires. Under repeated runs the process can accumulate abandoned threads holding sockets. **Needs improvement** — the run's own timeout is an upper bound on *user-visible* latency, not on *resource* lifetime. The comment says exactly this ("A source still blocked in a fetch is abandoned; its own HTTP timeout bounds it").

Per-host politeness: `HostRateLimiter` on `app.state` (survives requests), `MAX_WORKERS = 3`, `MIN_INTERVAL_S = 1.0`, registrable-domain redirect rule with a public-suffix list.

## 5. State that lives in the process

`app.state` holds the config, the injected connection, `sessions` (the CSRF session table), the LLM client, the limiter, and the scheduler. This is fine for a single-user local app — one process, one user — but it means:

- Sessions and rate limits are lost on restart (by design: restart is also re-login, re-reap).
- The app cannot be horizontally scaled, which matches the product constraint.

**Learning connection:** [09 → Architectural trade-offs](../../curriculum/README.md).

## 6. Observability and reliability

| Concern | Reality | Verdict |
|---|---|---|
| Errors | One `ApiError` + `error_payload`; 500 logs the exception **type only** | Verified, privacy-conscious |
| Request ids | Passed through from `X-Request-Id` | Verified (the app does not *generate* one — a client without the header gets `None`) |
| Logging | Python `logging`, `logging.py` config | Not inspected in depth |
| Metrics / tracing | None found | Not implemented |
| LLM retries | `while attempts <= max_retries`, sleep `0.2 * attempts` | Linear backoff, no jitter, no cap; `consent_required` is non-retryable (correct) |
| Scheduler | `DiscoveryScheduler` background thread (daemon) | Exists; not inspected |
| Startup failure | migration error aborts startup | Verified |

**Learning connection:** [13 → Structured logging / Metrics](../../curriculum/README.md), [11 → Exponential backoff](../../curriculum/README.md).

## 7. Testing

~45 test modules in `backend/tests/`: `test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_discovery.py` (49.8 KB), `test_discovery_dedupe.py`, `test_assessment.py` (38.5 KB), `test_documents.py`, `test_browser_import.py`, `test_stale_tasks.py`, `test_source_health.py`, `test_provider_integration.py`, and more. Dedicated tests exist for exactly the security mechanisms this study rates highest (CSRF, URL guard, browser token, consent).

**This is the most thoroughly tested project in the laboratory**, and the tests are named after behavior. Whether they pass today was not verified.

**Learning connection:** [12 → Integration testing / Security testing](../../curriculum/README.md).

---

## lessons-learned

<sub>Source: `project-case-studies/gawe\lessons-learned.md`</sub>

> Back to [case study](#).

## 1. What is genuinely strong

1. **CSRF bound to the session.** `validate_csrf` checks header-vs-cookie *and* header-vs-session-token, with Origin and `Sec-Fetch-Site` as defence in depth, all with `secrets.compare_digest`. This is the reference implementation in the laboratory. [08 → CSRF](../../curriculum/README.md).
2. **SSRF that uses the standard library's semantics.** `ipaddress.is_private / is_loopback / is_link_local / is_multicast / is_reserved / is_unspecified` after DNS resolution, plus per-redirect re-validation. Python's `ipaddress` is where Gawe beats the string-prefix guard in AgroLedger. [08 → SSRF](../../curriculum/README.md).
3. **Loopback enforced in config.** `only_loopback` makes the security boundary a validation rule. [00 → Configuration management](../../curriculum/README.md).
4. **One connection per request, and workers never touch it.** The comment in `_fetch_all` shows the author knew PyMySQL connections are not thread-safe. [04 → Connection pooling](../../curriculum/README.md), [06 → Concurrent data access](../../curriculum/README.md).
5. **A migration that aborts startup.** Serve only on a fully migrated schema. [04 → Migrations](../../curriculum/README.md).
6. **Crash recovery as a first-class feature.** Heartbeats, `reap_stale` at startup and on schedule, and per-type failure messages. [11 → Failure handling](../../curriculum/README.md).
7. **Consent + call audit for external AI.** The closest thing in the laboratory to privacy-by-design. [08 → Secrets / data handling](../../curriculum/README.md).
8. **A dedicated test module per security mechanism** (`test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_consent.py`, `test_stale_tasks.py`). [12 → Security testing](../../curriculum/README.md).
9. **Explicit browser-extension trust boundary.** A separate bearer token, hashed at rest, a path-and-method-scoped CSRF exemption, and a 32-char-id CORS regex.

## 2. What is weak

| Weakness | Shape | Where |
|---|---|---|
| No retry jitter | Synchronised retries | `llm/client.py` `sleep(0.2 * attempts)` |
| Abandoned threads | `cancel_futures` stops queued, not running, work | `discovery_service._fetch_all` |
| Unbounded session dict | Insert-only, expired sessions never removed | `api/routes/session.py` |
| Double-invoked 500 handler | `ExceptionMiddleware` re-raises into `ServerErrorMiddleware` | [backend-engineering §1](#backend-engineering) |
| No inbound rate limit, no CSP, no `no-store` | Headers and throttling absent | [security-and-data §2](#security-and-data) |
| Stale AGENTS.md status | Says "Perencanaan, belum ada implementasi"; 18k lines exist | `AGENTS.md` |

The shape across these: **the deep mechanisms (CSRF, SSRF, crash recovery, DB threading) are correct, and the gaps are at the periphery of a request (headers, throttling) or of a background job (retry jitter, abandoned work).** That is the opposite profile from AgroLedger, where the periphery is fine and the deep financial invariants are the weak spot.

## 3. Python-specific learning this project opens

| Topic | Evidence | Depth |
|---|---|---|
| Sync handlers on a thread pool vs `async def` | every route is `def`; middleware uses `run_in_threadpool` | [01 → Event loops](../../curriculum/README.md) |
| Why a blocking driver + `async def` would break the app | PyMySQL has no async API | [01 → Runtime architecture](../../curriculum/README.md) |
| The GIL and I/O-bound threads | `ThreadPoolExecutor` used only for network fetches | [06 → Thread pools](../../curriculum/README.md) |
| `pydantic` validation as a boundary | `ConfigDict(extra="forbid")`, `Field(max_length=50)` | [03 → Input validation](../../curriculum/README.md) |
| Context managers as transaction scopes | `with connection:` at 5 sites | [04 → Transactions](../../curriculum/README.md) |

This is the first project in the laboratory where [01 Programming Languages and Runtime Internals](../../curriculum/README.md) has a Python runtime to study directly, not just Go/Rust theory.

## 4. Experiments this project makes possible (not run)

1. **Middleware order effect.** Hit a mutating route with no CSRF token; assert the DB middleware never opens a connection (instrument `repo.connect`). Proves the security-before-resource order.
2. **Retry storm.** Point the LLM client at a fake provider returning 503; record retry timestamps for 10 concurrent callers; observe the clustering that jitter would break.
3. **Abandoned workers.** Start a discovery run against a server that hangs; measure the thread count after the run returns. Proves `shutdown(wait=False)` leaves threads.
4. **Session growth.** Call `GET /api/session` N times; inspect `len(app.state.sessions)`. Trivial, and a good first property-style test.

All are read-only demonstrations against fakes; none requires touching the real project's data.

---

## security-and-data

<sub>Source: `project-case-studies/gawe\security-and-data.md`</sub>

> Back to [case study](#). Evidence: `backend/src/gawe/security/*`, `api/app.py`, `config.py`, `db/repo.py`, `jobs/fetch.py`, `db/migrations/*.sql`, `tests/test_csrf*.py`, `test_url_guard.py`. Read 2026-12-05.

## 1. Security control table

| Control | Implementation | Evidence | Verdict |
|---|---|---|---|
| Session | `gawe_session` cookie; `Session.session_id = token_urlsafe(24)`; 12 h TTL | `security/csrf.py` `new_session`, `SESSION_TTL` | Verified |
| CSRF token | `token_urlsafe(32)`, tied to the session object, echoed in `X-CSRF-Token` and `gawe_csrf` cookie | `validate_csrf` | Verified — **bound** to the session, not just double-submit |
| Origin check | `allowed_origins(host, port)` = server origin + `127.0.0.1:5173` + `localhost:5173` | `csrf.py` | Verified (vite dev origins hardcoded — fine for local dev, a surprise if the port changes) |
| `Sec-Fetch-Site` | cross-site rejected | `csrf.py` | Verified (defence in depth) |
| Extension exemption | Only `POST /api/import/browser`, matched on path **and** method | `app.py` `_is_extension_import` | Verified — narrowly scoped |
| Extension auth | Bearer `X-Gawe-Token`; only a SHA-256 **hash** on disk; `hmac.compare_digest` | `security/browser_token.py` | Verified |
| Extension CORS | `allow_origin_regex=^chrome-extension://[a-p]{32}$`, POST only, `X-Gawe-Token` only | `app.py` | Verified |
| SSRF | HTTPS only, no credentials, blocked hostnames, DNS-resolved IP checked for private/loopback/link-local/multicast/reserved/unspecified, ports 443/8443, redirects re-validated ≤5 | `security/url_guard.py` | Verified — the most complete SSRF guard of the four projects |
| Redirect domain policy | same registrable domain only, with a public-suffix list | `jobs/fetch.py` | Verified |
| Response size / timeout | 5 MB, 20 s | `url_guard.py` | Verified |
| Cloud consent | `LLMClient` refuses without an active consent row when `cloud_consent_required`; every call logged to `llm_call` | `llm/client.py`, `security/consent.py` | Verified |
| Secrets | `keyring.get_password("gawe", ref)`; `GAWE_LLM_API_KEY` env fallback | `config.py` `resolve_api_key` | Verified (OS store) |
| Test-schema safety | only `gawe_test_*` droppable; reserved schemas rejected | `db/repo.py` | Verified |
| App API key | `resolve_api_key` used for **outbound** LLM credentials; no inbound API key — the local session is the inbound auth | `config.py`, `deps.py` | Verified as a design; review whether inbound auth is needed once anything binds beyond loopback |
| Path traversal in SPA | `candidate.resolve()` must have `dist` in its parents; assets/suffixed paths 404 rather than return `index.html` | `app.py` `spa` | Verified |

## 2. Findings

| # | Finding | Evidence | Classification |
|---|---|---|---|
| S1 | **Loopback is enforced by configuration validation, not convention.** `ServerConfig.only_loopback` raises at startup for any host not in `{127.0.0.1, ::1, localhost}`. There is no inbound auth beyond the local session, so binding the port is the security boundary — and the boundary cannot be widened by a config edit. | `config.py` L24–40; `session.py` | Verified — stronger than the other projects' "default is loopback" |
| S2 | **Session and CSRF tokens in an in-process dict** (`app.state.sessions`), lost on restart. Sessions are never evicted: `get_session` inserts, and nothing pops an entry — `validate_csrf` only *rejects* expired sessions (`is_expired`), it does not remove them. Every `GET /api/session` adds a dict entry for the process lifetime. | `api/routes/session.py` L15–16, `csrf.py` L74 | Verified; Needs improvement (slow memory growth; one entry per session request) |
| S3 | **Session cookie flags are correct except `Secure`.** `gawe_session`: `httponly=True, samesite="strict", path="/"`, **no `secure=`**. The CSRF cookie is `httponly=False` (by design), same strict. On `http://127.0.0.1` the cookie never leaves the machine regardless, so the absence of `Secure` is **not exploitable over loopback** — but it is the one flag to set if the app is ever reached over anything else. | `session.py` L18–31 | Verified — minor (defence in depth) |
| S3b | **`GET /api/session` mints a session to anyone who can reach the port, with no CSRF.** That is coherent for loopback + single user, but it means **the cookie flags are the entire inbound defense** and must be confirmed whenever `HOST` changes. The cookie flags are now confirmed (S3). | `session.py` L13–16 | Verified design, local-only |
| S4 | **`browser_token.ensure` mints a new token when one exists** ("Issue a token when none exists; otherwise mint a fresh readable one") — a caller of `ensure` silently invalidates the extension's token | `browser_token.py` | Needs improvement (semantics of the name and behavior disagree) |
| S5 | **CSRF failures are security responses from middleware** that do not pass through the global error handler and may be counted twice for unhandled errors (see [backend-engineering §1](#backend-engineering)) | `app.py` | Needs improvement |
| S6 | **LLM retry has no jitter** (`sleep(0.2 * attempts)`) | `llm/client.py` | Needs improvement (see [11 → Backoff](../../curriculum/README.md)) |

### Missing or absent (Not implemented)

- Refresh tokens / token rotation (session is short-lived and local; acceptable).
- Inbound rate limiting on API routes (local app; the outbound `HostRateLimiter` protects remote hosts, not the local API).
- `Cache-Control: no-store` on API responses with personal data.
- CSP for the SPA (served by the backend; `FastAPI`/Starlette does not add security headers by default and no `SecurityHeadersMiddleware` was found).

## 3. Data model (migrations)

Fourteen numbered SQL migrations (`0001_initial` … `0010_*` inspected by name; later ones present). Verified structure:

| Aspect | Evidence | Verdict |
|---|---|---|
| Primary keys | Every table has a PK (`consent_record`, `llm_call`, `master_cv`, `source_document`, `profile_version`, `source_registry`, `discovery_run`, `discovery_run_source`, `source_fetch`, …) | Verified |
| Unique constraints at the data level | `uq_master_cv_sha256`, `uq_profile_version_number(profile_id, version)`, `uq_profile_version_active(active_key)` | Verified — the "one active profile version" invariant is enforced by a unique key, not application logic |
| Foreign keys | `source_document → master_cv`, `discovery_run_source → discovery_run`, `source_fetch → discovery_run`; later `0007_discovery_fks.sql` adds more | Verified |
| ON DELETE semantics | Not visible in the inspected lines; **unverified** | Unknown |
| CHECK constraints | None seen in the inspected migrations | Unknown |
| Immutability | A shared `schema_version` table with PK | Verified |
| Migration strategy | Forward-only numbered files, recorded in `schema_version`, run at startup, fatal on failure | Verified |
| Dedupe | Job fingerprint migration (`0008_job_fingerprint.sql`) suggests an explicit dedupe key | Verified as intent |

**Assessment:** the schema design is disciplined — no ORM means every constraint is visible, and the uniqueness invariants that matter (one active profile version, CV identity by SHA-256) are in the database. The remaining question is delete behavior: without `ON DELETE` clauses, MySQL's default (`RESTRICT`) applies, which is safe for history but means cleanup must be explicit.

## 4. Comparison on security

Against the other case studies (see [matrix](../../projects/README.md)):

- **Best CSRF**: only Gawe binds the token to the server-side session. Raccoon is double-submit only; AgroLedger has none.
- **Best SSRF**: only Gawe blocks private ranges **and** resolves DNS for non-numeric hosts. AgroLedger's guard misses RFC1918 and has IPv6-normalization gaps.
- **Best consent model**: none of the others gates outbound AI calls on an explicit consent record.
- **Weakest auth surface**: loopback only, same as TryoutSim; cookie flags verified (HttpOnly + SameSite=strict, no `Secure`, immaterial on loopback).

---

## Bapas OKU Connect

Bapas OKU Connect was not covered by the pre-redesign case studies. Its audit is in [`audits/bapas-oku.md`](../../audits/bapas-oku.md).