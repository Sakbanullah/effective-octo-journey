# 6. Debugging methodology

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 6](../study-packets/phase-0-foundations.md#6-debugging-methodology). Original theory, traps, exercises and verified output preserved; reordered.
> Shell: Node 24 and Python 3.12 on Windows 11; Git Bash where a shell is shown. Outputs below were produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. State what a bug is in observable terms and why "it fails" is not one.
2. Produce a deterministic reproduction and explain why debugging without one is guessing.
3. Form a hypothesis with a prediction that can be falsified, and design the smallest experiment that separates competing hypotheses.
4. Read a stack trace as evidence about the call path, not as an error message.
5. Use a debugger and logging as instruments, and know which to reach for first.
6. Tell a fix from a symptom change, and write the root cause down before closing.

## B. Prerequisites

- [Topic 4 — Linux command line](topic-04-linux-command-line.md) if the bug involves processes; [Topic 5 — Shell scripting](topic-05-shell-scripting.md) if it involves scripts. Neither is strictly required to run the examples here, but both give the vocabulary the traps use.
- One runtime you can run programs in: Node or Python. The examples use both.

```bash
node -v; python --version
```

Expected on this machine: `v24.19.0` and `Python 3.12.10`.

## C. Fundamentals

**What a bug is.** A **bug** is a difference between two things: what the program *did* and what it *should have done*. Both halves have to be stated, or there is nothing to check. "It fails" names neither; "for input X, it prints 0 but should print 1" names both and can be run again.

**Why debugging methodically beats editing until it works.** Each edit changes the program. If you make five edits and the bug disappears, you know one of five things fixed it, or that the edits cancelled. You do not know which, and you cannot explain the fix to anyone, including your future self. Worse: the bug may still be there, hidden by a changed condition, and reappear under load or in production.

**The loop.** Debugging is the scientific method applied to a program: **observe → hypothesise → predict → test → conclude**. The hard part is not the idea; it is insisting that every step produces an observation you could not have made by staring at the code.

**What happens if you skip it.** The default human behaviour is "change something and see". It is fast for easy bugs and catastrophic for intermittent ones: with five candidate causes, five guesses, and a bug that appears once in fifty runs, "it works now" is nearly always a coincidence. Method is what makes coincidence unlikely.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Reproduction | a witness statement you can record and replay | programs have hidden state (time, randomness, network) that a witness never has |
| Hypothesis | a suspect in a detective story | a hypothesis needs a prediction; a suspect needs a motive |
| Experiment | a controlled test that separates two suspects | you can never run the same program twice with exactly the same external world |
| Isolation | narrowing the locked room | the bug is often a combination, not one room |
| Stack trace | a map of where you have been | the map is the call path at the moment of failure, not the path that caused it |
| Debugger | a slow-motion camera | slow-motion changes timing, which changes some bugs |
| Root cause | the first domino | the real world often has a *chain*, not a domino |

## E. Technical deep dive

**Reproduce.** A reproduction is deterministic when the same command, input and environment always produce the same failure. Sources of nondeterminism: time (`now()`), randomness (`Math.random`, unordered sets, hash seeds), concurrency (scheduling), external services, and iteration order of maps. Freeze each: inject a clock, seed the RNG, fix the schedule to a single thread, stub the service, sort the keys. If the failure is 1-in-50, run it 500 times and count.

**Isolate.** Change one variable per experiment. Bisection applies to *inputs* (which field?), to *calls* (which library function?), and to *environment* (which variable?). Topic 3's `git bisect` is the same idea over time.

**Hypothesise with a prediction.** "The timeout is too short" becomes testable only as: *if the timeout is the cause, doubling it removes the failure; if it does not, the timeout is not the cause*. Write the prediction before the experiment; otherwise you will interpret any result as confirmation.

**Observe.** Instruments, in increasing cost:
- `print`/logging — cheap, visible, but changes timing;
- structured logging (request id, fields) — the first tool for intermittent bugs;
- stack traces as data — `error.stack`, `traceback.extract_tb`;
- the debugger — breakpoints, step, inspect variables;
- profilers and tracers — for performance and ordering.

**Debug traces.** A log of experiments, each one a row: what changed, what was observed, what it rules out. The rule that rules out is what turns a trace into progress. **Hypotheses killed** is the metric, not time spent.

**Common misconceptions.** (1) "Reading the code carefully is debugging." Reading is how you form hypotheses; it cannot test one, because the code you read is not the code that ran (different versions, flags, data). (2) "The error message is the bug." The message names a symptom at a location; the cause is upstream. (3) "Reproducing is extra work." The reproducer *is* the work: it is the only thing that lets you claim a fix.

**Trade-offs.** A debugger is exact and slow; it perturbs timing and hides races. Logging is fast, survives in production, but is noisy and lossy. A profiler tells you where time goes, not why the result is wrong. The choice is by bug class: deterministic logic → debugger; intermittent → logging and reproduction; performance → profiler.

## F. Worked examples (guided)

### F1. From "it fails" to a reproduction (L1, guided)

**Goal:** turn a vague report into a command that fails every time. The bug is the closure: a list of functions that all print the same value.

```bash
node -e '
const fns = [];
for (let i = 0; i < 3; i++) fns.push(() => i);
fns.forEach((f, i) => process.stdout.write(`[${i}]${f()} `));
process.stdout.write("\n");
'
```

Expected (verified):

```text
[0]0 [1]1 [2]2 
```

That output is *correct* for `let` — each iteration creates a new binding. The bug is reported when the project uses `var`:

```bash
node -e '
const fns = [];
for (var i = 0; i < 3; i++) fns.push(() => i);
fns.forEach((f, i) => process.stdout.write(`[${i}]${f()} `));
process.stdout.write("\n");
'
```

```text
[0]3 [1]3 [2]3 
```

The reproduction is now: "`var` in a `for` loop; three closures; all print 3". That statement is the whole investigation, and it can be run in under a second. Why does it happen? `var` is **function-scoped** — one `i` variable exists for the whole function body, and every arrow closes over that one variable. When the loop finishes, `i` is 3, and all closures read 3. `let` is **block-scoped**: each iteration of a `for` loop with `let` creates a *new* binding for the loop variable, so each closure captures a different `i`.

Variations: `for (var i = 0; i < 3; i++) { let j = i; fns.push(() => j); }` fixes it in a codebase that must keep `var`; `fns.map((f, i) => f(i))` bypasses the closure entirely.

### F2. Hypothesis, prediction, experiment (L2, guided)

**Goal:** decide between two causes of a number that is zero with one experiment, and learn to write the prediction first.

The setup: `count.py` counts lines, and the count is 0.

```bash
printf 'a' > no-newline.txt
printf 'a\n' > with-newline.txt
python - <<'EOF'
from pathlib import Path
for f in ['no-newline.txt', 'with-newline.txt']:
    t = Path(f).read_text()
    lines = t.split('\n')
    print(f, repr(t), 'len(split)=', len(lines), 'minus-empty=', len([l for l in lines if l]))
EOF
```

Expected (verified):

```text
no-newline.txt 'a' len(split)= 1 minus-empty= 1
with-newline.txt 'a\n' len(split)= 2 minus-empty= 1
```

Two candidate causes, written as hypotheses:
- **H1:** the file has no trailing newline, and the counter counts newline characters, so it reports 0.
- **H2:** the counter removes empty lines, and the result should be 1 in both cases.

Experiment: run the real counter once on each file and look at the value, not the code. `wc -l` is the real-world instance of H1: `printf 'a' | wc -l` prints `0` while `printf 'a\n' | wc -l` prints `1` (v1 verified this). H1 is confirmed; H2 is ruled out because `minus-empty` is 1 for both. Predictions before running: "H1 predicts 0 for no-newline and 1 for with-newline; H2 predicts 1 and 1."

### F3. Reading a stack trace as evidence (L2)

```bash
node -e 'function a(){b()} function b(){c()} function c(){console.log(new Error("here").stack.split("\n").slice(0,4).join("\n"))} a()'
python - <<'EOF'
import traceback
def a(): b()
def b(): c()
def c(): raise KeyError("here")
try:
    a()
except KeyError as e:
    print([(f.name, f.lineno) for f in traceback.extract_tb(e.__traceback__)])
EOF
```

Expected (verified):

```text
Error: here
    at c ([eval]:1:62)     (Node: first line after the message is the innermost frame)
    at b ([eval]:1:32)
    at a ([eval]:1:14)
[('<module>', 6), ('a', 2), ('b', 3), ('c', 4)]   (Python: outermost first)
```

The two orderings are **opposite**, and that is a common source of confusion. Node's first `at` is the **innermost** frame — where the error was created (`c`). Python's `extract_tb` returns the **outermost** frame first: `<module>` (line 6, where `a()` was called), then `a`, `b`, and `c` last. Either way the deepest frame is `c`: the failure was raised there, and `a`/`b` only carried it. A trace tells you the path, not the cause: if `c` failed because of data prepared in `a`, the trace shows `a` was on the path but not why the data was wrong. That is why traces point you at what to inspect, not at what to change.

### F4. The reproduction habit on a real intermittent case (L3)

v1's E6.1: take a bug from a real project and reproduce it 100% of the time in under 10 seconds. The method in steps:

1. Write the reproducer as a script in a throwaway directory, not in the project.
2. Loop it: `for i in $(seq 1 500); do node repro.js >/dev/null || { echo "failed at $i"; break; }; done`.
3. Record the failure rate, then remove one source of nondeterminism at a time until the rate is 100% or nothing is left.
4. Only then open the project.

**Hypothetical example** (no project in this repository is run here): a test that fails "sometimes" can be pinned by seeding the RNG and fixing the clock; if it still fails, it is a concurrency bug and needs a deterministic harness (topic 6 only points at this; concurrency has its own domain). The rule from v1 is kept: **until you have a deterministic reproducer, do not touch the code**.

## G. Real-world engineering applications

**Gawe — verified.** `D:\gawe\backend\src\gawe\llm\backoff.py` is a module of pure functions with no clock and no I/O, explicitly so its retry-timing behaviour can be tested deterministically (module docstring, lines 1–14). That is debugging-by-design: the author removed the nondeterminism (sleeping, random generator ownership) from the code that needs to be reasoned about, and put it in the caller. When a retry timing looks wrong, the cause is either the formula (testable to the nanosecond) or the caller's clock (inspectable), never both at once. Verified by reading the module read-only (commit `247b380`, branch `main`).

**AgroLedger — verified.** In `D:\agroledger\backend\src\ai\ai.service.ts:119` the retry loop logs `[AI] attempt ${attempt} failed with status ${status}` on every failed attempt. That is the "structured logging" instrument: the log records the *classification input* (status), not a free-form message, so a reader can compare what the retry loop decided against what the operation should have done. Verified by reading the source read-only (commit `abd602b`, branch `master`). The recorded defect story in `experiments/retry-contract-mismatch-agroledger/` was found this way — a claim to check against the case study, not to re-run here.

**A hypothetical, explicitly.** A web app that "randomly" returns 500s at 02:00: the reproduction step (fix the clock, log request ids) turns "random" into "all requests whose id ends in 7 hit a worker with a stale cache". That is the shape of every successful intermittent investigation. Not a project claim.

## H. Guided practice

**T6-P1: a witness statement.** Take this bug report, verbatim: *"Sometimes the export button does nothing."* Write, then run:
1. one sentence naming what was observed and what should have happened;
2. three hypotheses, each with one observation that would rule it out;
3. the first experiment you would run and what its two outcomes would each mean.

Nothing in the project needs to exist for this exercise: the deliverable is the plan. Then run F2's two-file experiment and check that your predicted values matched.

Expected observations: your three "rules out" observations should each be different in *kind* (one about input, one about timing, one about the environment), not three flavours of logging. If they are three logs, the hypotheses overlap and the experiments cannot separate them.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E6.4 — Closure bug.** Show the `let`/`var` difference above. Predict the output before running each.

### Intermediate (L2)
- **E6.2 — Between-hypotheses test.** Write down three hypotheses for one bug. For each: one observation that would *rule it out* (not confirm it). Run the experiments that distinguish them.
- **E6.3 — Debug trace.** Keep a table like the one above for one session. Count the hypotheses you killed versus confirmed.

### Advanced (L3)
- **E6.1 — Deterministic reproducer.** Take one bug from a real project and write the throwaway script that reproduces it 100% of the time in under 10 seconds. Until then, do not touch the code.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must build a fixture bug that is nondeterministic *only* in one dimension (e.g. closing argument), then assert that your reproducer script fails 100 times out of 100 for the broken fixture and passes 100/100 on a fixed fixture. Exit 1 if either is not deterministic.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t6). Read it only after attempting.

