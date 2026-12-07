# Raccoon Coffee Audit — pinned `fd61b11` (master)

> Repo: `D:\racoon` (Sakbanullah/raccoon-coffee). Read-only: nothing under `D:\racoon` was modified; no builds, tests, DB, or the repo's `poc_*_strix.py` / `verify_*_strix.py` scripts were run. Cites are paths at `fd61b11`, read via `git show fd61b11:<path>`. Stack: NestJS 10, Prisma 6, MySQL, Next.js 13.5.

## Findings

### RC-01 — The entire backend test suite is git-ignored
- **Classification:** Missing Safeguard
- **Severity:** High (for maintainability / regression safety)
- **Learning:** Testing / Test automation · DevOps / CI
- **Where:** `.gitignore:64-65` (`# Local audit and temporary test files` → `/backend/test/`); repo root has `poc_idor_strix.py`, `verify_fix_strix.py` etc. as stray files while `backend/test` is not tracked.
- **What:** `git ls-tree -r fd61b11 | grep -E 'test|spec'` returns **no files**. The security e2e suite, the upload e2e, and the isolated module tests exist only on the local disk.
- **Why it matters:** The prior audit praises "security e2e + isolated checks", but a fresh clone has zero tests and no CI to run them. Every regression since the last local run is invisible. This is the single largest engineering risk in the repo.
- **Fix:** move the suite into tracked paths (`backend/test/` removed from `.gitignore`; move PoC/strix artifacts to an untracked, *differently named* folder), add a CI job (MySQL service + `nest test`).
- **Verify after fix:** fresh clone + `git ls-files backend/test | wc -l` > 0, and CI green.
- **Confidence:** High (static, reproducible)

### RC-02 — `moderatePhoto` is a blind status write; approval and rejection are not state transitions
- **Classification:** Design Weakness
- **Severity:** Low
- **Learning:** Software architecture / Domain modeling (state machines) · Backend / Business rules
- **Where:** `backend/src/photos/photos.service.ts:65-76` (`prisma.photoUpload.update({ data: { status, … } })`)
- **What:** Any admin can move any photo to `APPROVED` or `REJECTED` regardless of its current status, and `removePhoto` deletes by id. There is no `where: { status: 'PENDING' }` guard, no history of prior decisions, no audit row. There is only a single admin role (`backend/src/admin/`), so role abuse is not in play.
- **Why it matters:** Expected: moderation is a one-way PENDING → APPROVED | REJECTED decision, and re-decisions are deliberate. Actual: a "reject" of an approved photo silently unpublishes it and overwrites `reviewedByAdminId`/`reviewedAt`. This is the same "free-string status" family as AgroLedger AGRO-01, at lower stakes.
- **Fix:** conditional update (`updateMany` with `where: { photoId, status: 'PENDING' }`, assert `count === 1`) or an explicit `allowFrom` per target; add a `PhotoModeration` audit row if re-decisions matter.
- **Verify after fix:** e2e — approve → reject → expect 409; approve → approve → 409.
- **Confidence:** High (static)
- **Prior audit:** noted ("moderation has no transition rule") — confirmed.

### RC-03 — PENDING photos are publicly servable by URL
- **Classification:** Potential Issue
- **Severity:** Low
- **Learning:** Cybersecurity / Access control · Backend / File handling
- **Where:** `backend/src/photos/photos.controller.ts` `@Get('uploads/:filename')` (no status check), versus `@Get()` which correctly filters `status: 'APPROVED'` (`photos.service.ts:12`).
- **What:** The listing endpoint only returns approved photos, but any file in `UPLOAD_DIR` is served unauthenticated under `GET /api/photos/uploads/:filename`. The filename is random and only visible to the uploader and admins via API responses (`createPendingUpload` returns `imageUrl`).
- **Why it matters:** The prior audit claims "pending images served by a route that does not check status". That is accurate as a description of the route; the exploitability is limited because the URL is random (≥ timestamp+random) and unguessable. Still: any leaked or logged URL (proxy logs, browser history, screenshots) exposes unmoderated content, including content the admin later rejected.
- **Fix:** serve through a handler that looks up the photo and returns 404 unless `status='APPROVED'` or the requester is an admin. This costs one indexed query per image; add a small in-process cache if needed.
- **Verify after fix:** e2e — upload → GET the uploads URL anonymously → 404; approve → 200.
- **Confidence:** High on the route behaviour; Low on real-world exploitability (needs the random URL).
- **Prior audit:** confirmed, sharpened on exploitability.

### RC-04 — CSRF check is bound to session cookie but the double-submit token is not bound to the session
- **Classification:** Design Weakness
- **Severity:** Low
- **Learning:** Cybersecurity / CSRF
- **Where:** `backend/src/auth/jwt-auth.guard.ts` CSRF block (header `x-csrf-token` must equal cookie `raccoon_csrf` only); `auth.controller.ts` sets both cookies with `SameSite=strict`, `secure` in production.
- **What:** Guard compares header to cookie only. Because `raccoon_csrf` is not HttpOnly (correct for double-submit), it is only protected by `SameSite=Strict` and the same-origin policy. `SameSite=Strict` plus the HttpOnly auth cookie already blocks every cross-site write; the double-submit is defence in depth and is achieved.
- **Why it matters:** Not a defect. A stronger variant would bind the CSRF token to the JWT (`jti` or an HMAC of `adminId|ver`) as Gawe does. A *specific* gap: if the backend is served from a different site than the frontend (the repo assumes Nginx same-site), `SameSite=Strict` would silently break the admin console — a deployment-time trap, not a security hole.
- **Improvement:** derive the CSRF token from the JWT (HMAC with the server secret) so it is stateless and bound to one session, removing the separate cookie.
- **Confidence:** High

