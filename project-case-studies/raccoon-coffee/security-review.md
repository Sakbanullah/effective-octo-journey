# Raccoon Coffee — Security Review

> Back to [case study](README.md). Every row was checked against code in `backend/src/`. Labels: **Verified** (implemented correctly), **Needs improvement**, **Confirmed weakness** (provable), **Risk** (depends on runtime/interaction), **Not implemented**.

## 1. Authentication

| Control | Implementation | Evidence | Verdict |
|---|---|---|---|
| Password storage | bcrypt (`bcryptjs`), cost 10 in seed/`DUMMY_HASH` | `auth.service.ts` `DUMMY_HASH` prefix `$2b$10$` | Verified |
| Login | Email + password → signed JWT in an `httpOnly` cookie plus a CSRF token | `auth.controller.ts` `login` | Verified |
| Unknown-user timing | Compares against a fixed dummy hash | `auth.service.ts` L7–9, L23 | Verified |
| JWT signing | `JwtModule.register({ secret: resolveJwtSecret(), signOptions: { expiresIn: '1d' } })` | `auth.module.ts` | Verified (algorithm defaults to HS256; no explicit `algorithm` option — see below) |
| Secret policy | `resolveJwtSecret()` refuses secrets shorter than 32 chars and a list of known defaults | `auth/constants.ts` `JWT_SECRET_MIN_LENGTH`, `FORBIDDEN_JWT_SECRETS` | Verified |
| Session revocation | `tokenVersion` claim `ver`; guard re-reads the admin and compares on every request | `auth.service.ts` `revokeSessions`, `jwt-auth.guard.ts` L50–63 | Verified |
| Logout | `revokeByToken` bumps only if the token's `ver` still matches (stale token cannot bump again) | `auth.service.ts` L71–88 | Verified |
| Cookie flags | `raccoon_auth_token`: `httpOnly`, `secure` in prod, `sameSite:'strict'`; `raccoon_csrf`: `httpOnly:false` (by design), `sameSite:'strict'` | `auth.controller.ts` L22–35 | Verified |
| Login rate limit | `@Throttle({ default: { ttl: 60_000, limit: 5 } })` on `login` | `auth.controller.ts` L16 | Verified |
| Kidnapping / fixation | Token is signed server-side; no session id rotation needed for stateless cookie JWT | — | N/A |

**Finding 1 — no explicit JWT algorithm pin.** `@nestjs/jwt` signs HS256 by default and `verifyAsync` will accept whatever algorithm the token declares unless `algorithms` is restricted. This is not a vulnerability with HS256 only, but pinning `algorithm: 'HS256'` on sign and `algorithms: ['HS256']` on verify removes algorithm-confusion risk if the secret ever changes. **Classification:** Optional improvement.

**Finding 2 — CSRF-exempt logout.** `JwtAuthGuard` returns `true` early for `path.startsWith('/auth/')` (L86–88), so `POST /auth/logout` is reachable cross-site with the cookie. `revokeByToken` then bumps the admin's `tokenVersion`, logging the admin out everywhere. **Impact:** denial of service (forced logout), not data exposure. **Classification:** Confirmed weakness (low severity).

## 2. Authorization

| Control | Implementation | Verdict |
|---|---|---|
| Guards on admin routes | `@UseGuards(JwtAuthGuard)` on admin/photo/content controllers (36 guard uses across 8 controllers); read routes stay public | Verified |
| Identity source | Guard exposes the **fresh DB row**, not token claims (`request.admin = { adminId, email, name, ver }`) | Verified |
| Authorization | Public list endpoints filter to published/visible content; admin routes guarded | `products.service.ts` `findAll` → `list({ status:'ACTIVE', isVisible:true })`; `findOne` with the same predicate; stories/events filter `PUBLISHED`, branches `isActive`; admin listing routes (`/admin`, `/all`) are guarded | Verified — this closes the disclosure between draft and public content (the issue the `poc_idor*.py` scripts targeted) |
| IDOR resistance | All entities use `uuid()` primary keys; photo routes use `ParseUUIDPipe`; templates record IDOR proofs (`poc_idor*_strix.py`) | Verified |
| Role model | One admin role (no RBAC/ABAC). The project is single-role; acceptable for its size | Not required |

No per-resource ownership checks are needed because there is one admin class.

## 3. CSRF

Double-submit cookie: the SPA reads `raccoon_csrf` (non-`httpOnly`) and sends `X-CSRF-Token`; the guard requires equality with the cookie. `sameSite: 'strict'` adds a second layer. The exemption for `/auth/*` is the source of Finding 2.

**Verdict:** Verified for state-changing admin requests; the logout exemption is a minor weakness. The CSRF token is **not server-bound** (no session association), so a leaked `raccoon_csrf` value from any route that reflects JS-visible cookie content could be paired with an authenticated cookie; the double-submit + `SameSite=strict` combination keeps this theoretical. **Classification:** Needs improvement (weaker pattern than a session-bound token).

## 4. File uploads

