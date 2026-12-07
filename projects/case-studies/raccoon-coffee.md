# Raccoon Coffee — project case study

> Consolidated from the six pre-redesign case-study files (2026-12-05/06) during the 2026-12-07 redesign. Every heading is preserved, in file order; the "Source" note under each heading names the original file. Findings referenced here are audited in [`audits/raccoon-coffee.md`](../../audits/raccoon-coffee.md).

## Contents

- [File README.md](#README)
- [File database-and-content.md](#database-and-content)
- [File lessons-learned.md](#lessons-learned)
- [File security-review.md](#security-review)

---

## README

<sub>Source: `project-case-studies/raccoon-coffee\README.md`</sub>

> Part of the [Backend Engineering Lab](../../README.md) · Source: `D:\racoon` (local checkout, branch `master`, one untracked doc file) · Inspected: 2026-12-05. Read-only.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary |
| [security-review.md](#security-review) | Authentication, authorization, CSRF, uploads, HTTP hardening |
| [database-and-content.md](#database-and-content) | MySQL schema, entities, content workflows |
| [lessons-learned.md](#lessons-learned) | Strengths, weaknesses, learning links |

## 1. Purpose

Raccoon Coffee is a small café/branch website: a Next.js frontend (`frontend/`, App Router) over a NestJS API (`backend/`). The API serves public content (products per branch, stories, events, site images, a visitor photo wall) and an admin surface (session login, product/branch/story/site-image CRUD, photo moderation).

The project carries unusually explicit security thinking in its comments and docs: threat notes for each fix (`H-2`, `H-4`, `M-7`, `M-13`) and a `SECURITY.md`. Those claims were checked against the code.

## 2. Stack (verified)

| Layer | Technology | Evidence |
|---|---|---|
| Backend | NestJS 10 (`@nestjs/common ^10.4.15`) | `backend/package.json` |
| Language | TypeScript | — |
| ORM / DB | Prisma 6.19.0, MySQL (`provider = "mysql"`) | `prisma/schema.prisma` |
| Server | Express via `@nestjs/platform-express` | `main.ts` |
| Auth | `@nestjs/jwt` (cookie JWT), `bcryptjs`, custom `JwtAuthGuard` | `src/auth/` |
| Hardening | `helmet`, `cookie-parser`, `@nestjs/throttler` | `main.ts`, `app.module.ts` |
| Validation | global `ValidationPipe` (`whitelist`, `forbidNonWhitelisted`, `transform`) | `main.ts` |
| Uploads | multer disk storage + magic-byte content verification | `src/uploads/upload.config.ts` |
| Frontend | Next.js 13.5, React 18 | `frontend/package.json` |
| Migrations | 6, MySQL | `prisma/migrations/` |
| Tests | custom e2e runner (`test/security.e2e.js`) + isolated checks | `backend/test/` |

## 3. Scope of inspection

Inspected: `backend/src/` (auth, uploads, photos, admin, products, branches, stories, events, site-images, health, shutdown, config), `backend/prisma/schema.prisma`, `backend/test/`, `backend/main.ts`. Project docs (`PROJECT_CONTEXT.md`, `SECURITY.md`, `PROJECT_CV_INVENTORY.md`, `REMEDIATION_PLAN.md`) were read as claims and checked against code where they mattered.

Not inspected: the frontend behavior, the MySQL data, runtime.

## 4. Git state

Branch `master`, one untracked file (`PROJECT_CV_INVENTORY.md`). Backend and frontend are part of the same repository.

## 5. Verified implementation summary

Genuinely strong, verified by code:

- **Fail-fast configuration.** `main.ts` calls `validateConfig()` **before** Nest loads; invalid config (including JWT-secret rules) aborts with an aggregated, secret-free report.
- **JWT with server-side revocation.** `AuthService.revokeSessions` increments `Admin.tokenVersion`; `JwtAuthGuard` re-reads the admin on **every** request and rejects a token whose `ver` does not match. Logout bumps the version for the token's admin only (`revokeByToken`), and a stale token cannot be used to keep invalidating live sessions.
- **CSRF double-submit.** `JwtAuthGuard` requires `X-CSRF-Token` equal to the `raccoon_csrf` cookie on every non-GET, non-`/auth/*` request; auth routes are exempt (login issues the cookie, logout revokes).
- **Cookie flags.** `httpOnly` auth cookie, `secure` in production, `sameSite: 'strict'`, 1-day expiry; the CSRF cookie is deliberately non-`httpOnly` so the SPA can echo it.
- **Magic-byte upload verification.** `verifyUploadedImage` reads the bytes, detects the real format, reconciles it with the client's declared MIME/extension, and **derives the stored filename and extension server-side** — client filename is never trusted for storage or serving. Failed uploads are unlinked. Multer limits and a `fileFilter` are only a first pass, not the check.
- **Path-traversal-safe serving.** `GET /photos/uploads/:filename` only serves names matching the generated pattern; the filename is server-generated, so the URL is immutable and cacheable.
- **UUID identifiers** throughout (`@id @default(uuid())`) — no IDOR via sequential IDs, and `ParseUUIDPipe` on photo IDs.
- **Password timing.** Login compares against a fixed `DUMMY_HASH` for unknown emails so unknown-email and wrong-password take similar time.
- **Graceful shutdown.** `ShutdownService` owns `SIGINT`/`SIGTERM` in `main.ts`.
- **Proxy trust.** `X-Forwarded-For` is only trusted when `TRUST_PROXY` is set, so clients cannot spoof IPs for rate limiting.

Weak or concerning (evidence in linked docs):

- **Logout is CSRF-exempt by cookie check.** `logout` reads the token from the cookie and skips CSRF (`path.startsWith('/auth/')`). A cross-site POST to logout can revoke the admin's sessions (a denial-of-service, not data theft). Low severity.
- **Session invalidation is global.** `revokeSessions` invalidates all sessions of the admin, not just the device that logged out — documented and intentional.
- **Rate limiting is IP-based and login is 5/min.** Reasonable, but a distributed attacker is not addressed.
- **`PhotoUpload` moderation does not enforce state transitions** — `moderatePhoto` sets any status on any photo; an approved photo can be re-rejected or vice-versa. Minor.
- **Pending images are served before approval.** `GET /photos/uploads/:filename` checks only the filename pattern, not the row's status; the upload response itself hands the visitor the pending URL. Minor moderation gap.
- **Draft content does not leak publicly** (verified): `findAll` filters `ACTIVE`+`isVisible`, stories/events `PUBLISHED`, branches `isActive`.
- **Tests are git-ignored** (`/backend/test/`), so testing evidence is not in version control or CI.

## 6. Known limitations

- Static inspection only; nothing was run (the e2e runner needs a build; running the `*_strix.py` PoC scripts would target a live port and is explicitly out of scope).
- The `poc_*.py` scripts at the backend root and `SECURITY.md` describe past issues; the ones checked against code (public-content exposure) are fixed, but not every claim was verified.
- The Next.js frontend's CSRF/SameSite behavior was not verified end-to-end; `frontend/middleware.ts` checks only that the auth cookie exists (a UX redirect, not an authorization check).

## 7. Links

- Related learning domains: [08 Security Engineering](../../curriculum/README.md), [03 HTTP and API Engineering](../../curriculum/README.md), [04 Database Engineering](../../curriculum/README.md), [11 Reliability Engineering](../../curriculum/README.md), [14 Infrastructure and DevOps](../../curriculum/README.md)
- Consolidated: [Engineering matrix](../../projects/README.md), [Knowledge gaps](../../progress.md)

---

## database-and-content

<sub>Source: `project-case-studies/raccoon-coffee\database-and-content.md`</sub>

> Back to [case study](#). Evidence: `backend/prisma/schema.prisma`, `prisma/migrations/`, `src/{products,photos,stories,site-images,branches}`. Read 2026-12-05.

## 1. Schema shape

MySQL, six migrations. Entities:

```text
Admin ─┬─ photoUpload.reviewedBy
Branch ─┬─ product
        ├─ story
        ├─ event
        └─ photoUpload

ProductCategory ─ product (Restrict)
SiteImage (sectionKey, slotKey, displayOrder)
```

All primary keys are `uuid()` stored as `Char(36)`. Enum types are Prisma enums (`ProductStatus`, `ContentStatus`, `PhotoStatus`), which MySQL stores as `ENUM` — so illegal status values are rejected by the database, unlike AgroLedger's free strings. There are **no `onDelete` actions in `schema.prisma`**; the actual FK actions are in migration SQL (see finding 1).

## 2. Strengths

| Strength | Evidence |
|---|---|
| UUID primary keys | every `@id @default(uuid()) @db.Char(36)` |
| Read-path indexes | `Product @@index([categoryId],[branchId],[status],[displayOrder],[isVisible])`; `PhotoUpload @@index([branchId],[status],[createdAt],[reviewedByAdminId])`; `Story`/`Event` by `branchId`,`status`,date |
| Branch as optional filter | `branchId String?` on content, so site-wide content and branch content share one table |
| Unique per-entity natural keys | e.g. `SiteImage @@index([sectionKey, slotKey])` to identify a slot |
| Unknown DB objects documented | schema comment notes MySQL generated columns and `COLLATE "C"`-like rules that Prisma cannot express (`SiteImage` comment) |

## 3. Findings

| # | Finding | Evidence | Classification |
|---|---|---|---|
| 1 | **FK actions exist only in migration SQL, not `schema.prisma`.** Product category `RESTRICT`; branch FKs and `photo_upload.reviewed_by_admin_id` are `SET NULL`. Prisma relation-mode deletes have no matching DB action in the schema, so `prisma migrate`/`db push` can drift from the migration. | migration SQL | Risk |
| 1b | **`site_image.single_slot_key` is a generated column + unique index that exists only in migration `20261015000000_add_site_image`.** Uniqueness of a single slot depends on an object Prisma cannot see; the schema comments warn against `migrate dev`/`db push`. `upsertSingleSlot` and display-order computation are not transactional, so they rely on this invisible index and `nextDisplayOrder` can collide under concurrency. | schema comment, `site-images` service | Risk requiring testing |
| 2 | `PhotoUpload.status` is an enum, but `moderatePhoto` sets any of `APPROVED`/`REJECTED` on any current state; an `APPROVED` photo can be flipped to `REJECTED` (no transition rule) | `photos.service.ts` `moderatePhoto` | Needs improvement |
| 3 | **`Product.update` skips `ParseUUIDPipe`** deliberately because seed IDs are slugs (`p-…`). The comment acknowledges it. `update` therefore accepts any string id. Not a security bug (Prisma parameterizes) but the ID format is inconsistent | `products.controller.ts` L47–50 | Maintainability |
| 4 | `PhotoUpload.fileSize BigInt?` serialized as string to the client (`fileSize: photo.fileSize?.toString()`); correct because JS `number` loses precision above 2^53 | `photos.service.ts` L76 | Verified (correct handling) |
| 5 | No pagination cap stated in the schema; `FindProductsQueryDto` governs. Not inspected for a max `take`. | — | Unknown |

## 4. Content workflows

### Photo wall moderation
`POST /photos/upload` (public, throttled 5/min, magic-byte validated) → `createPendingUpload` stores the row `PENDING` → admin `GET /photos/pending` lists with `JwtAuthGuard` → `PATCH /photos/:id/approve|reject` sets status and `reviewedByAdminId`/`reviewedAt`.

- Public list is filtered: `findApproved` queries `where: { status: 'APPROVED' }`. Verified.
- **`GET /photos/uploads/:filename` serves any file matching the filename pattern without checking `PhotoUpload.status`.** `createPendingUpload` returns `imageUrl = /api/photos/uploads/<file>` (L114) to the uploader, and admin lists return pending rows with the same URL. A visitor could learn a pending URL only from the upload response they themselves received; nothing public ever lists a pending image. **Impact:** if a pending URL leaks outside the uploader, the image is publicly readable before moderation — a moderation-bypass in the strict sense, not a data leak of others' files. **Classification:** risk; fix by checking status in the serve handler or storing pending images outside the public directory.

### Product / branch / story / site-image CRUD
Public reads (`GET`), guarded writes (`POST`/`PATCH`/`DELETE`). Images share one upload pipeline. `SiteImage` is a slot-based config table (section → slot → order), which fits the site's editorial model.

## 5. Assessment

| Aspect | Verdict |
|---|---|
| ID strategy | Verified (UUID; one slug exception documented) |
| Enum integrity | Verified (database enums) |
| Indexing | Verified on read paths |
| Transition rules | Needs improvement (photo moderation has no state machine) |
| FK delete semantics | Risk (verify in migration) |

---

## lessons-learned

<sub>Source: `project-case-studies/raccoon-coffee\lessons-learned.md`</sub>

> Back to [case study](#).

## 1. What is genuinely strong

1. **Fail-fast configuration, before the framework starts.** `validateConfig()` runs first; a bad JWT secret stops the process with a secret-free report. This pattern — validate, then boot — is worth adopting everywhere. Links: [00 → Configuration management](../../curriculum/README.md), [11 → Health checks](../../curriculum/README.md).
2. **Revocable stateless tokens, done plainly.** A `tokenVersion` counter compared on every request makes logout effective immediately without a session store [08 → Session management](../../curriculum/README.md).
3. **Upload validation by content.** Declared MIME is a first pass; the real format comes from the bytes; the stored filename and extension are server-derived; failures are unlinked; serving only accepts generated names. This is the complete set of steps an upload feature needs.
4. **CSRF with double-submit + `SameSite=strict`** in a custom guard, not a library you cannot read.
5. **Security tests that assert concrete outcomes** — spoofed upload → 400, no file left behind — rather than "it didn't crash".
6. **Honest, labeled comments** (`H-2`, `H-4`, `M-7`, `M-13`, `ponytail:`) recording what each change was for. This makes the code reviewable years later.

## 2. What is weak

| Weakness | Shape | Consequence |
|---|---|---|
| Guard/CSRF path not integration-tested | Tests fake `AuthService`; the guard itself has no e2e | A regression in the guard would pass `test:e2e` |
| No `Cache-Control` on admin responses | Default caching | Sensitive responses could be cached by an intermediary |
| CORS not configured or decided | Assumes same-origin proxy | Undefined behavior if a second origin appears |
| Logout CSRF-exempt | Cookie-based path exemption | Forced-logout DoS |
| Pending image servable | Serve route ignores status | Moderation bypass if a pending URL leaks |
| ID format inconsistency | UUIDs except slug seed ids | Two ID rules in one API |

Each weakness is small. The pattern is: **security decisions are excellent where the code touches them, but the edges between features (who may fetch a pending file, what cache headers admin responses carry) are less thought through.**

## 3. What to study next, from this evidence

| Learning topic | Evidence | Depth |
|---|---|---|
| [08 → Session management / JWT](../../curriculum/README.md) | tokenVersion, cookie flags | Core |
| [08 → Upload / input validation](../../curriculum/README.md) | magic bytes | Core |
| [03 → Middleware](../../curriculum/README.md) | guard order, global pipes | Core |
| [12 → Integration testing](../../curriculum/README.md) | the missing guard test | Core |
| [14 → Deployment](../../curriculum/README.md) | Nginx proxying, bind to loopback, trust proxy | Deep dive |

## 4. Experiments this project makes possible (not run)

1. **Pending image bypass.** Upload a photo, keep the returned `imageUrl`, fetch it before approval. Confirms the serve-status gap.
2. **Custom proxy trust.** Send a spoofed `X-Forwarded-For` with and without `TRUST_PROXY`; observe the login throttle bucket differ. Confirms the guard on the rate limiter.
3. **Prisma migration FK check.** Read the generated migration for `Branch` relations and record the actual `ON DELETE` behavior; compare with what the application expects.

## 5. Honest summary

Raccoon Coffee is the most security-conscious of the three projects: authentication, revocation, CSRF, upload content verification and startup validation are all genuinely implemented and mostly correct. Its gaps are at the edges (a test that fakes the exact component being tested, serve-time authorization, cache headers) and it is the best of the three as a model for **how a small backend should be secured**.

---

## security-review

<sub>Source: `project-case-studies/raccoon-coffee\security-review.md`</sub>

> Back to [case study](#). Every row was checked against code in `backend/src/`. Labels: **Verified** (implemented correctly), **Needs improvement**, **Confirmed weakness** (provable), **Risk** (depends on runtime/interaction), **Not implemented**.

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

---

## Bapas OKU Connect

Bapas OKU Connect was not covered by the pre-redesign case studies. Its audit is in [`audits/bapas-oku.md`](../../audits/bapas-oku.md).