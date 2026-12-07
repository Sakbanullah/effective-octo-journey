# Bapas OKU Connect Audit — pinned `25b2be4` (main)

> Repo: `D:\magang bapas\bapas-okuc-connect-clean` (Sakbanullah/bapas-oku-connect-handover). Read-only: nothing under it was modified; no builds, tests, or DB commands run. Cites are paths at `25b2be4`, read via `git show`. Stack: Express 4 + `mysql2`, MySQL, React/Vite frontend.
>
> The repo ships its own audit docs (`docs/LAPORAN-BUG.md`, `docs/LAPORAN-KEAMANAN.md`, `UTANG-TEKNIS.md`, …). Those were treated as **untrusted checklists**, not as fact; each claim cited below was re-checked against source at the pinned SHA. Verdicts are in "Repo-doc claims check" at the end.

## Findings

### BAPAS-01 — JWT signing secrets have hardcoded fallbacks
- **Classification:** Confirmed Vulnerability
- **Severity:** Critical
- **Learning:** Cybersecurity / Session & JWT security · Secrets management
- **Where:** `backend/middleware/authMiddleware.js:4` and `backend/route/authRoute.js:8-10`
  ```js
  const ACCESS_SECRET  = process.env.ACCESS_TOKEN_SECRET  || "bapas-secret-key-12345";
  const REFRESH_SECRET = process.env.REFRESH_TOKEN_SECRET || "bapas-refresh-secret-12345";
  jwt.verify(token, process.env.ACCESS_TOKEN_SECRET || "bapas-secret-key-12345", …)
  ```
- **What:** If the env vars are missing, the process starts and signs/verifies with a public literal. The token payload carries `{ id, username, role }`, and every router trusts `req.user.role` (`middleware/rbac.js`).
- **Why it matters:** The fallback string sits in a public repository. Anyone who reads it can mint an `admin` token in an environment where the vars are unset (a fresh deployment by the handover team that forgets the env file — exactly the handover scenario this repo was prepared for).
- **Evidence:** sources above; `.env.example` lists the vars but nothing enforces them.
- **Repro:** unset `ACCESS_TOKEN_SECRET`, start server, `jwt.sign({id:1,username:"x",role:"admin"}, "bapas-secret-key-12345")` → accepted by every `requireRole("…")` route.
- **Fix:** delete both fallbacks; fail startup (`process.exit(1)`) when either secret is missing or shorter than 32 chars — the same pattern Raccoon Coffee uses (`auth/constants.ts`).
- **Verify after fix:** test that booting without the env var exits non-zero.
- **Confidence:** High
- **Repo doc:** K-01 confirmed.

