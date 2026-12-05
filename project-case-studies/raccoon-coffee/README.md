# Raccoon Coffee — Engineering Case Study

> Part of the [Backend Engineering Lab](../README.md) · Source: `D:\racoon` (local checkout, branch `master`, one untracked doc file) · Inspected: 2026-12-05. Read-only.

| Document | Content |
|---|---|
| **README.md** (this file) | Purpose, stack, scope, summary |
| [security-review.md](security-review.md) | Authentication, authorization, CSRF, uploads, HTTP hardening |
| [database-and-content.md](database-and-content.md) | MySQL schema, entities, content workflows |
| [lessons-learned.md](lessons-learned.md) | Strengths, weaknesses, learning links |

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

- Related learning domains: [08 Security Engineering](../../08-security-engineering/README.md), [03 HTTP and API Engineering](../../03-http-and-api-engineering/README.md), [04 Database Engineering](../../04-database-engineering/README.md), [11 Reliability Engineering](../../11-reliability-engineering/README.md), [14 Infrastructure and DevOps](../../14-infrastructure-and-devops/README.md)
- Consolidated: [Engineering matrix](../PROJECT-ENGINEERING-MATRIX.md), [Knowledge gaps](../ENGINEERING-KNOWLEDGE-GAPS.md)
