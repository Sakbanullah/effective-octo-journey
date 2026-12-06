# 9. Technical problem-solving

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 9](../study-packets/phase-0-foundations.md#9-technical-problem-solving). Original theory, worked estimate, traps, exercises and self-test preserved; reordered.

---

## A. Learning objectives

After this topic you can:

1. State a problem as a question with a success test, and tell it apart from a wish.
2. Decompose a problem into parts that can be worked independently, each with a done test.
3. List a problem's constraints before designing, and say which ones are discovered too late.
4. Produce an estimate with a model, a range derived from unit estimates, and a stop condition.
5. Calibrate estimates from history rather than feelings.

## B. Prerequisites

- [Topic 1 — Software engineering fundamentals](topic-01-software-engineering-fundamentals.md): a requirement is a statement someone can verify; a part of a problem is the same idea applied to a task.

## C. Fundamentals

**What a problem is.** A problem is a question with a success test. "The system is slow" is not a problem; "GET /orders takes 2 s and the target is 200 ms; which part consumes the time and how do I reduce it?" is. The success test is what tells you when to stop.

**Why decomposition.** A large problem cannot be attacked in one step; it is a pile of claims nobody has checked. A **part** is a piece you can work on independently and check when done. A part without a done test is not a part — it is a hope.

**Why constraints first.** Half of design failures are constraints discovered too late: the existing database cannot be migrated at that hour, the team has no one who knows the language, the client library does not support the feature. Write them down before designing; every design that ignores one has to be redone.

**What happens if you skip it.** The estimate becomes a guess, the wrong part is built first, and the work on a wrong path has no stopping point.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Problem | a bet with a payout condition | the condition must be measurable, not "looks better" |
| Part | a leg of a journey with its own destination | legs can be reordered; dependencies decide the order |
| Constraint | walls of the room you must work in | some walls are movable at a cost; know the cost |
| Estimate model | count × unit cost + buffer | the unit cost is yours, from history; the count is visible |
| Stop condition | a tripwire: if this happens, stop and rethink | the tripwire must be reachable *before* the deadline |

## E. Technical deep dive

**Decomposition.** Split into parts that (a) can be worked independently, and (b) have a clear "done" test. A done test is checkable in a minute: "the endpoint returns 200 for an existing id and 404 for a missing one" — not "endpoint done". If a part cannot be checked, split it until it can.

**Constraint analysis.** The inputs that are *not* free to choose: time, budget, correctness requirements, environment, existing code, skills, legal/security boundaries. Write them down first; re-list when one breaks through.

**Estimation.** An estimate without a range or a model is a guess. The model: count the units, estimate a unit, multiply, add a buffer for the units you will discover. Track past estimates against reality; the ratio is your personal calibration. Do not adjust *this* estimate by feeling; adjust the *unit* estimate from history. (v1 wording retained.)

**Stop conditions.** Before starting, define the point at which you stop and ask for help, throw away, or change approach. Without it, a wrong path consumes unbounded time. A stop condition must be *observable*: "if the first call site takes more than 1 hour, the shared helper is wrong".

**Calibration.** Keep a small table: estimate, actual, ratio. After five rows you know your average ratio (often 1.5–2× for unfamiliar work). Apply the ratio to the *unit* estimates next time, and report the range.

**Common misconceptions.** (1) "Estimation is impossible, so don't" — a range with a model is useful; a point guess is not. (2) "Constraints slow me down" — discovering them late is slower. (3) "A part is done when I stop working on it" — done is a property of the done test.

**Trade-offs.** Smaller parts are easier to check but need more integration; larger parts are faster to start but harder to verify. The estimate's buffer is larger for more parts you have not seen. The stop condition can be too early (churn) or absent (burn); the right one is named before starting.

## F. Worked examples (guided)

### F1. A problem with a success test (L1)

```text
Wish:     "make the API faster"
Problem:  "GET /orders returns in 2 s at 50 concurrent clients; target p95 < 200 ms;
           which of (database query, serialization, network) consumes the time?"
Success:  "p95 measured by the same load test is under 200 ms, three consecutive runs."
```

Why the second form works: it names the input (50 clients), the metric (p95), the target (200 ms), the candidates (three), and the success test (three consecutive runs). The first form names none.

### F2. Decomposition with done tests (L1 → L2)

*v1 worked example, retained:* add "retry with backoff" to three outbound HTTP call sites.

```text
Task: add "retry with backoff" to three outbound HTTP call sites.
Units: 3 call sites × (change) + 1 shared helper + 1 test
Unit estimates: helper 0.5 h, each site 0.25 h, test 1 h, integration 0.5 h
Model total: 0.5 + 0.75 + 1 + 0.5 = 2.75 h
Range: ±50% → 1.4–4.1 h
Stop condition: if the first call site takes > 1 h, the shared helper
is wrong; reconsider before touching the second.
```

Why it works: every line is a unit you can count or estimate; the buffer is a stated percentage, not a feeling; the stop condition is observable and brings the check *before* the third call site. A part without a done test would be "make it reliable" — split it.

### F3. Constraints found late (L2)

For the same task, the non-negotiables before designing:
- the helper must not be used on a `POST /payments` (idempotency — topic 7);
- the existing tests must keep passing with zero retries in the test environment;
- the backoff constants are internal (Gawe chose this; see `11-reliability-engineering/retry-backoff-and-jitter.md`);
- the timeout budget of the caller sets the maximum total delay.

Each is a constraint; none came from the estimate. A design that ignores the first produces duplicate payments; one that ignores the fourth hangs past the caller's timeout. That is why constraints are listed before units are counted.

### F4. Calibration table (L2 → L3)

```text
task                 estimate   actual   ratio
login rate limit       2 h       3.5 h   1.75
export CSV             4 h       3 h     0.75
retry helper           3 h       5 h     1.67
                                  mean   1.39
```

Next estimate uses `1.39 × model` and reports `model–model×2`. The table is the evidence; a single ratio is a feeling with a number on it.

## G. Real-world engineering applications

**Gawe — verified (read-only).** `11-reliability-engineering/retry-backoff-and-jitter.md` records a case of exactly this topic's "success test": a retry change whose success was specified as a measurement (peak retry bucket at 500 callers, 50 ms resolution) and whose earlier 1 s-resolution run was identified as a measurement artifact. The lesson — the success test must be fine enough to see the effect — is this topic's F1 applied to a real change.

**This curriculum — verified.** The packet v1 → curriculum v2 move was itself decomposed by this topic's method: 11 topics, each with a done test (A–L sections present, outputs verified, v1 content retained, answer key entry), a plan approved before work, and a verification step after. The plan file is the decomposition record.

**Hypothetical.** A "two-week feature" estimated from one unit ("a CRUD endpoint takes a day") and scaled to fourteen endpoints, where the integration turns out to be the work. The estimate had units but the wrong ones; the stop condition (half-way review) catches it. Illustrative.

## H. Guided practice

**T9-P1: decompose before estimating.** Take one task you must do this month. Write:
1. parts, each with a one-minute done test;
2. constraints, before units;
3. units and unit estimates, then the model total and range;
4. one stop condition with a threshold and what you will do when it trips.

Then have someone else check the done tests: can *they* check each one in a minute? If not, the part is too big or the test is too vague.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E9.1 — Decomposition.** Take one nontrivial task you have to do this month. Split into parts with a one-line done test each. If a part has no done test, split it again.

### Intermediate (L2)
- **E9.2 — Constraint list.** For the same task, list the non-negotiables. Any you discover after starting, add with a hypothesis: "would this have changed the design?"

### Advanced (L3)
- **E9.3 — Estimate and record.** Estimate two tasks with the model above. Record the actual time. Compare after the second.

**Selfcheck contract (not a Python test — the objective is a plan, not code).** Evidence: the decomposition with done tests, the constraint list, the estimate with range and stop condition, and at least one estimate-vs-actual row. v1's proposed check ("recompute the range from unit estimates, assert every part has a done test") measures arithmetic and wording, not problem-solving; it is not required. If you want a mechanical aid, a short review by another person is the only honest one.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t9). Read it only after attempting.

## K. Self-assessment

1. What makes a part of a problem a "part"?
2. Which constraints are discovered too late, usually?
3. How do you calibrate an estimate from history?
4. What does a stop condition protect you from?
5. What is the difference between adjusting an estimate and adjusting a unit estimate?
6. **Scenario.** A plan has eleven parts, each with a done test, and an estimate of four days. On day two, six parts are done and one of the remaining turns out to need a database migration. What do you do with the estimate, and why is the stop condition the thing you reach for first?
7. **Scenario.** Write a done test for "the cache is correct" that someone else could check in a minute. If you cannot, what does that say about the part?

## L. Definition of done

- [ ] You have one problem stated with input, metric, target and success test.
- [ ] You have a decomposition where every part has a done test checkable by someone else in a minute.
- [ ] You have listed constraints before units.
- [ ] You have an estimate with a model, a range and a stop condition with a threshold.
- [ ] You have at least one estimate-vs-actual row, and used a calibration ratio on a later estimate.
- [ ] Evidence is a written entry (not a selfcheck) on the topic page and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §9](../study-packets/phase-0-foundations.md#9-technical-problem-solving).
- [11 — Retry backoff and jitter](../../11-reliability-engineering/retry-backoff-and-jitter.md) for the measurement-as-success-test example.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, decomposition/constraint/estimation/stop-condition theory, the retry estimate worked example verbatim, 4-row traps table, E9.1–E9.3, 5 self-test questions. Changed: the selfcheck contract replaced by a written evidence definition.*