## K. Self-assessment

1. What must be true before a failure is debuggable?
2. What does a deterministic reproducer let you skip?
3. Why is "reading the code" not a test of a hypothesis?
4. How do you tell a fix from a symptom change?
5. What is the difference between `let` and `var` in the closure example?
6. **Scenario.** You fixed an intermittent bug by adding a 100 ms sleep and it stopped failing for a week. What have you proved, what have you not proved, and what do you do next?
7. **Scenario.** A stack trace points at line 40. Give two reasons the bug might be somewhere else, and how you would tell.

## L. Definition of done

- [ ] You have written a reproduction for one bug that fails 100% of runs in under 10 seconds, and can explain why each source of nondeterminism was removed.
- [ ] You have three hypotheses for one bug, each with a *ruling-out* observation, and you ran at least two of those experiments.
- [ ] You have a debug-trace table from one real debugging session with hypotheses killed and confirmed counted.
- [ ] You can read a Node and a Python stack trace and say which frame is innermost in each.
- [ ] You can explain why a `var` closure prints 3 and a `let` closure prints the index.
- [ ] You can name the bug class each instrument fits (debugger, logging, profiler) and its trade-off.
- [ ] A `tests/selfcheck.py` exists for the reproducer contract and passes.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §6](../study-packets/phase-0-foundations.md#6-debugging-methodology).
- `node --inspect` and `python -m pdb` help text (offline); `traceback` module docs.
- Reproduction of the `var`/`let` closure output: verified on Node 24.19.0, 2026-12-06.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, reproduce/isolate/hypothesise/test theory, debug-trace table, 5-row traps table, Node/Python/closure verified examples, E6.1–E6.4, selfcheck contract, 5 self-test questions.*
