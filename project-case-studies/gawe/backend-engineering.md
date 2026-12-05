# Gawe — Backend Engineering

> Back to [case study](README.md). Evidence: `backend/src/gawe/api/app.py`, `services/{tasks,discovery_service,scheduler}.py`, `jobs/fetch.py`, `db/repo.py`. Read 2026-12-05.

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

**Learning connection:** [04 → Transactions / Locking](../../04-database-engineering/README.md), [04 → Connection handling](../../04-database-engineering/README.md).

## 3. FastAPI and threads

FastAPI runs a `def` (sync) endpoint in a `AnyIO` thread pool (~40 threads by default). Every route uses sync `def` handlers that issue blocking PyMySQL and `urllib` calls. This is a deliberate, coherent model: *the whole app is sync, the event loop is only a dispatcher*. It works because nothing blocks the loop for long except the middleware's `run_in_threadpool` calls, which are correctly offloaded.

**What to study here (a Python-specific runtime lesson):**

- Why `async def` handlers must not call PyMySQL or `urllib.request` directly — a blocking call on the event loop stalls every other request.
- Why the sync-handler + threadpool model is safe here, and where it stops scaling (thread pool exhaustion under long discovery runs).
- The GIL is the reason the `ThreadPoolExecutor` in `_fetch_all` helps only because the work is **I/O bound** (network fetches), not CPU bound.

**Learning connection:** [01 → Event loops / Runtime scheduling](../../01-programming-languages-and-runtimes/README.md), [06 → Thread pools / Async I/O](../../06-concurrency-and-parallelism/README.md).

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

**Learning connection:** [09 → Architectural trade-offs](../../09-software-architecture/README.md).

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

**Learning connection:** [13 → Structured logging / Metrics](../../13-performance-and-observability/README.md), [11 → Exponential backoff](../../11-reliability-engineering/README.md).

## 7. Testing

~45 test modules in `backend/tests/`: `test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_discovery.py` (49.8 KB), `test_discovery_dedupe.py`, `test_assessment.py` (38.5 KB), `test_documents.py`, `test_browser_import.py`, `test_stale_tasks.py`, `test_source_health.py`, `test_provider_integration.py`, and more. Dedicated tests exist for exactly the security mechanisms this study rates highest (CSRF, URL guard, browser token, consent).

**This is the most thoroughly tested project in the laboratory**, and the tests are named after behavior. Whether they pass today was not verified.

**Learning connection:** [12 → Integration testing / Security testing](../../12-testing-engineering/README.md).
