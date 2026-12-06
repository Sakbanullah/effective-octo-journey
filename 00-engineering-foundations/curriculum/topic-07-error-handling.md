# 7. Error handling

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 7](../study-packets/phase-0-foundations.md#7-error-handling). Original theory, traps, exercises and verified output preserved; reordered. The retry *delay* design is [11 → Retry backoff and jitter](../../11-reliability-engineering/retry-backoff-and-jitter.md); this topic decides *whether* to retry.
> Shell: Node 24 and Python 3.12. Every output below was produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. Explain why every program must have a policy for failure, and what an error must carry.
2. Classify failures as retryable or terminal **from the operation**, not from the exception class.
3. Reproduce the real classification defect in AgroLedger and explain both the defect and its fix.
4. Preserve a cause chain across a wrapper boundary in Node and Python.
5. Decide when a fallback is honest and when it is a lie.
6. Explain when a retry loop must stop (budget, cancellation) and why cancellation is debt in a project you know.

## B. Prerequisites

- [Topic 6 — Debugging methodology](topic-06-debugging-methodology.md): the idea of a root cause and of reading a failure by evidence.
- [Topic 3 — Git and version control](topic-03-git-and-version-control.md) is not required, but the AgroLedger fix cites a commit; being able to read `git show abd602b` is useful.

```bash
node -v; python --version
```

## C. Fundamentals

**Why failures need a policy.** Programs call other programs and services that fail. Every failure reaches some point in *your* code, and that point must decide: propagate it up, retry it, degrade to a fallback, or stop. If nobody decides deliberately, the default decision is made by accident and is usually wrong — for example, a retry loop that retries everything forever, or a wrapper that re-throws a *new* error and loses the original.

**What an error must carry.** Three things, or a later decision will be made badly:
1. a **category** — is this failure retryable, terminal, or unknown?
2. **context** — where it happened and with what (which call, which id);
3. the **original cause** — so a human can see what actually failed.

**Retryable vs terminal is a property of the operation.** A `503` on `GET /inventory` is usually retryable. A `400` on the same request never succeeds on retry — the input is wrong. `429 Too Many Requests` is a special case: retryable, but only after the delay the server asked for. `POST /payments` retried without an idempotency key can be a duplicate payment: the same `503` is not retryable for every *verb*.

**Fallback.** Only use one if it is correct for every input that reaches it. A cache read fallback is usually fine. A fallback *value* on a write is a lie: the caller believes the write succeeded.

**Exceptions are for exceptional control flow.** If the caller is *required* to handle a case (not found, validation), prefer a typed result or return value over an exception. An exception is right for "something went wrong that normal code does not expect".

**What happens if you ignore it.** Failures become invisible (never retried, or retried forever), the useful cause disappears behind a generic message, and the boundary turns into a stack trace shown to end users — the traps table at the end lists all five.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Error category | a triage colour: red = cannot recover, amber = re-run, green = done | the colour is decided by the *combination* of command and code, not the code alone |
| Retryable vs terminal | a phone that is busy (call again) vs a wrong number (never) | the phone does not know whether a second call places a second order |
| Cause chain | a parcel label listing "contents: item inside the previous parcel" | some languages drop the chain at wrap boundaries unless you ask |
| Fallback | a spare tyre | a spare tyre is *not* usable on a race car's rear axle — the fallback must fit the operation |
| Budget | a data plan | retries are not free; the plan is shared across callers |
| Cancellation | a stop order that the loop actually checks | if the loop never reads the order, the order is not a cancellation |
| Exception vs return | an alarm vs a delivery note | an alarm at 2 a.m. for a routine "not found" trains everyone to ignore alarms |

## E. Technical deep dive

**The status model.** HTTP status codes group into: `2xx` success, `3xx` redirect, `4xx` client error, `5xx` server error. For classification:
- `4xx` is usually terminal (fix the request). `408` (request timeout) and `429` (rate limit) are the exceptions.
- `5xx` is usually retryable (503, 502, 504, 500 — though a 500 caused by your own bad input is not).
- Network-level failures (`ECONNRESET`, DNS failure, connect timeout) are usually retryable; a read timeout after a write may not be.
- Retryability also requires **idempotency** of the operation (safe to repeat). See [03 → Idempotency](../../03-http-and-api-engineering/README.md#topics) and [11 → Retries](../../11-reliability-engineering/README.md).

**Exception hierarchies and inherited fields.** A language's exception types form a hierarchy. A subclass *inherits* its parent's fields. In the AgroLedger case:

```ts
class BadRequestException extends Error { constructor(m, status = 400) { super(m); this.status = status; } }
class LlmHttpError extends BadRequestException {
  httpStatus: number;
  constructor(status, body, apiKey) { super(redact(body, apiKey)); this.httpStatus = status; }
}
```

Because `LlmHttpError` calls `super(...)` without passing a status, every `LlmHttpError` has `status === 400` from its parent constructor, **and** carries the real upstream code in `httpStatus`. Any classifier reading `error.status` sees 400 on a 503 and decides "terminal". Verified on Node 24:

```text
status field: 400 httpStatus: 503
old: false new: true
```

**Cause chains.** Node: pass `{ cause: originalError }` to the `Error` constructor. Python: `raise NewError(...) from original`; the `__cause__` attribute keeps a reference and `traceback.print_exception` prints "The above exception was the direct cause…". Verified (Python 3.12):

```text
['RuntimeError', 'KeyError'] | cause is original: True
```

**Retry loops must stop.** Three independent reasons to stop, all of them needed in production: a **budget** (max attempts, plus a shared budget across callers to prevent a retry storm — [11 → Retries and backoff](../../11-reliability-engineering/retry-backoff-and-jitter.md)); **idempotency** (never retry what cannot be repeated safely); and **cancellation** (the caller said stop — stop, even mid-backoff). A retry loop that never checks a cancellation token cannot be shut down without killing the process. Gawe's retry loop is recorded as lacking cancellation and a circuit breaker, and the retry budget is unspecified — that is open debt in `ROADMAP.md`, not a taught technique here.

**Common misconceptions.** (1) "Catch and retry all `5xx`" — a 500 caused by your own request is terminal. (2) "Wrapping the error with a nicer message is fine" — if the wrapper loses the cause, the operator cannot diagnose it. (3) "More retries = more reliability" — beyond the budget, retries are load on a service that is already failing.

**Trade-offs.** Retrying improves success under transient failure and worsens load under sustained failure. Fallback improves availability and can hide data loss. A circuit breaker trades a fast failure for load relief. Each is a deliberate choice that the note at the call site should justify.

## F. Worked examples (guided)

### F1. The operation decides retryability (L1, guided)

**Goal:** see two requests with the same `503` get different answers, and why.

```bash
node -e '
const classify = (method, status) => {
  if (status >= 500) return "retry (server error, transient)";
  if (status === 408 || status === 429) return "retry after backoff";
  return "terminal (fix the request)";
};
const calls = [
  ["GET",  503], ["POST", 503], ["GET", 400], ["GET", 429], ["DELETE", 404]
];
for (const [m, s] of calls) console.log(m, s, "->", classify(m, s));
'
```

Expected (verified):

```text
GET 503 -> retry (server error, transient)
POST 503 -> retry (server error, transient)
GET 400 -> terminal (fix the request)
GET 429 -> retry after backoff
DELETE 404 -> terminal (fix the request)
```

Read the second line critically: this classifier says "retry" for `POST 503`, which **requires idempotency**. That is the gap between the code and the operation. The rule is not "classify by status"; it is "classify by status **and** by whether repeating the request is safe". Add the second half:

```bash
node -e '
const idempotent = new Set(["GET", "HEAD", "PUT", "DELETE"]);
const classify = (method, status) =>
  status >= 500 && idempotent.has(method) ? "retry" : status === 429 ? "retry after backoff" : "terminal";
console.log("POST 503 ->", classify("POST", 503));   // now terminal *for retry*
'
```

Why the output changes: a `POST` that failed with 503 may have *succeeded on the server* before the response was lost; retrying could create a second order. Without an idempotency key the safe default is to fail and let a human or the client decide.

Variations: add `429` handling that reads `Retry-After`; treat `408` as retryable because the server never processed the request; mark any `POST` with an `Idempotency-Key` header as retryable.

### F2. The AgroLedger defect, reproduced (L2, guided)

This is the real defect from `experiments/retry-contract-mismatch-agroledger/` (also in [topic page 11](../../11-reliability-engineering/retry-backoff-and-jitter.md)), with the shape verified byte-for-byte against the source: `D:\agroledger\backend\src\llm\infrastructure\adapters\openai-compatible.adapter.ts:153-162`, where `LlmHttpError extends BadRequestException` and sets `httpStatus` (read-only inspection, commit `abd602b`, branch `master`).

```bash
node -e '
class BadRequestException extends Error { constructor(m, status = 400) { super(m); this.status = status; } }
class LlmHttpError extends BadRequestException { constructor(httpStatus) { super("upstream failed"); this.httpStatus = httpStatus; } }
const e = new LlmHttpError(503);
const retryableOld = (e) => e.status >= 500 && e.status < 600;
const retryableNew = (e) => (e.httpStatus ?? e.status) >= 500 && (e.httpStatus ?? e.status) < 600;
console.log("status field:", e.status, "httpStatus:", e.httpStatus);
console.log("old:", retryableOld(e), "new:", retryableNew(e));
'
```

Expected (verified):

```text
status field: 400 httpStatus: 503
old: false new: true
```

Why: the old classifier reads the inherited `status`, which the parent constructor set to 400. The real code exposed `httpStatus` (see the AgroLedger source above) precisely so a reader *could* tell 5xx from 4xx. The fix in `ai.service.ts:107-112` reads `httpStatus` first and falls back to `status`. The current version of AgroLedger also only retries `503` and throws every other status on the first attempt (`ai.service.ts:120`).

The run you just did is the *shape*; the actual fix is a commit. Read `git -C D:/agroledger show abd602b -- backend/src/ai/ai.service.ts` (read-only) and compare it with the classifier above.

Variations: make `httpStatus` an accessor on the parent instead of a field on the child; use a `cause` chain so the original upstream response is visible; throw a terminal error when `status` is `403` regardless of `httpStatus`.

### F3. Cause chains in both languages (L2)

```bash
node -e '
try { try { throw new Error("disk full") } catch (e) { throw new Error("save failed", { cause: e }); } }
catch (e) { console.log(e.message, "<-", e.cause.message); }
'
python - <<'EOF'
try:
    try:
        {}["k"]
    except KeyError as e:
        raise RuntimeError("inner") from e
except RuntimeError as out:
    chain, c = [], out
    while c is not None:
        chain.append(type(c).__name__); c = c.__cause__
    print(chain, '| cause is original:', isinstance(out.__cause__, KeyError))
EOF
```

Expected (verified):

```text
save failed <- disk full
['RuntimeError', 'KeyError'] | cause is original: True
```

Why: `{ cause: e }` is a standard Node option that stores the original in `e.cause`; Python's `from e` sets `__cause__`. Without either, the causal link is lost and only the outer message survives in logs.

Variations: print the full stack of both (`e.cause.stack`); in Python use `raise New() from None` to *deliberately* drop context (e.g. to hide an internal detail at a boundary) — and only when that is the designed behaviour.

### F4. Cancellation in a retry loop (L3)

```bash
node -e '
async function withRetry(run, { token, max } = {}) {
  let last;
  for (let attempt = 1; attempt <= max; attempt++) {
    if (token?.aborted) throw new Error("cancelled before attempt " + attempt);
    try { return await run(); } catch (e) {
      last = e;
      if (attempt === max) break;
      await new Promise(r => setTimeout(r, 1));
    }
  }
  throw last;
}
(async () => {
  const ac = new AbortController();
  let n = 0;
  const run = async () => { n++; if (n === 2) ac.abort(); throw new Error("flaky"); };
  try { await withRetry(run, { token: ac.signal, max: 10 }); }
  catch (e) { console.log(e.message, "| attempts:", n); }
})();
'
```

Expected (verified):

```text
cancelled before attempt 3 | attempts: 2
```

Why: the loop checks `token.aborted` at the *top of each iteration*, so cancellation takes effect within one attempt. Without that check it would run all ten. Gawe's retry loop does **not** have this check (recorded as open debt); this example is the shape of a fix, not a claim it was applied.

## G. Real-world engineering applications

**AgroLedger — verified** (read-only, commit `abd602b`, branch `master`).
- `backend/src/llm/infrastructure/adapters/openai-compatible.adapter.ts:153-162`: `LlmHttpError extends BadRequestException`, sets `httpStatus`; the parent sets `status = 400`. The classification defect follows.
- `backend/src/ai/ai.service.ts:98-121`: `withRetry` reads `httpStatus` first (`:110`), falls back to `status` (`:111`), validates the code is an integer 100–599 (`:112-115`), logs the attempt (`:119`), and retries only `status === 503` (`:120`). Fixed in `abd602b`.
- `experiments/retry-contract-mismatch-agroledger/README.md` is the recorded experiment; this document does not re-run it.

**Gawe — verified** (read-only, commit `247b380`, branch `main`). `backend/src/gawe/llm/backoff.py:1-14` is a pure function library for *when* to retry; the caller owns sleep and randomness. The error-handling boundary (which errors are retried at all) lives in `client.py` per the topic page; its retry budget and cancellation are recorded as missing — open debt, not a taught pattern.

**TryoutSim / Raccoon Coffee — not used here.** The case studies list them, but no error-handling behaviour specific to this topic was verified in their source for this document. They are omitted rather than invented.

**Hypothetical, labelled.** A service that catches `Exception` and returns `200` with `{ok:false}` turns every failure into a success for its uptime metric and hides outages. Not a project claim.

## H. Guided practice

**T7-P1: classify before you build.** Take these six cases and write the decision (retry / terminal / retry with backoff) and the reason, before writing any code:

1. `GET /items/42` → `503`
2. `POST /orders` (no idempotency key) → `503`
3. `GET /items/42` → `404`
4. `GET /reports` → `429` with `Retry-After: 30`
5. `PUT /items/42` → timeout after 10 s
6. `POST /login` → `500`

Then run F1's classifier and compare. Any case where your reasoning differs from a simple status rule is the interesting one; write down why. Expected observations: (2) terminal for retry without an idempotency key; (5) retry safe because `PUT` is idempotent — but the timeout may mean the write *succeeded*, so a retry must be the same `PUT`, which it is; (6) a `500` on login is usually terminal until diagnosed.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E7.1 — Classification table.** For each of: 400, 401, 403, 408, 429, 500, 502, 503, 504, ECONNRESET, DNS failure, timeout: is retry the right default? Write "yes/no and why" for the operation you're thinking of, and state the operation.

### Intermediate (L2)
- **E7.2 — Reproduce the mismatch.** Build the original `BadRequestException`/5xx shape above and show a 503 classified as non-retryable. Then fix it the way AgroLedger fixed it.
- **E7.3 — Cause chain.** Write a two-level wrapper that preserves the cause in both Python and Node. Show the trace displays both.

### Advanced (L3)
- **E7.4 — Cancellation.** Write a retry loop with a cancellation flag; prove it stops within one iteration when cancelled.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must assert that a classification function says *retryable* for 503 and 429 and *terminal* for 400 and 401, and that the two-level wrapper keeps the original exception reachable from the outer one. Exit 1 on any mismatch.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t7). Read it only after attempting.

## K. Self-assessment

1. What are the three things an error must carry?
2. Why is retryable a property of the operation?
3. What was AgroLedger's bug, in one sentence?
4. When is a fallback a lie?
5. What is the rule for exceptions versus return values?
6. **Scenario.** Your retry loop for a payments API passed every test and, in production, charged twelve customers twice during a short outage. Explain the chain of decisions that allowed that, in terms of this topic's rules.
7. **Scenario.** An operator says "we retried for 40 minutes". What three missing things does that sentence suggest, and what would you put in place?

## L. Definition of done

- [ ] You have a classification table for at least eight failure kinds, each with the operation stated.
- [ ] You reproduced the AgroLedger mismatch locally (old classifier says terminal for a 503) and fixed it the way the source does.
- [ ] You read `abd602b` in the AgroLedger checkout (read-only) and can point at the line the fix changed.
- [ ] You preserved a cause chain in both Node and Python and showed the trace of both.
- [ ] You wrote a retry loop that stops within one iteration when cancelled, and showed the attempt count.
- [ ] You can state which of a budget, idempotency, and cancellation your own code lacks.
- [ ] A `tests/selfcheck.py` exists for the classifier and cause-chain contract and passes.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §7](../study-packets/phase-0-foundations.md#7-error-handling).
- AgroLedger: `backend/src/ai/ai.service.ts` and `backend/src/llm/infrastructure/adapters/openai-compatible.adapter.ts` at `abd602b` (read-only); experiment record [`experiments/retry-contract-mismatch-agroledger`](../../experiments/retry-contract-mismatch-agroledger/README.md).
- Retry design: [11 — Retry backoff and jitter](../../11-reliability-engineering/retry-backoff-and-jitter.md).
- Node `Error` `cause` option and `AbortController` docs; Python `raise ... from` docs (offline).

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, error-as-category+context+cause theory, retryable-vs-terminal rule, fallback and exception rules, the AgroLedger case, 5-row traps table, E7.1–E7.4, selfcheck contract, 5 self-test questions. Added: the verified source lines, the cancellation demonstration, and the operation-vs-status distinction.*
