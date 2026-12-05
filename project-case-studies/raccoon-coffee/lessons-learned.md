# Raccoon Coffee — Lessons Learned

> Back to [case study](README.md).

## 1. What is genuinely strong

1. **Fail-fast configuration, before the framework starts.** `validateConfig()` runs first; a bad JWT secret stops the process with a secret-free report. This pattern — validate, then boot — is worth adopting everywhere. Links: [00 → Configuration management](../../00-engineering-foundations/README.md), [11 → Health checks](../../11-reliability-engineering/README.md#topics).
2. **Revocable stateless tokens, done plainly.** A `tokenVersion` counter compared on every request makes logout effective immediately without a session store [08 → Session management](../../08-security-engineering/README.md#topics).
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
| [08 → Session management / JWT](../../08-security-engineering/README.md#topics) | tokenVersion, cookie flags | Core |
| [08 → Upload / input validation](../../08-security-engineering/README.md#topics) | magic bytes | Core |
| [03 → Middleware](../../03-http-and-api-engineering/README.md#topics) | guard order, global pipes | Core |
| [12 → Integration testing](../../12-testing-engineering/README.md#topics) | the missing guard test | Core |
| [14 → Deployment](../../14-infrastructure-and-devops/README.md#topics) | Nginx proxying, bind to loopback, trust proxy | Deep dive |

## 4. Experiments this project makes possible (not run)

1. **Pending image bypass.** Upload a photo, keep the returned `imageUrl`, fetch it before approval. Confirms the serve-status gap.
2. **Custom proxy trust.** Send a spoofed `X-Forwarded-For` with and without `TRUST_PROXY`; observe the login throttle bucket differ. Confirms the guard on the rate limiter.
3. **Prisma migration FK check.** Read the generated migration for `Branch` relations and record the actual `ON DELETE` behavior; compare with what the application expects.

## 5. Honest summary

Raccoon Coffee is the most security-conscious of the three projects: authentication, revocation, CSRF, upload content verification and startup validation are all genuinely implemented and mostly correct. Its gaps are at the edges (a test that fakes the exact component being tested, serve-time authorization, cache headers) and it is the best of the three as a model for **how a small backend should be secured**.