| Control | Implementation | Evidence | Verdict |
|---|---|---|---|
| Declared-MIME filter (first pass) | `fileFilter` rejects non-image `Content-Type` before buffering | `upload.config.ts` `imageUploadInterceptor` | Verified (first pass only) |
| Size and parts limits | `fileSize`, `files: 1`, `fields: 10`, `fieldNameSize`, `fieldNestingDepth`, `parts` | same | Verified |
| **Real content check** | `verifyUploadedImage` detects the magic-byte format, requires the file to end where the format ends, and rejects spoofed/mismatched/truncated bytes | L201–237 | Verified |
| Server-derived name/ext | Original name and extension discarded; stored as `<prefix>-<timestamp>-<random>.<ext>` from the detected format | L189–237, `uploadedFilenamePattern` | Verified |
| Failed-upload cleanup | `discardStoredUpload` unlinks staged file | L180–187 | Verified |
| Path traversal in serving | Only names matching `uploadedFilenamePattern` are served | `photos.controller.ts` L79–83 | Verified |
| In-flight reaper safety | `trackStagingFile` / `releaseStagingFile` prevents deleting a file still being written | `upload.config.ts` | Verified |
| Malicious content inside a valid image | Magic bytes are not an antivirus; a polyglot (valid JPEG that also contains other data) passes | — | Risk (accepted; images are served with a fixed content type) |

This is a stronger upload story than most hand-written backends: the difference between the declared MIME and the real content is exactly the gap most upload bugs live in.

**Adjacent validation gap:** `CreateProductDto.price` is a string with only `@IsNumberString()`; there is no decimal-place or range rule, so a malformed or oversized price reaches `Decimal(10,2)` and fails as a **400 or 500 depending on driver behavior**. **Classification:** Needs improvement — validate precision and range at the DTO.

## 5. HTTP hardening

| Control | Implementation | Verdict |
|---|---|---|
| `helmet` | `app.use(helmet())` | Verified |
| Body/URL quirks | Nest defaults | Verified |
| Validation | global `ValidationPipe` rejecting non-whitelisted fields | Verified |
| Global prefix | `api` | Verified |
| CORS | CORS is not configured. Same-origin through the Next.js rewrite (`next.config.js` `rewrites`: `/api/:path*` → `http://127.0.0.1:3001`) | **Risk:** if the API is exposed on another origin, requests will be blocked; if CORS is added carelessly with `*`, the cookie/CSRF model breaks. Needs a deliberate decision. |
| `dangerouslyAllowSVG` | `frontend/next.config.js` `images: { dangerouslyAllowSVG: true }`, while the backend explicitly rejects SVG uploads | **Needs improvement:** the setting widens Next Image's SVG attack surface for images served *not* through the upload pipeline; backend SVG rejection is bypassed by any SVG hosted elsewhere |
| `Cache-Control` | Admin responses do not set `no-store` | Needs improvement (sensitive responses cacheable) |
| Error leakage | `PrismaExceptionFilter` maps Prisma errors off the wire | Verified (`common/prisma-exception.filter.ts`) |
| Binding | `127.0.0.1` default, Nginx expected in front | Verified |
| Proxy trust | `X-Forwarded-For` only when `TRUST_PROXY` set | Verified |
| Graceful shutdown | `ShutdownService` on `SIGINT`/`SIGTERM` | Verified (`shutdown/`) |

## 6. Secrets and configuration

- `resolveJwtSecret()`: length and default-blocklist checks, never logged. Verified.
- `validateConfig()`: fail-fast startup with secret-free error text. Verified.
- `.env` only loaded outside production; env from systemd `EnvironmentFile` in production. Verified (`auth/constants.ts`).

## 7. Testing

`test/security.e2e.js` (21 KB) asserts concrete statuses for spoofed/mismatched/truncated uploads, asserts rejected uploads leave **no** file behind, overrides Prisma and Auth with fakes, and avoids touching the real upload dir. Other `*-isolated.js` scripts cover JWT revocation, JWT secret rules, image cleanup, the staging reaper, and graceful shutdown.

**Strength:** the tests target security behavior directly and assert concrete outcomes (spoofed/truncated/mismatched uploads, traversal on serve, throttling, config validation, JWT fail-fast, tokenVersion revocation across child processes).
**Limitation 1:** the e2e suite fakes auth (`AuthService.login` replaced), so the **guard and CSRF path are not covered by an integration test** — the most security-relevant code is exercised only by the isolated checks.
**Limitation 2:** `backend/test/` is **git-ignored** (`/backend/test/` in the root `.gitignore`), so the evidence of testing exists only on this machine and is not in version control or CI.
No test asserts that draft/hidden content does not leak through public routes — though the code does filter (`products.service.ts` `findAll`). **Classification:** testing gap.

## 8. Summary table

| Area | Verdict |
|---|---|
| Password storage | Verified |
| JWT and revocation | Verified (algorithm pin optional) |
| CSRF | Verified, with logout exemption |
| Authorization | Verified (single admin, UUID IDs) |
| Upload validation | Verified |
| HTTP hardening | Verified, minus `Cache-Control` and explicit CORS decision |
| Config / secrets | Verified |
| Security tests | Good for uploads; guard/CSRF not integration-tested |

## 9. Priority improvements

1. Pin HS256 on sign and verify.
2. Make logout CSRF-protected (or accept the DoS risk and document it).
3. Set `Cache-Control: no-store` on admin responses; decide CORS explicitly.
4. Add an integration test for `JwtAuthGuard` (CSRF header, revocation) against a real Nest app with a fake DB.
