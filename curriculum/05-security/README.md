# Cybersecurity

> Part of the [curriculum](../README.md) · 24 topics · status of my learning lives in [`progress.md`](../../progress.md).

## Why this domain

Security as a design constraint, not a checklist. **Tier is determined by professional competency, not by how severe the audit findings are**: authentication, authorization, injection, password handling and secrets are Core because every service an engineer builds depends on them; threat modelling and API hardening are Core because they are routine senior responsibilities. **Phase is determined by learning dependency**: authN/authZ/injection/password (Phase 1) can be practised on the first service; threat modelling, XSS/CSRF/SSRF, session/JWT hardening, API security, secrets (Phase 3) need a service with endpoints to attack; RBAC design and Broken Access Control/IDOR sit in Phase 3 with the other authorization classes because they depend on the Phase-1 Authorization topic. The audit's Critical findings (BAPAS-01, BAPAS-02) are a **remediation priority tracked separately in `audits/`**, not the reason any topic is Core.

## Topics

Ordered as the curriculum introduces them (phase, then original order). Tier: Core = must apply; Supporting = needed for judgment; Advanced = expert depth.

| ID | Topic | Tier | Phase | Objective | In my repositories |
|---|---|---|---|---|---|
| Sec-001 | Cybersecurity Fundamentals | Core | 1 | Security code exists in three repos (Gawe, Raccoon Coffee, Bapas); the fundamentals are applied unevenly and the other two have none. | Partially Implemented |
| Sec-002 | Security Principles | Core | 1 | Documents state principles; the application of each is not verified. | Used but Not Verified |
| Sec-003 | Threat Modeling | Core | 3 | No threat model document in any of the five (index search: threat). | Not Found |
| Sec-004 | OWASP Top 10 | Core | 3 | Several categories are addressed by code, none by a deliberate checklist against OWASP. | Partially Implemented |
| Sec-005 | Authentication Security | Core | 1 | Contrast: Bapas fallback secret vs Raccoon's timing-safe + fail-fast. | Needs Improvement |
| Sec-006 | Authorization & Access Control | Core | 1 | Bapas has RBAC with two bypasses; Raccoon has one role and guards it. | Needs Improvement |
| Sec-007 | RBAC & Permission Design | Core | 3 | One role map (module → roles) exists in Bapas, without tests and with two bypasses. | Partially Implemented |
| Sec-008 | Broken Access Control & IDOR | Core | 3 | Bapas shows a real instance; Raccoon avoids IDOR by UUIDs. | Needs Improvement |
| Sec-009 | SQL Injection | Core | 1 | No injection found. | Implemented |
| Sec-010 | Cross-Site Scripting (XSS) | Core | 3 | No backend XSS test or sanitizer in any of the five; **the frontends were not inspected**, so this row records absence in the audited scope only, not absence of XSS. | Not Found (audited scope only) |
| Sec-011 | Cross-Site Request Forgery (CSRF) | Core | 3 | Two independent CSRF implementations; Gawe's is the more thorough. | Implemented |
| Sec-012 | Server-Side Request Forgery (SSRF) | Core | 3 | Gawe's guard is the reference; AgroLedger's has gaps. | Needs Improvement |
| Sec-013 | Password Security & Hashing | Core | 1 | bcrypt everywhere; Raccoon adds timing defence. | Implemented |
| Sec-014 | Session & JWT Security | Core | 3 | Three designs, three weaknesses. | Needs Improvement |
| Sec-015 | API Security | Core | 3 | Bapas reflects any Origin; Gawe and Raccoon pin. | Needs Improvement |
| Sec-016 | Rate Limiting & Abuse Prevention | Supporting | 3 | Raccoon throttles login/upload; Gawe rate-limits outbound hosts; Bapas has nothing. | Partially Implemented |
| Sec-017 | Secure File Upload | Core | 3 | Raccoon Coffee validates content (magic bytes, truncation, server-derived name); Bapas accepts and serves any uploaded bytes. | Implemented |
| Sec-018 | Secrets Management | Core | 3 | A range of approaches: AES-GCM at rest, fail-fast env, and hardcoded fallbacks. | Needs Improvement |
| Sec-019 | Encryption Fundamentals | Supporting | 3 | Symmetric encryption at rest (AgroLedger), hashing (all), OS keychain (Gawe). | Partially Implemented |
| Sec-020 | TLS/HTTPS | Supporting | 3 | Raccoon Coffee's Nginx template terminates TLS (certbot); no repo has application-level TLS. | Partially Implemented |
| Sec-021 | Dependency Vulnerability Management | Supporting | 3 | No dependency audit tool or Dependabot in any of the five (index search); the repo audit docs are about code, not CVEs. | Not Found |
| Sec-022 | Security Testing | Supporting | 3 | No security test suite or scanner in any of the five (index search: no security test files, no scanner config). Raccoon Coffee's local security suite is git-ignored and not in the shipped tree. | Not Found |
| Sec-023 | Infrastructure Security Fundamentals | Advanced | 3 | No host-hardening, firewall or container isolation evidence in any of the five. | Not Found |
| Sec-024 | Cloud Security Fundamentals | Advanced | 3 | No cloud provider configuration in any of the five; nothing is deployed to a cloud. | Not Found |
| Sec-025 | CORS & Browser Security Model | Core | 3 | Browser origin model: same-origin, preflight, credentials. Bapas reflects any Origin (BAPAS-05); Gawe and Raccoon pin it. | Needs Improvement |
| Sec-026 | OAuth 2.0 & OpenID Connect Flows | Supporting | 3 | No OAuth/OIDC flow in any of the five; auth is first-party login only (index search: oauth, openid). | Not Found |

