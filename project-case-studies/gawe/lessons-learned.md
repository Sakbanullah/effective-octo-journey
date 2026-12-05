# Gawe — Lessons Learned

> Back to [case study](README.md).

## 1. What is genuinely strong

1. **CSRF bound to the session.** `validate_csrf` checks header-vs-cookie *and* header-vs-session-token, with Origin and `Sec-Fetch-Site` as defence in depth, all with `secrets.compare_digest`. This is the reference implementation in the laboratory. [08 → CSRF](../../08-security-engineering/README.md#topics).
2. **SSRF that uses the standard library's semantics.** `ipaddress.is_private / is_loopback / is_link_local / is_multicast / is_reserved / is_unspecified` after DNS resolution, plus per-redirect re-validation. Python's `ipaddress` is where Gawe beats the string-prefix guard in AgroLedger. [08 → SSRF](../../08-security-engineering/README.md#topics).
3. **Loopback enforced in config.** `only_loopback` makes the security boundary a validation rule. [00 → Configuration management](../../00-engineering-foundations/README.md).
4. **One connection per request, and workers never touch it.** The comment in `_fetch_all` shows the author knew PyMySQL connections are not thread-safe. [04 → Connection pooling](../../04-database-engineering/README.md#topics), [06 → Concurrent data access](../../06-concurrency-and-parallelism/README.md#topics).
5. **A migration that aborts startup.** Serve only on a fully migrated schema. [04 → Migrations](../../04-database-engineering/README.md).
6. **Crash recovery as a first-class feature.** Heartbeats, `reap_stale` at startup and on schedule, and per-type failure messages. [11 → Failure handling](../../11-reliability-engineering/README.md#topics).
7. **Consent + call audit for external AI.** The closest thing in the laboratory to privacy-by-design. [08 → Secrets / data handling](../../08-security-engineering/README.md#topics).
8. **A dedicated test module per security mechanism** (`test_csrf.py`, `test_csrf_exemption.py`, `test_url_guard.py`, `test_consent.py`, `test_stale_tasks.py`). [12 → Security testing](../../12-testing-engineering/README.md#topics).
9. **Explicit browser-extension trust boundary.** A separate bearer token, hashed at rest, a path-and-method-scoped CSRF exemption, and a 32-char-id CORS regex.

## 2. What is weak

| Weakness | Shape | Where |
|---|---|---|
| No retry jitter | Synchronised retries | `llm/client.py` `sleep(0.2 * attempts)` |
| Abandoned threads | `cancel_futures` stops queued, not running, work | `discovery_service._fetch_all` |
| Unbounded session dict | Insert-only, expired sessions never removed | `api/routes/session.py` |
| Double-invoked 500 handler | `ExceptionMiddleware` re-raises into `ServerErrorMiddleware` | [backend-engineering §1](backend-engineering.md) |
| No inbound rate limit, no CSP, no `no-store` | Headers and throttling absent | [security-and-data §2](security-and-data.md) |
| Stale AGENTS.md status | Says "Perencanaan, belum ada implementasi"; 18k lines exist | `AGENTS.md` |

The shape across these: **the deep mechanisms (CSRF, SSRF, crash recovery, DB threading) are correct, and the gaps are at the periphery of a request (headers, throttling) or of a background job (retry jitter, abandoned work).** That is the opposite profile from AgroLedger, where the periphery is fine and the deep financial invariants are the weak spot.

## 3. Python-specific learning this project opens

| Topic | Evidence | Depth |
|---|---|---|
| Sync handlers on a thread pool vs `async def` | every route is `def`; middleware uses `run_in_threadpool` | [01 → Event loops](../../01-programming-languages-and-runtimes/README.md#topics) |
| Why a blocking driver + `async def` would break the app | PyMySQL has no async API | [01 → Runtime architecture](../../01-programming-languages-and-runtimes/README.md#topics) |
| The GIL and I/O-bound threads | `ThreadPoolExecutor` used only for network fetches | [06 → Thread pools](../../06-concurrency-and-parallelism/README.md#topics) |
| `pydantic` validation as a boundary | `ConfigDict(extra="forbid")`, `Field(max_length=50)` | [03 → Input validation](../../03-http-and-api-engineering/README.md#topics) |
| Context managers as transaction scopes | `with connection:` at 5 sites | [04 → Transactions](../../04-database-engineering/README.md) |

This is the first project in the laboratory where [01 Programming Languages and Runtime Internals](../../01-programming-languages-and-runtimes/README.md) has a Python runtime to study directly, not just Go/Rust theory.

## 4. Experiments this project makes possible (not run)

1. **Middleware order effect.** Hit a mutating route with no CSRF token; assert the DB middleware never opens a connection (instrument `repo.connect`). Proves the security-before-resource order.
2. **Retry storm.** Point the LLM client at a fake provider returning 503; record retry timestamps for 10 concurrent callers; observe the clustering that jitter would break.
3. **Abandoned workers.** Start a discovery run against a server that hangs; measure the thread count after the run returns. Proves `shutdown(wait=False)` leaves threads.
4. **Session growth.** Call `GET /api/session` N times; inspect `len(app.state.sessions)`. Trivial, and a good first property-style test.

All are read-only demonstrations against fakes; none requires touching the real project's data.
