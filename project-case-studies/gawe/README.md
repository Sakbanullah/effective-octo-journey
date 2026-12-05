# Gawe — Engineering Case Study

> Part of the [Backend Engineering Lab](../README.md) · Source: `D:\gawe` (branch `main`, one untracked file `frontend/t4.txt`) · GitHub: <https://github.com/Sakbanullah/gawe>
> Inspected: 2026-12-05. Read-only; nothing in the project was changed or run.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary, git state |
| [backend-engineering.md](backend-engineering.md) | FastAPI app, request lifecycle, connection model, async/threads |
| [security-and-data.md](security-and-data.md) | CSRF, URL guard, browser token, consent, secrets, migrations |
| [lessons-learned.md](lessons-learned.md) | Strengths, weaknesses, links to learning topics |

## 1. Purpose

Gawe is a local-first, single-user web app for the Indonesian job search: Master CV → job discovery → eligibility → fit scoring → application documents → approval → export. A React SPA (Vite) talks to a FastAPI backend; a browser extension feeds job postings into the local API; an LLM extracts requirements and drafts documents. Everything runs on one machine against a local MySQL.

Gawe is the **first Python project in this repository**, so it is also the first real evidence behind [01 → Python runtime](../../01-programming-languages-and-runtimes/README.md) and the language selection's Python recommendation for tooling/analysis.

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
- Related learning domains: [01 Programming Languages and Runtime Internals](../../01-programming-languages-and-runtimes/README.md), [02 Computer Networking](../../02-computer-networking/README.md), [04 Database Engineering](../../04-database-engineering/README.md), [06 Concurrency and Parallelism](../../06-concurrency-and-parallelism/README.md), [08 Security Engineering](../../08-security-engineering/README.md), [11 Reliability Engineering](../../11-reliability-engineering/README.md), [12 Testing Engineering](../../12-testing-engineering/README.md)
- Consolidated: [Engineering matrix](../PROJECT-ENGINEERING-MATRIX.md), [Knowledge gaps](../ENGINEERING-KNOWLEDGE-GAPS.md)