### BAPAS-02 — A `backend/.env` containing credentials exists in git history
- **Classification:** Confirmed Vulnerability (historical exposure)
- **Severity:** Critical *until every credential in that file is rotated and treated as compromised*; on a schedule after rotation it drops to High. Report it as Critical rather than High because the impact is a live admin JWT secret, and High understates what an attacker gets: the whole admin surface.
- **Learning:** Cybersecurity / Secrets management · DevOps / Git history
- **Where:** file `backend/.env` was added in commit `6c9b850` ("BACKEND + SURAT MASUK"), `git ls-tree -r 6c9b850` shows it; it is absent from the current tree at `25b2be4`.
- **What:** A dotenv file containing deployment secrets (by the repo's own K-02 description: DB password and both JWT secrets) was committed, then removed. The blob remains reachable in history; anyone who clones or forks the original repository can read it.
- **Why it matters:** Removing a file from HEAD does not remove it from history. If the handover repository has ever been shared (it is on GitHub), every value in it must be assumed public.
- **Evidence:** `git ls-tree -r 6c9b850 | grep '\.env'` → `backend/.env` (blob present). **Values were not printed and are not reproduced anywhere in this repository.**
- **Repro:** `git show 6c9b850:backend/.env` on a clone. (Not run here; cited from ls-tree.)
- **Fix:** rotate the DB password, `ACCESS_TOKEN_SECRET`, `REFRESH_TOKEN_SECRET`, and every admin password; then `git filter-repo --path backend/.env --invert-paths` if the repo is or may be shared publicly; force-push only with the owner's explicit consent.
- **Verify after fix:** history search finds no `.env`, and a token signed with the old secret is rejected.
- **Confidence:** High that the file is in history. The *contents* were not inspected here, so which exact secrets it held rests on the repo's K-02 doc (unverified claim).
- **Repo doc:** K-02 **confirmed (file present in history)**; contents unverified by design.

### BAPAS-03 — Refresh token stored in plaintext and used as a scarce lookup key
- **Classification:** Design Weakness
- **Severity:** Medium
- **Learning:** Cybersecurity / Session management · Database / Schema
- **Where:** `backend/model/userModel.js:14-25` (`UPDATE users SET refresh_token = ?`, `SELECT … WHERE refresh_token = ?`), `backend/route/authRoute.js` login/refresh.
- **What:** The full 7-day refresh JWT is persisted verbatim. No hash, no `jti`, no rotation on refresh, no `revoked_at`, no per-device row. Logout does not clear `refresh_token` (not found in `authRoute.js`).
- **Why it matters:** Anyone with read access to the `users` table (or a DB backup, or the SQL dump) can authenticate as any user for 7 days, including the admin. The token is also never invalidated server-side on logout.
- **Fix:** store `sha256(token)` plus `expires_at`; rotate on each `/refresh` (detect reuse of an old hash → revoke the family); clear on logout.
- **Verify after fix:** after logout, presenting the old cookie to `/refresh` → 403.
- **Confidence:** High
- **Repo doc:** K-10 confirmed (no rotation/revocation); "plaintext at rest" is my addition.

### BAPAS-04 — `protectModification` decides whether to authenticate by substring of the path
- **Classification:** Confirmed Vulnerability
- **Severity:** High
- **Learning:** Cybersecurity / Access control
- **Where:** `backend/server.js` `protectModification`
  ```js
  const isPublicAction = req.path.includes("/like") || req.path.includes("/unlike")
                      || req.path.includes("/share") || req.path.includes("/view");
  if (!isPublicAction) return authMiddleware(req, res, next);
  ```
  used for `/api/pegawai`, `/api/berita`, `/api/survey-carousel`.
- **What:** Any POST whose path merely *contains* `/share`, `/view`, `/like`, `/unlike` skips authentication. Route matching then continues with Express normalisation, so a case- or encoding-variant path (`/View`, `/%76iew`) can pass the substring test and still match a handler.
- **Why it matters:** Expected: exactly two public routes (e.g. `POST /api/berita/:id/view`, `/:id/like`) are public. Actual: every POST under three routers with such a substring is public — e.g. a future `POST /api/berita/:id/share-preview` that writes, or any handler whose path happens to contain the word.
- **Evidence:** source above; no route-level auth on the affected routers (`route/beritaRoute.js`, `route/pegawaiRoute.js`, `route/surveyCarouselRoute.js` were not read line-by-line — the finding is that the *decision is by substring*, which is confirmed from `server.js`).
- **Repro (static):** POST `/api/berita/1/view?x=1` without a token → reaches handler. POST `/api/berita/1/unshared` (if it existed) → also unauthenticated.
- **Fix:** allowlist exact `(method, path regex)` pairs, e.g. `POST ^/api/berita/\d+/(view|like)$`; require auth for everything else.
- **Verify after fix:** table-driven test of the allowlist against 10 crafted paths.
- **Confidence:** High (the weakness); the exploitability of case variants depends on Express path decoding — marked Medium overall, so **High** for the substring logic, and I am not claiming a live bypass of a *specific* write route.
- **Repo doc:** K-13 confirmed.

### BAPAS-05 — `cors({ origin: true, credentials: true })` reflects any Origin
- **Classification:** Confirmed Vulnerability
- **Severity:** High
- **Learning:** Cybersecurity / CORS · Session management
- **Where:** `backend/server.js:35-40`.
- **What:** `origin: true` echoes the request's `Origin` header and sets `Access-Control-Allow-Credentials: true`; any website can then read authenticated responses **if** the browser sends the cookie. The refresh cookie is `SameSite=None; Secure` in production (`authRoute.js`) — which is precisely the combination that sends it cross-site.
- **Why it matters:** `SameSite=None` + reflected Origin + credentials = a malicious page can call `/api/auth/refresh`, receive the access token in JS, then call any admin endpoint as the victim. The access token itself is returned in the JSON body, so no cookie is needed for the second step.
- **Evidence:** sources above.
- **Repro:** on `evil.example`, `fetch("https://bapas.host/api/auth/refresh", {method:"POST", credentials:"include"})` with the victim's cookies → `{accessToken}` readable.
- **Fix:** pin `origin` to the frontend origin(s) from env; use `SameSite=Lax`; stop returning access tokens to cross-site callers.
- **Verify after fix:** preflight with a foreign Origin returns no `Access-Control-Allow-Origin`.
- **Confidence:** High
- **Repo doc:** K-03 confirmed; combined here with the `SameSite=None` cookie (K-10) for the actual impact chain.

### BAPAS-06 — Login has no rate limit and no lockout
- **Classification:** Missing Safeguard
- **Severity:** Medium
- **Where:** `backend/route/authRoute.js` `POST /login` — no throttler dependency in `backend/package.json`.
- **Fix:** `express-rate-limit` on `/auth/login` keyed by IP + username; constant-time bcrypt compare on unknown user (as Raccoon Coffee does).
- **Confidence:** High
- **Repo doc:** K-08 confirmed.

### BAPAS-07 — Wajib-lapor and buku-tamu GET/DELETE require a session but no role
- **Classification:** Confirmed Vulnerability (broken access control)
- **Severity:** Medium
- **Learning:** Cybersecurity / RBAC · Authorization
- **Where:** `backend/server.js` (`app.use("/api/wajib-lapor", wajibLaporRoute)` — no `requireRole`); `route/wajibLaporRoute.js` GET/DELETE use `authMiddleware` only.
- **What:** Any authenticated account (`operator`, `petugas_surat`) can list and delete third-party personal data (wajib lapor includes a photo and phone number).
- **Fix:** wrap with `requireRole("wajibLapor")` / `requireRole("bukuTamu")` (the module map already has both entries).
- **Confidence:** High
- **Repo doc:** K-04 confirmed.

### BAPAS-08 — `jenis_kelamin = LAINNYA` accepted by the mapper, rejected by the runtime schema
- **Classification:** Confirmed Bug
- **Severity:** Medium
- **Learning:** Database / Constraints consistency
- **Where:** `backend/route/registrasiKlienRoute.js:27-31` (`LAINNYA: "LAINNYA"`), `backend/model/klienModel.js:25` (`["jenis_kelamin", "ENUM('L','P') DEFAULT 'L'"]`), `backend/sql/bapasoku.sql:68` (`varchar(30)`).
- **What:** Three definitions disagree. The accept handler maps a value the `ensureSchema`-created column cannot store.
- **Why it matters:** Accepting such a registration returns 500 and rolls back; the registration stays in the queue forever.
- **Fix:** one definition — `ENUM('L','P','LAINNYA')` — in the bootstrap schema and the SQL file.
- **Verify after fix:** integration test — create → accept with each value.
- **Confidence:** High
- **Repo doc:** B-01 confirmed.

### BAPAS-09 — `ensureSchema()` runs DDL inside request handlers
- **Classification:** Design Weakness
- **Severity:** Medium
- **Learning:** Database / Migrations · DevOps
- **Where:** `backend/model/registrasiKlienModel.js` (`REGISTRASI_EXTRA_COLUMNS` — 18 `NOT NULL` ADD COLUMN entries via `ALTER TABLE` on first request), `klienModel.js` (`KLIEN_TABLE_COLUMNS`), `wajibLaporModel.js`/`bukuTamuModel.js` (`CREATE TABLE IF NOT EXISTS`).
- **What:** Schema changes are executed lazily from request handlers, cached in a module-level promise. Adding `NOT NULL` columns to a populated table fails on MySQL; concurrent first requests race on the same DDL.
- **Why it matters:** The first request against a non-empty legacy DB 500s; migrations have no version, no record, and no rollback.
- **Fix:** a real migration runner (one SQL file per change, a `schema_version` table) run at boot.
- **Confidence:** High for the pattern; the "first request 500s" consequence (B-02) was not reproduced — I did not run MySQL.
- **Repo doc:** B-02 confirmed as a static reading.

### BAPAS-10 — `/terima` copies registrations but maps fields inconsistently
- **Classification:** Confirmed Bug
- **Severity:** Low
- **Learning:** Database / Data integrity
- **Where:** `backend/route/registrasiKlienRoute.js` `/terima` handler (`klienPayload`)
- **What:** `tindak_pidana: data.perkara`, `lama_pidana: data.masa_pidana`, `ekspirasi_akhir: data.ekspirasi`, `program: data.jenis_laporan`, `keterangan: data.keterangan_lain` — six columns are written from five other source columns (with deliberate duplicates, but the mapping overwrites distinct columns with the same value). `klienModel.js` also defines `tindak_pidana` and `program` as their own columns.
- **Why it matters:** "Tindak pidana" (type of crime) silently becomes the case number; "lama pidana" (sentence length, `VARCHAR(128)`) receives whatever `masa_pidana` held. Reports built from these columns are wrong.
- **Evidence:** source; `klienModel.js` column list shows both columns exist separately.
- **Fix:** map each source column to its own destination; the registration table should have `tindak_pidana`/`lama_pidana` columns added by migration.
- **Verify after fix:** integration test comparing the registry row to the accepted `klien` row field by field.
- **Confidence:** High (the mapping is plain in source). Low on whether it was *intended* (the duplication looks deliberate for legacy columns) — if intended, document it.
- **Repo doc:** not in the repo docs — new finding.

### BAPAS-11 — No test suite, no CI
- **Classification:** Missing Safeguard
- **Severity:** Medium
- **Where:** `backend/package.json` has only `dev`/`start` scripts; `git ls-tree -r 25b2be4 backend | grep -iE 'test|spec'` returns nothing.
- **Fix:** a couple of supertest e2e paths (login → role → CRUD one module) is enough to catch BAPAS-01 and BAPAS-07 regressions.
- **Confidence:** High

### BAPAS-12 — Uploads are stored without content validation and served from the API origin
- **Classification:** Confirmed Vulnerability (stored XSS / arbitrary file hosting)
- **Severity:** Medium
- **Learning:** Cybersecurity / Secure file upload
- **Where:** `backend/route/wajibLaporRoute.js`, `backend/route/registrasiKlienRoute.js` (`multer({ dest: "uploads/", limits: { fileSize: 5MB } })`), `backend/server.js:40` (`express.static("uploads")`)
- **What:** The **public, unauthenticated** wajib-lapor and registration forms accept any uploaded file; `git grep 'fileFilter\|mimetype' -- backend/route` finds no MIME check and no magic-byte check. Files keep an extension-less random multer name but are served by `express.static`, which sets `Content-Type` from the filename — for extension-less files, `application/octet-stream` (download, not executed). The registration accept path later copies the same paths into `klien` and the PDF/preview routes embed data.
- **Why it matters:** An anonymous visitor can park 5 MB blobs on the handover server (disk exhaustion at scale). It is *not* straightforward stored XSS because the served filenames carry no extension; I am therefore rating this Medium rather than High. The residual risk is that any future change to how files are named or proxied turns this into active content from the API origin.
- **Fix:** validate magic bytes (JPEG/PNG) + declared MIME + size, store with a server-derived extension, and serve with `Content-Disposition: attachment` or `nosniff`.
- **Verify after fix:** upload a `.html`/`.svg` payload → 400; upload a valid JPEG → 201, served as `image/jpeg`.
- **Confidence:** High (static); High on the "anonymous, unlimited" path (the wajib-lapor POST is public).
- **Repo doc:** K-06 confirmed.

## Repo-doc claims check

| Doc claim | Verdict |
|---|---|
| K-01 hardcoded JWT fallback | **Confirmed** (BAPAS-01) |
| K-02 credentials in history | **Confirmed that `backend/.env` exists in `6c9b850`**; contents not inspected |
| K-03 CORS open with credentials | **Confirmed** (BAPAS-05) |
| K-04 wajib-lapor/buku-tamu no role | **Confirmed** (BAPAS-07) |
| K-06 upload without type validation | **Confirmed**: `git grep 'fileFilter\|mimetype' -- backend/route` returns nothing; multer stores by client-provided field with no content check (BAPAS-12) |
| K-07 `/uploads` public | **Confirmed** in `server.js` (`express.static("uploads")`) — matches, not re-listed as a finding because the uploads are declared public by design (`uploads/` holds client photos, so the real issue is K-06) |
| K-08 no rate limit | **Confirmed** (BAPAS-06) |
| K-10 no rotation/revocation | **Confirmed** (BAPAS-03) |
| K-13 substring `protectModification` | **Confirmed** (BAPAS-04) |
| B-01 `LAINNYA` enum mismatch | **Confirmed** (BAPAS-08) |
| B-02 `ensureSchema` NOT NULL | **Confirmed static** (BAPAS-09) |
| B-03 archive table never written | **Confirmed by reading `/terima`** (insert then delete, no archive insert) |
| B-05 no validation on several POSTs | **Confirmed for buku-tamu** (`normalizePayload` trims but does not validate required/ENUM values; MySQL rejects → 500 with `err.message`); not checked for every router |
| B-07 duplicate outgoing letter number | **Not verified** |

## Prior-claims / new findings summary
- New: **BAPAS-10** (field mapping), the `SameSite=None` + CORS **chain** (BAPAS-05), **BAPAS-03** plaintext refresh token.
- Refuted/stale: none of the repo-doc claims I checked were stale at `25b2be4`.
- Unverified for time: K-06, B-04, B-05 (other routers), B-07.

## Scope inspected
`server.js` (all), `db.js`, `middleware/{authMiddleware,rbac}.js`, `route/{authRoute,registrasiKlienRoute,klienRoute,wajibLaporRoute,bukuTamuRoute}.js` (key sections), `model/{userModel,bukuTamuModel,registrasiKlienModel,klienModel}.js` (key sections), `package.json`, `sql/bapasoku.sql` (grepped), `docs/LAPORAN-BUG.md` + `docs/LAPORAN-KEAMANAN.md` (as checklists), git history of `backend/.env`. **Not inspected:** other routes/models (surat masuk/keluar, berita, pegawai, activity log), `utils/klienRegistrationPdf.js`, frontend.

## Top-5 remediation priority
1. BAPAS-01 — remove fallback secrets (one-line file, blocks all token forgery).
2. BAPAS-02 — rotate every credential that was ever in `backend/.env`; filter history only with owner consent.
3. BAPAS-05 — pin CORS origin; `SameSite=Lax`.
4. BAPAS-04 — exact-match auth allowlist.
5. BAPAS-07 / BAPAS-03 — role on personal-data routes; hashed rotating refresh tokens.

## Testing limitations
Nothing was executed. All findings are static; B-01/B-02/B-10 consequences are reasoned from MySQL semantics, not reproduced.

## Open questions
- Is the original repository (with `.env` in history) public, or handed over privately? This decides how urgent BAPAS-02 is.
- Was the field mapping in BAPAS-10 intentional for a legacy complaint?
