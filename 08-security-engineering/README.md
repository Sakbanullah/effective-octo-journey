# Security Engineering

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 1 and deepened through Phase 4 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Security is treated here as a core engineering discipline, not a feature added at the end. This domain covers the trust boundaries a backend service has, the cryptographic primitives it uses, authentication and authorization, the common vulnerability classes and how they arise, and the practices that keep dependencies and secrets from becoming the weakest link.

**Language:** Security tooling and analysis are written in Python; hardened components in Go or Rust; low-level inspection in C — chosen by layer per [language selection](../references/programming-language-selection.md).

## Prerequisites

[02 Computer Networking](../02-computer-networking/README.md) (TLS, network attacks). [03 HTTP and API Engineering](../03-http-and-api-engineering/README.md) (the attack surface). [04 Database Engineering](../04-database-engineering/README.md) (injection, data protection).

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

### Fundamentals

- [ ] **Core** — Security fundamentals (threat modeling, trust boundaries, least privilege, defense in depth, attack surface)
- [ ] **Core** — Cryptography fundamentals (symmetric, asymmetric, hashing, MACs, nonces; what not to do)
- [ ] **Core** — Hashing and password hashing (fast hash vs password hash, bcrypt/scrypt/Argon2, salts, cost factors)
- [ ] **Core** — Authentication (password, token, session; identifying the caller)
- [ ] **Core** — Authorization (RBAC, ABAC, ownership, default deny)
- [ ] **Core** — Session management (session IDs, expiry, revocation, fixation)
- [ ] **Core** — JWT (structure, signing vs encryption, revocation limits, common misuse)
- [ ] **Deep Dive** — Refresh token rotation (reuse detection, token families, storing refresh tokens)
- [ ] **Deep Dive** — OAuth 2.0 (authorization flows, PKCE, scopes, client credentials)
- [ ] **Deep Dive** — OpenID Connect (identity layer over OAuth, ID tokens, userinfo)

### Vulnerability Classes

- [ ] **Core** — SQL injection (parameterization, why string building fails, ORM pitfalls)
- [ ] **Core** — Cross-site scripting (XSS) (output encoding, contexts, CSP)
- [ ] **Core** — Cross-site request forgery (CSRF) (token validation, SameSite cookies)
- [ ] **Deep Dive** — SSRF (server-side request forgery; internal network trust, URL validation, deny lists)
- [ ] **Core** — CORS (the browser model, preflight, credentials, the danger of `*`)
- [ ] **Core** — OWASP Top 10 (each category, how it appears in real backend code)

### Operations

- [ ] **Core** — TLS (certificate validation, protocol versions, cipher suites, common failures)
- [ ] **Core** — Secrets management (environment, secret stores, rotation, access control)
- [ ] **Core** — Encryption at rest and in transit (what each protects against)
- [ ] **Core** — Secure coding practices (input validation, output encoding, error messages, logging sensitive data)
- [ ] **Core** — Dependency security (vulnerability scanning, pinning, supply-chain risk)
- [ ] **Core** — Security testing (auth bypass tests, injection tests, fuzzing boundaries, threat-model-driven tests)
- [ ] **Deep Dive** — Threat modeling (attack trees, data flow diagrams, STRIDE, and fixing what the model finds)

## Why This Domain Matters

A backend engineer who does not understand security builds vulnerabilities. The bugs in this domain are not exotic; they appear in ordinary code every day, and most are caused by a missing check at a trust boundary or trusting input that should have been validated.

The tests and experiments in this domain are performed only against systems I own or am explicitly authorized to test.

## When Deeper Study Becomes Worthwhile

- OAuth/OIDC: when building a real identity or integration layer.
- Threat modeling: before any production release.
- Cryptography: when the system needs its own crypto beyond libraries (rarely; and when the answer is usually "use a library").

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md). Any finding from a security experiment is recorded privately if it affects a system I do not own.

## Project Evidence

- JWT, revocation without refresh tokens, session management, CSRF, cookie flags: Raccoon Coffee. [Security review](../project-case-studies/raccoon-coffee/security-review.md).
- Password hashing: bcrypt cost 10 with an unknown-user dummy hash for timing. [Security review](../project-case-studies/raccoon-coffee/security-review.md) §1.
- SSRF: AgroLedger's DNS-pinning transport plus an incomplete private-range policy. [API/security](../project-case-studies/agroledger/api-and-security.md) §4.
- Input validation vs mass assignment: AgroLedger accepts a client-supplied `Sale.status`. [Gaps §B](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
- Authentication absent: AgroLedger has none; TryoutSim's absence is a documented decision. Comparing all three is the best lesson. [Matrix](../project-case-studies/PROJECT-ENGINEERING-MATRIX.md).

- CSRF: Gawe binds the token to the server-side session (header == cookie == session token, Origin + `Sec-Fetch-Site` checks, `compare_digest`). This is the reference implementation. [Gawe data](../project-case-studies/gawe/security-and-data.md) §1.
- SSRF: Gawe classifies resolved addresses with Python's `ipaddress` (private/loopback/link-local/multicast/reserved/unspecified). [Gawe data](../project-case-studies/gawe/security-and-data.md) §1.
- Loopback enforced by config, consent-gated cloud LLM calls, and a hashed browser-extension bearer token. [Gawe security](../project-case-studies/gawe/README.md) §5.
