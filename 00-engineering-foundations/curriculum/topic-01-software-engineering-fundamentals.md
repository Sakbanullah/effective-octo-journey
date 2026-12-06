# 1. Software engineering fundamentals

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 1](../study-packets/phase-0-foundations.md#1-software-engineering-fundamentals). Original theory, coupling table, traps, exercises and self-test preserved; reordered. This is the first topic of the curriculum even though it is not the first one you *work through* — it needs no tooling, and it sets the vocabulary every later topic uses.

---

## A. Learning objectives

After this topic you can:

1. State what software is made of — parts with relationships — and why the relationships matter more than the parts.
2. Turn a wish into a requirement someone can check, and say why an untestable requirement causes design failure.
3. Explain coupling and cohesion as costs of change, not as good/bad words.
4. Name the three kinds of coupling and give an example of each.
5. Explain modularity as "what changes together lives together" and why "many files" is not modularity.
6. Write a requirement trace and measure real module boundaries from history.

## B. Prerequisites

- None. No tool needs to be installed; the examples are in plain text and one shell command.
- A general familiarity with writing programs, and one project of your own to look at.

## C. Fundamentals

**What software is, structurally.** A program is not a single object; it is a set of **parts** (functions, modules, services, files, tables) and **relationships** between them (calls, imports, shared data, events). The way to judge a design is not how clever a part is, but **what it costs to change one part** — because every program changes, continuously.

**Why requirements exist.** A requirement describes behaviour someone can *check*. Without it, you cannot say whether the software is done, whether a change broke it, or whether a review approved the right thing. Turning a wish ("should be fast") into a requirement ("p95 of GET /orders < 200 ms at 50 rps") is the first act of engineering, not paperwork.

**What happens if you skip it.** Two people build the wrong thing and discover it late; a change to one part silently breaks another because nobody recorded which requirement depended on it; a review cannot judge a change because there is nothing to judge it against.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Requirement | a sentence in a contract: a check someone could carry out | the check is often a measurement, not a yes/no |
| Coupling | how much two people need to talk to coordinate | people can ask questions; modules only have the interfaces you gave them |
| Cohesion | one person, one job, well done | a "job" can still be too broad; cohesion is relative to the change, not to the job title |
| Module boundary | a door in a wall — not a new building | a door that opens every five minutes is the same as no wall |
| Change cost | the seam loose clothes are cut along | the seam is discovered by wearing, i.e. by changing |

## E. Technical deep dive

**A requirement** names an input, a boundary (a window, a limit), an output, and a scope (per account or per IP). Each clause can be turned into a test; together they rule out interpretations. A requirement that cannot fail is not a requirement; it is a wish.

**Coupling** is the cost of changing one part when another changes. **Cohesion** is how much a part has to do with itself. The target is low coupling *between* parts and high cohesion *inside* them — and the useful measure is the change: when this requirement changes, how many files must I touch? The three kinds, in increasing cost:

| Kind | What crosses the boundary | Why it costs |
|---|---|---|
| Data coupling | scalar values in a call | cheapest; both sides can evolve freely |
| Control coupling | a flag that tells the callee which branch to take | the caller now knows the callee's internals |
| Content / temporal coupling | shared mutable state, shared database tables, "must call A before B" | invisible contracts; break silently |

(Table retained verbatim from packet v1.)

**Modularity** is choosing boundaries so that what changes together lives together. It is not "many small files" — splitting a module that always changes as one unit adds hops and buys nothing. A module cut by *layer* (controllers / services / repositories) looks tidy but couples everything through the layer: a single requirement change usually touches all three.

**A requirement trace** states, for each requirement, the code that satisfies it and the test that proves it. It is the answer to "what will break if I change this?".

**Common misconceptions.** (1) "Low coupling means few imports" — coupling is about change, not import counts. (2) "High cohesion means a module does one thing" — it means the things it does change together. (3) "A microservice boundary is automatically low coupling" — a network call between two services is still a dependency, with an added failure mode.

**Trade-offs.** Splitting a module reduces the blast radius of a change but adds a boundary someone must maintain; merging reduces the number of interfaces but grows the unit that must change together. Neither is universally right — the measure is the change history.

## F. Worked examples (guided)

### F1. From a wish to a requirement (L1, guided)

```text
Not a requirement: "Login should be secure."
Requirement: "Five failed attempts within 15 minutes for one account
              make the next attempt fail with 429; the counter resets
              after a successful login; the counter is per account,
              not per IP."
```

(Retained from packet v1.) The second names an input (failed attempts), a window (15 minutes), an output (429), a boundary (five), and a scope (per account, not per IP). Every clause can be turned into a test; the first cannot be tested at all.

Now make it weaker, one clause at a time: remove "per account, not per IP" → an implementation that counts per IP still passes every test. Remove "the counter resets after a successful login" → a locked out user stays locked out for 15 minutes after a successful login, which no test catches. The strength of the requirement is exactly the number of interpretations it excludes.

### F2. Coupling on paper (L2)

**Control coupling.** A function that takes a flag and branches inside:

```python
def save(user, skip_validation=False):
    if not skip_validation:
        validate(user)
    ...
```

Every caller must know *that the callee has a validation step* and whether to skip it. Add a second behaviour (e.g. audit) and the flag grows a second meaning — a classic boolean trap.

**Data coupling.** The caller decides first, then passes the already-decided value:

```python
def save_validated(user): ...
def save_unvalidated(user): ...
```

The caller names its intent; the callee does not branch on a flag. A new caller does not need to know about validation internals.

**Content coupling.** Two modules read and write the same table or module-level variable. Neither "owns" it; a change on one side silently affects the other. The fix is to give the data one owner and an interface, not to add more validation on both sides.

### F3. Finding the real modules from history (L2, one command)

```bash
git log --name-only --format='' <range> | sort | uniq -c | sort -rn | head
```

The files at the top are the real modules (the ones that change together), whatever the directories say. Packet v1 records this as E1.3; run it on your project and compare the top files with the "services / controllers / repos" folders.

## G. Real-world engineering applications

- **This repository** is a structure experiment as well as a record: topics by domain, experiments separate, templates that encode the format. The coupling is visible — `templates/learning-topic.md` is one boundary; each domain README is another.
- **Projects.** The case studies in `project-case-studies/` are themselves an exercise in what this topic calls a *requirement trace*: every finding cites a file and a symbol. Read any one and check that every claim has a trace. (Read-only; no new claim is made here.)
- **Hypothetical.** A project where "every feature touches controller, service, and repository" often scores badly on change-set measurement for exactly the layer-cut reason above. Illustrative only.

## H. Guided practice

**T1-P1: one change, counted.** Take a feature you shipped last month. Find its commits (`git log --grep`), list every file each commit touched, and count how many *different top-level directories* the feature crossed. Then: which of those files were *always* changed together? That set is one module by the change measure; if it spans several directories, the directory tree is not the module tree.

A side discovery from building this curriculum, verified on git 2.56 (Git Bash) and git 2.x (WSL) with a two-commit range:

```bash
git log --name-only --format='' v1.0..v1.1 | head
```

```text
b.txt
a.txt
```

The v1 packet taught this with `--format=''`, and the curriculum audit predicted it prints nothing. **It does not** — an empty format suppresses the commit header but leaves `--name-only` output, which is exactly what the measurement needs. The audit was wrong; the run corrected it. Record the habit: a prediction about a command's behaviour that you have not run is a hypothesis, not a fact. (`--no-commits`, the audit's suggested alternative, is **not** accepted by this git: `fatal: unrecognized argument: --no-commits`.) `git log --name-only --pretty=format: v1.0..v1.1` gives the same file list with a blank line between commits.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E1.1 — Requirement trace.** Pick one small feature you have written (in any project). Write three requirements in the failing form above (input, boundary, output, scope). For each, name the test that would prove it. Do not write the code.

