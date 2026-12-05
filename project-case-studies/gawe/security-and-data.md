# Gawe — Security and Data

> Back to [case study](README.md). Evidence: `backend/src/gawe/security/*`, `api/app.py`, `config.py`, `db/repo.py`, `jobs/fetch.py`, `db/migrations/*.sql`, `tests/test_csrf*.py`, `test_url_guard.py`. Read 2026-12-05.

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
| S5 | **CSRF failures are security responses from middleware** that do not pass through the global error handler and may be counted twice for unhandled errors (see [backend-engineering §1](backend-engineering.md)) | `app.py` | Needs improvement |
| S6 | **LLM retry has no jitter** (`sleep(0.2 * attempts)`) | `llm/client.py` | Needs improvement (see [11 → Backoff](../../11-reliability-engineering/README.md#topics)) |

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

Against the other case studies (see [matrix](../PROJECT-ENGINEERING-MATRIX.md)):

- **Best CSRF**: only Gawe binds the token to the server-side session. Raccoon is double-submit only; AgroLedger has none.
- **Best SSRF**: only Gawe blocks private ranges **and** resolves DNS for non-numeric hosts. AgroLedger's guard misses RFC1918 and has IPv6-normalization gaps.
- **Best consent model**: none of the others gates outbound AI calls on an explicit consent record.
- **Weakest auth surface**: loopback only, same as TryoutSim; cookie flags verified (HttpOnly + SameSite=strict, no `Secure`, immaterial on loopback).
