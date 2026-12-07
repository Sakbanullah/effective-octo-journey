# Bapas OKU Connect — project case study

> Bapas OKU Connect was not covered by the pre-redesign case studies; it was first audited in the 2026-12-07 redesign. The full evidence is in [`audits/bapas-oku.md`](../../audits/bapas-oku.md). This page is the short engineering lesson.

## What it is

An Express 4 + `mysql2` + React/Vite application built for a correctional office (Bapas) and handed over to a successor team. It manages clients, incoming/outgoing letters, visitor books, attendance reports and an online registration form.

## Engineering lesson

Bapas is the clearest example in the set of a **working application that is not safe to operate as-is**:

- it has real RBAC middleware and a role map, and two routes where that map is not applied;
- it has JWT auth with refresh tokens, stored in plaintext with no rotation;
- it has CORS with credentials and an open origin;
- it has unvalidated anonymous uploads served from the API origin;
- its schema is created at request time by `ensureSchema()`, with no migration record.

Every one of those is a curriculum topic (§05-security, §06-devops, §01-database). The lesson is the *shape* of the gap: each safeguard exists in one layer or one file and is missing in the next.

## How to study it

Pick one finding, read the source, reproduce the failure **in a copy of your own**, and fix it with the test that proves the fix. Do not modify the reference repository.