### RC-05 — `revokeByToken` bumps `tokenVersion` on any logout request that carries a valid token *and* lacks CSRF protection
- **Classification:** Potential Issue
- **Severity:** Low
- **Learning:** Cybersecurity / Session revocation · CSRF
- **Where:** `backend/src/auth/auth.controller.ts` `@Post('logout')` (no `@UseGuards(JwtAuthGuard)`, by design); `auth.service.ts:revokeByToken` verifies via `jwtService.verifyAsync(token)` **without the secret argument**.
- **What:** `revokeByToken` calls `this.jwtService.verifyAsync(token)` with the module's JwtModule default secret, while `JwtAuthGuard` verifies with `resolveJwtSecret()`. They are the same value today (the module is presumably configured with `resolveJwtSecret()`), but if the module config ever diverges the logout revocation silently stops working. Separately, logout is exempt from CSRF (the guard returns early for `/auth/`), so a cross-site POST to `/auth/logout` **will** log the admin out whenever `SameSite=Strict` does not block the request — with Strict it does not arrive, so this is theoretical.
- **Fix:** pass `{ secret: resolveJwtSecret() }` in `revokeByToken`; document the CSRF exemption remains safe only under `SameSite=Strict`.
- **Verify:** unit test — logout with a token signed under a rotating secret fails to revoke.
- **Confidence:** Medium. Follow-up read of `auth.module.ts` shows `JwtModule.register({ secret: resolveJwtSecret(), … })` and `JwtAuthGuard` calls `resolveJwtSecret()` again at verify time — both read the same env var, so today they agree. The fragility is real (two call sites, one implicit) but not an active bug; dropped to **Informational**.
- **Prior audit:** noted ("logout exempt (NI)") — confirmed in spirit.

### RC-06 — Header-value normalisation is correct; no fix needed (documented so it is not re-reported)
- **Classification:** Improvement Opportunity (documented negative result — not a defect)
- **Severity:** Informational
- **Learning:** Cybersecurity / CSRF
- **Where:** `raccoon-coffee:backend/src/auth/jwt-auth.guard.ts`
- **What:** `normalizedToken = Array.isArray(csrfToken) ? csrfToken[0] : csrfToken`. Express can present a header as string or array; the code handles both.
- **Evidence:** the guard's CSRF block.
- **Confidence:** High
- **Original note:** the one-line entry above.

## Verified strengths
- JWT secret resolution (`constants.ts`): no dev fallback, min length 32, forbidden-default list; production never reads `.env`.
- Server-side revocation via `tokenVersion` with a per-request PK lookup, fresh identity attached to the request (`JwtAuthGuard`).
- Timing-safe login: bcrypt against `DUMMY_HASH` when the admin does not exist (`auth.service.ts`).
- Upload pipeline: multer staging → magic-byte verification with **truncation checks** (JPEG EOI, PNG IEND, GIF trailer) → server-derived filename and extension → rename; declared MIME and client extension must agree; SVG explicitly refused.
- `servePhoto` restricts filename to a generated pattern and `sendFile` root — no path traversal found.
- Startup fails closed: `validateConfig()` before Nest boots; `HOST` defaults `127.0.0.1`; `helmet()`, `trust proxy` only when set; graceful shutdown via `ShutdownService`.
- `removePhoto` only unlinks files under the upload prefix.

## Testing limitations
- Tests are not tracked (RC-01), so nothing could be run or even read from the SHA.
- Dependency CVEs not assessed: I would need to name a specific advisory, and I did not verify version-by-version against an advisory DB in this pass. `next@13.5.11` is a 13.x line; Prisma 6; `jsonwebtoken`/`@nestjs/jwt` versions not checked.

## Scope inspected
`main.ts`, `auth/{auth.controller,auth.service,jwt-auth.guard,constants}.ts`, `photos/{photos.controller,photos.service}.ts`, `uploads/upload.config.ts` (all), `.gitignore`, frontend `middleware.ts`, migration list, `common/pagination-query.dto.ts` (existence only). **Not inspected:** `admin/`, `products/`, `site-images/`, `stories/`, `events/`, `branches/`, `staging-reaper.service.ts`, `image-cleanup.service.ts`, `prisma/schema.prisma` body, frontend app code.

## Top-5 remediation priority
1. RC-01 (tests untracked — nothing protects the rest).
2. RC-03 (pending images public) — before any public deployment.
3. RC-05 (revocation secret path).
4. RC-02 (moderation transitions).
5. RC-04 (CSRF token binding improvement).

## Prior-claims check
- "tests git-ignored" — **confirmed** (RC-01).
- "moderation has no transition rule" — **confirmed** (RC-02).
- "pending images served by a route that does not check status" — **confirmed** descriptively; **downgraded** in severity (random URLs) (RC-03).
- "CSRF double-submit + SameSite; logout exempt" — **confirmed** (RC-04, RC-05).
- "JWT secret fail-fast" — **confirmed**.
- "upload magic bytes, server-derived name, cleanup" — **confirmed**.
- "graceful shutdown, trust proxy guard" — **confirmed**.

## Open questions
- Is `JwtModule` configured with `resolveJwtSecret()`? (RC-05 depends on it.)
- Should rejected photos' files be deleted, or retained for audit?