**Tier mix:** Core 18 · Supporting 6 · Advanced 2.
**Phase mix:** Phase 1: 6 · Phase 3: 20.
**Evidence mix:** Implemented: 4 · Needs Improvement: 8 · Not Found: 6 · Not Found (audited scope only): 1 · Partially Implemented: 6 · Used but Not Verified: 1.

## What gets written, and when

Core topics in Phase 1 get full pages in this directory (written in Task 6). Every other topic is in [`inventory.md`](../inventory.md) and gets its page when its phase begins. No placeholder pages exist.

## Dependencies

Depends on **02-backend** and **01-database** (injection). Feeds **06-devops** (secrets, TLS) and **10-system-design** (multi-tenant).

## Mapping

No topic was renamed, merged or dropped from the original curriculum. The row order in [`inventory.md`](../inventory.md) matches `.migration/topics-source.md` exactly.

## Legacy domain content merged into this domain

The pre-redesign repository organised its topics under 15 directories. Their prose is preserved here; their checkbox lists are superseded by the inventory (tick marks are not carried — progress lives in `progress.md`).

### From `08-security-engineering/` (legacy)

> Part of the [Backend Engineering Lab](../README.md). Introduced in Phase 1 and deepened through Phase 4 in the [roadmap](../../ROADMAP.md). **Status: Not Started.**

## Purpose

Security is treated here as a core engineering discipline, not a feature added at the end. This domain covers the trust boundaries a backend service has, the cryptographic primitives it uses, authentication and authorization, the common vulnerability classes and how they arise, and the practices that keep dependencies and secrets from becoming the weakest link.

**Language:** Security tooling and analysis are written in Python; hardened components in Go or Rust; low-level inspection in C — chosen by layer per [language selection](../../references/programming-language-selection.md).

## Prerequisites

[02 Computer Networking](../../curriculum/README.md) (TLS, network attacks). [03 HTTP and API Engineering](../../curriculum/README.md) (the attack surface). [04 Database Engineering](../../curriculum/README.md) (injection, data protection).

## Priority Classification

Definitions are in [README §6](../../README.md).


## Why This Domain Matters

A backend engineer who does not understand security builds vulnerabilities. The bugs in this domain are not exotic; they appear in ordinary code every day, and most are caused by a missing check at a trust boundary or trusting input that should have been validated.

The tests and experiments in this domain are performed only against systems I own or am explicitly authorized to test.

## When Deeper Study Becomes Worthwhile

- OAuth/OIDC: when building a real identity or integration layer.
- Threat modeling: before any production release.
- Cryptography: when the system needs its own crypto beyond libraries (rarely; and when the answer is usually "use a library").

## Documenting a Topic

Follow [templates/learning-topic.md](../../templates/learning-topic.md). Any finding from a security experiment is recorded privately if it affects a system I do not own.

## Project Evidence

- JWT, revocation without refresh tokens, session management, CSRF, cookie flags: Raccoon Coffee. [Security review](../../projects/case-studies/raccoon-coffee.md).
- Password hashing: bcrypt cost 10 with an unknown-user dummy hash for timing. [Security review](../../projects/case-studies/raccoon-coffee.md) §1.
- SSRF: AgroLedger's DNS-pinning transport plus an incomplete private-range policy. [API/security](../../projects/case-studies/agroledger.md) §4.
- Input validation vs mass assignment: AgroLedger accepts a client-supplied `Sale.status`. [Gaps §B](../../progress.md).
- Authentication absent: AgroLedger has none; TryoutSim's absence is a documented decision. Comparing all three is the best lesson. [Matrix](../../projects/README.md).

- CSRF: Gawe binds the token to the server-side session (header == cookie == session token, Origin + `Sec-Fetch-Site` checks, `compare_digest`). This is the reference implementation. [Gawe data](../../projects/case-studies/gawe.md) §1.
- SSRF: Gawe classifies resolved addresses with Python's `ipaddress` (private/loopback/link-local/multicast/reserved/unspecified). [Gawe data](../../projects/case-studies/gawe.md) §1.
- Loopback enforced by config, consent-gated cloud LLM calls, and a hashed browser-extension bearer token. [Gawe security](../../projects/case-studies/gawe.md) §5.

