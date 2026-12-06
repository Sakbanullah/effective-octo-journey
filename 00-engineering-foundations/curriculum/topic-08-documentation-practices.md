# 8. Documentation practices

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 8](../study-packets/phase-0-foundations.md#8-documentation-practices). Original theory, ADR example, traps, exercises and self-test preserved; reordered.
> Shell: none required for the examples; one Markdown fixture and a shell for the optional check.

---

## A. Learning objectives

After this topic you can:

1. Explain what documentation is *for* and who reads it, at which moment.
2. Write a README that answers the four questions a reader asks, in the reader's order.
3. Write a decision record (ADR) that records *why*, and know how a decision is reversed.
4. Write a docstring that states the contract, and delete a comment that restates the code.
5. Judge documentation by one measure: can a stranger answer one question in one place?

## B. Prerequisites

- [Topic 1 — Software engineering fundamentals](topic-01-software-engineering-fundamentals.md): a requirement names behaviour someone can check; documentation is where that behaviour and its reasons are written down.
- A project of your own with a README.

## C. Fundamentals

**Why documentation exists.** A program is read far more often than it is written — by its authors next week, by a reviewer today, by an operator at 02:00. Documentation is the part of the program that answers *why* and *how to use it* without running it. Code answers *what happens*; documentation answers *what it is for, how to run it, and what will break*.

**What happens if you skip it.** Every question is re-answered by reading code; the answers are inconsistent; and the most expensive ones (why this constant, what invariant this must not violate) are only known to whoever wrote it.

**Who reads what.** A new teammate reads the README first. A reviewer reads the change and the ADR for its reason. An operator reads the API documentation and the error messages. A future maintainer reads the docstring at a call site. Each needs a different document, at a different time — and writing the wrong one is why "documentation is a chore" is common.

## D. Mental models and analogies

| Document | Reader, moment | Analogy |
|---|---|---|
| README | new user, arrival | a shop sign: what this place is and how to enter |
| ADR | maintainer, before changing behaviour | a signed contract explaining a choice and its terms |
| Docstring | caller, at the call site | a medicine label: dose, effect, interactions, warnings |
| Comment | author, six months later | a note in the margin saying *why* this is this way |
| Runbook | operator, during an incident | a checklist you can follow half-asleep |

Each analogy stops at the same place: the reader may be wrong, and the document must still be exact.

## E. Technical deep dive

**README: the four questions in order.** (1) What is this? (2) Why does it exist? (3) How do I run it? (4) What breaks? Sections that answer any of these are earned; the rest are not. The run command goes *first among the practical sections*, because a reader who cannot run it cannot use anything else.

**ADR: six fields.** title, date, status, context, decision, consequences, alternatives considered. The point is *why*, and what would have been different. An ADR is immutable: reversal is a new ADR that supersedes it. (v1 listed "title, date, status, context, decision, consequences, alternatives" as the fields; the table below uses them as six.)

**Docstrings: the contract, not the implementation.**
- what goes in, and its constraints;
- what comes out;
- what errors are raised;
- side effects;
- thread-safety, where relevant.
"Returns the user" is not documentation. "Return the user, or raise `NotFound` if the id is unknown" is.

**Comments.** A comment is what the code cannot say: why this ordering, why this constant, what invariant is held. A comment that restates the code is deleted, because it will drift and then lie.

**The measure of documentation.** A reader who has never seen the code can ask a question and get it answered *in one place*. If it takes three files to answer "how do I run this", the documentation is not done. The test is a **question you can actually ask**, not "is it complete".

**Common misconceptions.** (1) "More documentation is better" — a wrong document is worse than none. (2) "Docstrings are for the IDE" — they are a contract for the caller. (3) "ADRs are for big decisions" — small irreversible decisions are exactly where the reason is forgotten.

**Trade-offs.** Documentation written before code records intent; documentation written after code records what happened (and sometimes hides it). Both are valid; the ADR should be written before, the README after the first working run.

## F. Worked examples (guided)

### F1. An ADR that answers "why" (L1, guided)

```markdown
# 0001 — Retries use exponential backoff with full jitter

Status: Accepted (2026-12-05)

Context: Gawe's LLM calls retried at a linear 1s delay. At 500 callers,
retry attempts clustered into the same second.

Decision: exponential backoff with full jitter, honouring Retry-After.

Consequences: peak retry bucket fell from 500 to 139 at 50ms resolution;
the retry budget and cancellation still do not exist (see ROADMAP debt).

Alternatives: fixed delay (rejected: same clustering); linear backoff
(rejected: still clusters).
```

(Retained from v1.) Every line answers "why": the context is the *failure observed*, the consequences name the measurement **and** what remains missing, and the alternatives section names what was rejected and why. An ADR without consequences and alternatives is a decision with no reasoning.

Variation: reverse it — a new ADR `0002 — Retry budget and cancellation` with status Accepted that supersedes 0001's *limitations* (not its decision). The old record stays.

### F2. README: reorder to the reader's order (L2, guided)

A typical README starts: project name, a paragraph of history, a screenshot, badges, then installation — the run command near the bottom. The reorder:

1. one line: what it is;
2. the command that runs it (with the one prerequisite);
3. what it does, when run;
4. what breaks, and what to do then;
5. development notes, contributing, licence.

Expected observation: after the reorder, a stranger can be productive after reading two lines. The check: give the README to someone who has not seen the project and ask them to run it — time them until they have it running. That time is the measurement (hypothetical here; no project is timed in this document).

### F3. Docstring as a contract (L2)

```python
def find_user(user_id: int) -> dict:
    """Return the user with this id.

    Arguments:
        user_id: positive integer id of an existing user.

    Returns:
        the user record as a dict with at least "id" and "email".

    Raises:
        NotFound: if no user has this id.
        ValueError: if user_id is not a positive integer.

    Side effects: none.
    """
```

Compare with a restatement: `"""Find the user and return it."""` — a caller cannot decide what to pass in, what a miss returns, or whether the function touches anything. The test: can you call it correctly *from the docstring alone*, including the failure case?

### F4. The comment that should be code, and the one that should not (L3)

```python
# Bad: restates the code (will drift)
i = i + 1  # increment i

# Good: explains why
# Retry-After is a floor, not a cap: the server asked for at least this long.
delay = max(retry_after, jitter)
```

The first line can be deleted; the second cannot be recovered from the code. The rule: if the comment would still be true for a *different* implementation of the same function, it is a contract (keep); if it only describes this code, delete it.

## G. Real-world engineering applications

**Gawe — verified (read-only).** `backend/src/gawe/llm/backoff.py:1-14` is a module docstring that states the *policy* (exponential formula, full-jitter scheme, `Retry-After` as a floor, the documented deviation), not the code. That is the contract form this topic teaches, applied to a numeric module. Reading it, a caller knows what to expect without opening the functions. Read-only inspection, commit `247b380`.

**AgroLedger — verified (read-only).** `backend/src/ai/ai.service.ts:107-109` carries a two-line comment explaining *why* `httpStatus` is read before `status`: "the inherited `status` is always 400 (BadRequestException)". The code cannot say this; the comment is exactly the "why" this topic keeps. Without it, a future maintainer would "simplify" the classifier and reintroduce the defect.

**This curriculum — verified.** Every topic document ends with a *retained* line naming what was kept from packet v1, and the packet's original file is untouched. That is the immutability rule of ADRs applied to curriculum versions: a revision is a new document, the old one is not edited.

**Hypothetical.** A README whose first code block does not run because of one missing step in the prerequisites: the reader loses the same time every time someone joins. Illustrative.

## H. Guided practice

**T8-P1: the one-question test.** Write down three questions a stranger would ask about one of your projects ("how do I run it?", "what happens if the database is down?", "why an in-memory cache instead of Redis?"). For each, open the README and time how long it takes to find an answer, following only links. Record the seconds, and for each answer, whether it was *in one place* or scattered.

Expected: at least one of the three is scattered across two or more files (usually the "why" question, which belongs in an ADR). That is the exercise, and the fix is to create the missing document, not to append to the README.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E8.1 — README first-pass.** Take a project of yours. Reorder its README so a newcomer hits the four questions in the reader's order.

### Intermediate (L2)
- **E8.3 — Docstring contract.** Rewrite one docstring into contract form: arguments, return, raises, side effects. Then someone can call the function from the docstring alone.

### Advanced (L3)
- **E8.2 — Three ADRs.** Write ADRs for three decisions already made in one of your projects (e.g. "chose Postgres over SQLite", "JWT without refresh rotation"). Include consequences and rejected alternatives.

**Selfcheck contract (not a Python test — the objective is written).** Evidence is: the reordered README, one contract-formed docstring, three ADRs each with consequences and alternatives, and the one-question timing table from H. v1 proposed a Python check (run the README's first code block, assert ADR sections). That check is optional engineering, not proof of this topic's learning; it is not required, and the README-run part has the fewest false positives if you want a mechanical aid — it proves the first command works, nothing more.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t8). Read it only after attempting.

## K. Self-assessment

1. What are the four questions a README answers?
2. Why is an ADR immutable, and how is a reversal recorded?
3. What does a docstring describe that a comment does not?
4. When is a comment justified?
5. How do you know a docstring is a restatement?
6. **Scenario.** You join a project where the README says the queue is "Redis-backed" but the code imports `node:events`. What document is missing, and what would you write first?
7. **Scenario.** An incident review finds that nobody knew why the retry cap was 8 seconds. Which document would have answered it, and which two sections of it are most likely empty?

## L. Definition of done

- [ ] You have reordered one README so the run command appears before any history.
- [ ] You have one docstring in contract form, including the failure case, and can show a caller using it without reading the code.
- [ ] You have three ADRs with context, decision, consequences and rejected alternatives.
- [ ] You have run the one-question test and fixed one scattered answer.
- [ ] Evidence is a written entry (not a selfcheck) on the topic page and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §8](../study-packets/phase-0-foundations.md#8-documentation-practices).
- `templates/learning-topic.md` in this repository as an example of a contract-shaped document.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, README/ADR/docstring/comment theory, the ADR example, 4-row traps table, E8.1–E8.3, 5 self-test questions. Changed: the selfcheck contract replaced by a written evidence definition.*