### Intermediate (L2)
- **E1.2 — Coupling audit.** In one of your own projects, find one place where a caller passes a flag that selects behaviour inside the callee (`create_user(user, skip_validation=True)` style). List the call sites. Refactor *on paper* first: what would the API look like if validation were a separate step?

### Advanced (L3)
- **E1.3 — Change-set measurement.** `git log --name-only --format='' <range> | sort | uniq -c | sort -rn | head` on a real repo. The files at the top are your real modules, whatever the directories say.

**Selfcheck contract (not a Python test — this topic is conceptual).** A written evidence entry: three requirements, the test named for each, one coupling example from a real project, the change-set table, and one sentence on what the table showed about the directory layout. A Python selfcheck is **not** appropriate here; v1's "assert a fixture demonstrates control vs data coupling" tested string behaviour, not the understanding this topic is about. If you want a mechanical check, the only honest one is the `git log` command's output in H, paired with its explanation.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t1). Read it only after attempting.

## K. Self-assessment

1. What makes one requirement testable and another not?
2. Which coupling kind is cheapest to change, and why?
3. Why can a layer-based split still be high coupling?
4. What does a requirement trace protect you from when requirements change?
5. Give an example of temporal coupling you saw this week.
6. **Scenario.** A product owner asks for "a dashboard". Write three questions whose answers change the design materially (input, freshness/boundary, scope).
7. **Scenario.** Your change-set table shows the top files are all inside one `services/` folder while controllers never appear. What does that suggest about where the module boundaries actually are?

## L. Definition of done

- [ ] You can turn three wishes into requirements that name input, boundary, output and scope.
- [ ] You can show one example of control coupling in a real project and the data-coupled shape that replaces it.
- [ ] You have produced the change-set table for one feature and stated what it says about the directory layout.
- [ ] You can explain why an untestable requirement is a design failure, using an example from your own work.
- [ ] Evidence is a written entry (not a selfcheck) on the topic page, pasted from `templates/learning-topic.md`, linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §1](../study-packets/phase-0-foundations.md#1-software-engineering-fundamentals).
- `git help log` (the `--pretty=format:` vs `--format=` distinction).

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, requirement definition, coupling/cohesion theory, the three-kinds table verbatim, 4-row traps table, E1.1–E1.3, 5 self-test questions. Changed: the selfcheck contract is replaced by a written evidence definition, because the objective is conceptual.*
