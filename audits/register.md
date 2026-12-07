# Consolidated Bug Register — five reference repositories

> Authoritative register. Per-repository detail lives in `audit-agroledger.md`, `audit-gawe.md`, `audit-tryoutsim.md`, `audit-raccoon-coffee.md`, `audit-bapas-oku.md` (same folder). Compiled 2026-12-07. Every row was read from source at the pinned SHA; nothing was executed.
>
> **Ratings.** Critical = key compromise or catastrophic data loss. High = an attacker or a normal user can cause wrong money/state/access, or the safety net (tests, auth) is absent. Medium = a real bug with limited reachability or moderate impact. Low = correctness nit. Informational = observation.
>
> **Nothing here was verified by running the repos.** Every finding is static. Items whose *consequence* depends on runtime semantics (MySQL DDL on populated tables, Starlette handler wiring, lock lifetime) are marked in the per-repo files.

| ID | Repo | Finding | Classification | Severity | Domain | Topic | Status |
|---|---|---|---|---|---|---|---|
| BAPAS-01 | Bapas OKU | JWT secrets have hardcoded fallbacks | Confirmed Vulnerability | **Critical** | Cybersecurity | Session & JWT security | Open |
| BAPAS-02 | Bapas OKU | `backend/.env` in git history | Confirmed Vulnerability | **Critical** (until rotated) | Cybersecurity | Secrets management | Open |
| AGRO-01 | AgroLedger | Client sets `Sale.status` on create | Confirmed Bug | High | Backend Engineering | API validation / mass assignment | Open |
| BAPAS-04 | Bapas OKU | Auth decision by path substring | Confirmed Vulnerability | High | Cybersecurity | Broken access control | Open |
| BAPAS-05 | Bapas OKU | CORS reflects origin + `SameSite=None` refresh cookie | Confirmed Vulnerability | High | Cybersecurity | API security / CORS | Open |
| RC-01 | Raccoon Coffee | Backend tests git-ignored (none in repo) | Missing Safeguard | High | Testing & Quality | Test automation | Open |
| TS-01 | TryoutSim | Score written outside transaction, then status claimed | Confirmed Bug | High | Database Engineering | ACID & transactions | Open |
| TS-02 | TryoutSim | Server-side expiry not enforced at submit | Confirmed Bug | High | Backend Engineering | Business rules | Open |
| AGRO-03 | AgroLedger | SSRF classifier misses private ranges + decimal IPs | Confirmed Vulnerability | Medium | Cybersecurity | SSRF | Open |
| AGRO-02 | AgroLedger | Opening-balance read-then-create race | Confirmed Bug | Medium | Database Engineering | Race conditions | Open |
| AGRO-04 | AgroLedger | Unbounded LLM response body | Missing Safeguard | Medium | Reliability Engineering | Failure handling | Open |
| AGRO-05 | AgroLedger | No authentication on the API; binds 0.0.0.0 | Design Weakness | Medium | Cybersecurity | Authentication | Open |
| AGRO-06 | AgroLedger | Hardcoded DB credentials; pool of 5 | Design Weakness | Medium | DevOps / CI/CD | Configuration | Open |
| AGRO-08 | AgroLedger | Lock-order checker never called | Design Weakness | Medium | Database Engineering | Locking & deadlocks | Open (working-tree fix) |
| AGRO-10 | AgroLedger | No `*.spec.ts`; checks not run | Missing Safeguard | Medium | Testing & Quality | Test strategy | Open |
| BAPAS-03 | Bapas OKU | Refresh token plaintext, no rotation/revocation | Design Weakness | Medium | Cybersecurity | Session management | Open |
| BAPAS-06 | Bapas OKU | No login rate limit | Missing Safeguard | Medium | Cybersecurity | Abuse prevention | Open |
| BAPAS-07 | Bapas OKU | No role check on wajib-lapor/buku-tamu | Confirmed Vulnerability | Medium | Cybersecurity | RBAC | Open |
| BAPAS-08 | Bapas OKU | `LAINNYA` rejected by schema behind the mapper | Confirmed Bug | Medium | Database Engineering | Data integrity | Open |
| BAPAS-09 | Bapas OKU | DDL from request handlers, no migration records | Design Weakness | Medium | Database Engineering | Migrations | Open |
| BAPAS-11 | Bapas OKU | No tests, no CI | Missing Safeguard | Medium | Testing & Quality | Test automation | Open |
| BAPAS-12 | Bapas OKU | Unvalidated anonymous uploads served from API origin | Confirmed Vulnerability | Medium | Cybersecurity | Secure file upload | Open |
| GAWE-01 | Gawe | Session dict never evicted (unauthenticated DoS) | Confirmed Bug | Medium | Backend Engineering | Session management | Open |
| GAWE-02 | Gawe | Run lock held by a request-scoped connection | Potential Issue | Medium | Concurrency / Reliability | Locking | Needs run |
| GAWE-03 | Gawe | LLM response unbounded | Missing Safeguard | Low-Med | Reliability Engineering | Failure handling | Open |
| RC-03 | Raccoon Coffee | PENDING photos publicly servable | Potential Issue | Low | Cybersecurity | Access control | Open |
| RC-02 | Raccoon Coffee | Moderation is a blind status write | Design Weakness | Low | Software Architecture | State machines | Open |
| TS-03 | TryoutSim | Config ignores `durationMinutes` | Potential Issue | Medium | Backend Engineering | Configuration | Needs run |
| TS-04 | TryoutSim | Unmounted `/purge`, unpaginated list, double-reject | Missing Safeguard | Medium | Reliability / API | Resource limits | Open |
| TS-05 | TryoutSim | `candidateHash` ignores digits outside the stem (working tree) | Confirmed Bug | Medium | Backend Engineering | Data integrity | Working tree |
| RC-05 | Raccoon Coffee | Revocation secret resolved at two call sites | Potential Issue | Informational | Cybersecurity | Session revocation | Open |
| RC-06 | Raccoon Coffee | CSRF header normalisation verified correct (not a finding) | Improvement Opportunity | Informational | Cybersecurity | CSRF | Closed — verified good |
| AGRO-07 | AgroLedger | Hardcoded CORS origin; no error filter | Design Weakness | Low | Backend Engineering | API contracts | Open |
| AGRO-09 | AgroLedger | Whole-range loads for cash-flow sums | Potential Issue | Low | Performance | Database performance | Open |
| AGRO-11 | AgroLedger | No shutdown hooks; no observability | Missing Safeguard | Low-Med | Production Engineering | Observability | Open |
| AGRO-12 | AgroLedger | Hardcoded port | Improvement Opportunity | Informational | DevOps | Configuration | Open |
| AGRO-13 | AgroLedger | Retry delays fixed, no jitter, no `Retry-After` | Improvement Opportunity | Low | Reliability Engineering | Exponential backoff & jitter | Open |
| BAPAS-10 | Bapas OKU | Accept mapping overwrites distinct columns | Confirmed Bug | Low | Database Engineering | Data integrity | Open |
| GAWE-04 | Gawe | SSRF guard bypasses all covered; pin `::ffff:` test | Improvement Opportunity | Low | Cybersecurity | SSRF | Open |
| GAWE-05 | Gawe | Textual `?`→`%s` rewrite | Design Weakness | Low | Database Engineering | Query safety | Open |
| GAWE-06 | Gawe | 500-handler wiring unverified | Potential Issue | Low | Backend Engineering | Error contracts | Needs test |
| GAWE-07 | Gawe | GET /session CSRF reasoning undocumented | Improvement Opportunity | Informational | Cybersecurity | CSRF | Open |
| RC-04 | Raccoon Coffee | CSRF token not bound to session | Design Weakness | Low | Cybersecurity | CSRF | Open |
| TS-06 | TryoutSim | Loopback default overridable, unbounded `Retry-After`, dead taxonomy check, frozen `answerKeysJson` | Potential Issue | Low | DevOps / Reliability | Configuration | Open |

## Scope not covered
- Dependency CVE scan of any repository (no advisory DB consulted; not reported).
- Frontend code of TryoutSim, Raccoon Coffee, Bapas (backend-only audit).
- `docs/UTANG-TEKNIS.md`, `ANALISIS-CELAH-FITUR.md` of Bapas not checked beyond the two audit docs.
- Whether the tryoutsim working-tree test file (`session-roster.db.test.js`, referenced in the TryoutSim hand-back) would pass — line-level cite was lost with the subagent file; re-check before quoting the report.

## Manual verification needed (not findings)
| ID | Run this | File |
|---|---|---|
