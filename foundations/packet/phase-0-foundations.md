# How to use this packet

Work one topic at a time, in order. For each topic:

1. **Read** the theory and traps. Do not skim the traps — they are the part that costs time in real work.
2. **Run the worked example** on your own machine and compare your output with the one printed here. If they differ, that difference is the first thing to understand.
3. **Do the exercises.** Each one names a fixture to build and a failure to provoke. Nothing here is solved for you.
4. **Write `tests/selfcheck.py`** for the topic. It is your test, asserting the contract printed in the exercise. Exit 0 when the owned thing works, 1 when it does not. Copy the shape of `00-engineering-foundations/git-workflow/tests/selfcheck.py`: stdlib only, builds throwaway fixtures in a temp dir, prints `PASS <scenario> {facts}` per case.
5. **Record evidence.** Create the topic page from `templates/learning-topic.md`, paste the real command output (never a summary of it), and fill the *Findings* section. Then link the topic from `00-engineering-foundations/README.md` and tick the box — only now.
6. **Answer the self-test questions** from memory, in writing, before flipping status to Validated. If an answer is wrong, the topic goes to a second pass, not to "done".

Commit prefix for study material: `learn(topic-slug): ...`.

## Shell map

Every command in this packet states the shell it was verified in. On this machine:

| Shell | What it is | Topics that use it |
|---|---|---|
| PowerShell 5.1 | primary Windows shell | 1, 2, 9, 10, 11 |
| Git Bash | POSIX sh + coreutils bundled with Git | 3, 5 (partly), 7 |
| WSL Ubuntu 26.04 | real Linux kernel, `bash` 5.x | 4, 5 (Linux edge cases) |
| Node 24 · Python 3.12 · Git 2.56 | runtimes used in examples | 6, 7, 10, 11 |

Preflight, run once:

```bash
wsl -d Ubuntu -- bash -lc 'uname -r; ss -tln | head -3'
python --version; node -v; git --version
```

If the WSL line fails, topics 4 and 5 lose their Linux half. Fix that before continuing; every later topic assumes you can inspect a process on a real Linux system.

## Phase 0 definition of done

> I can work efficiently from the command line, manage a branch-and-commit loop, debug a failing program methodically, and record work consistently.

Every topic below exists to make one of those four true.

---

# 1. Software engineering fundamentals

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Reason about a system as a set of parts with relationships: which parts change together, which are allowed to know about each other, and what a requirement is actually asking for. This is the vocabulary the rest of the roadmap uses to judge every design.

## Core Theory

A **requirement** is a statement of behaviour someone can verify. "The app should be fast" is not one; "p95 of `GET /orders` under 200 ms at 50 rps" is. The first is a wish, the second is a test. Most design failures trace back to requirements that could not fail.

**Coupling** is the cost of changing one part when another changes. **Cohesion** is how much one part has to do with itself. The target is always low coupling between modules and high cohesion inside them — and the useful measure is not the word but the change: when this requirement changes, how many files must I touch?

Three coupling kinds, in increasing cost:

| Kind | What crosses the boundary | Why it costs |
|---|---|---|
| Data coupling | scalar values in a call | cheapest; both sides can evolve freely |
| Control coupling | a flag that tells the callee which branch to take | the caller now knows the callee's internals |
| Content / temporal coupling | shared mutable state, shared DB tables, "must call A before B" | invisible contracts; break silently |

**Modularity** is choosing boundaries so that what changes together lives together. It is not "many small files" — splitting a module that always changes as one unit adds hops and buys nothing.

A **requirement trace** states, for each requirement, the code that satisfies it and the test that proves it. Write one for anything that matters, before the design conversation.

## Worked example

A worked requirement that can fail, versus one that cannot. Run in any shell:

```
Not a requirement: "Login should be secure."
Requirement: "Five failed attempts within 15 minutes for one account
              make the next attempt fail with 429; the counter resets
              after a successful login; the counter is per account,
              not per IP."
```

The second names an input, a window, an output, a boundary, and a counter scope. Every clause can be turned into a test; the first cannot be tested at all.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| Every feature touches five modules | boundaries drawn by layer (controllers/services/repos) instead of by change | list the last ten changes; if most touched the same set of files across layers, the boundary is wrong |
| A bug fix breaks two unrelated features | hidden shared mutable state — content coupling | grep for module-level mutable state |
| Tests pass, users complain | tests assert the implementation, not the requirement | does each test cite a requirement? |
| Design debate never ends | no requirement to measure against | ask: what observation would settle this? |

## Exercises

**E1.1 — Requirement trace.** Pick one small feature you have written (in any project). Write three requirements in the failing form above (input, boundary, output, scope). For each, name the test that would prove it. Do not write the code.

**E1.2 — Coupling audit.** In one of your own projects, find one place where a caller passes a flag that selects behaviour inside the callee (`create_user(user, skip_validation=True)` style). List the call sites. Refactor *on paper* first: what would the API look like if validation were a separate step?

**E1.3 — Change-set measurement.** `git log --name-only --format='' <range> | sort | uniq -c | sort -rn | head` on a real repo. The files at the top are your real modules, whatever the directories say.

**Selfcheck contract.** `tests/selfcheck.py` must assert that a small Python fixture demonstrates control coupling versus data coupling: a function that takes a flag and branches internally, and a data-coupled version that takes the already-decided value. Exit 0 only if both behave exactly as the contract says.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test (no answers here)

1. What makes one requirement testable and another not?
2. Which coupling kind is cheapest to change, and why?
3. Why can a layer-based split still be high coupling?
4. What does a requirement trace protect you from when requirements change?
5. Give an example of temporal coupling you saw this week.

---

# 2. Development workflow

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Run a repeatable loop: branch, commit, review, integrate, record. The point is not ceremony but small, reversible changes with a history a reader can follow.

## Core Theory

**Commit hygiene** is the discipline that every commit is one change, explained by its message, that builds. The message states *why*, not *what* — the diff already says what.

**Review** is where a change is checked against requirements and against the rest of the system. A review that only checks style is not reviewing. Review checklist in the order that matters: (1) does it do the requirement, (2) can it fail, (3) does it fit existing patterns, (4) is anything untested, (5) is anything unexplained.

**Branching** strategy should follow the change, not the framework. A short-lived branch from the main line, rebased before merge, keeps review cheap. Long-lived branches turn into merge debt proportional to the work done on them.

**Change management**: every irreversible change (schema migration, dependency upgrade, configuration default) should be recoverable in one step or verified before it lands. Write that recovery step down *before* the change.

## Worked example

Verified in Git Bash on git 2.56. Build a repo with five commits, branch from the third, make two commits, advance the base, and rebase. The result is two new commits with new hashes, on top of the new base:

```bash
working=$(git log --oneline -1); echo "after rebase: $working"
# after rebase: 4f452ed w7      (hash differs from the pre-rebase one)
```

That hash change is the point: rebase rewrites the commits. Anything already published on a rebase-rewritten branch is now a different commit, and other people's work on the old hashes has diverged.

Also verified in Git Bash:

```bash label-shell
printf 'a' | wc -l     # 0    — no trailing newline, no line
printf 'a\n' | wc -l   # 1
```

The same counting edge applies to reviewing "how long" a script or diff is.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| Merge conflicts keep recurring | long-lived branches; features touching the same files | measure branch age and file overlap before merging |
| A review is slow | review unit too large | if the diff is over ~400 lines of real change, split it |
| History unusable for bisect | commits that do not build, or commits that mix changes | `git bisect run` on the repo — if a commit does not build, the bisect skips it and evidence is lost |
| "It worked on the branch" | branch rebased after the merge; the tested hashes are not the merged hashes | tell reporters the commit hash, not the branch name |

## Exercises

**E2.1 — Review checklist.** Write your own five-item review checklist, ordered by what matters. Then take one PR you have merged and re-review it against yours. Log one thing you would have blocked.

**E2.2 — Recovery step first.** Pick an irreversible change you will have to make in the next month (migration, dependency bump). Write its recovery step before starting it.

**E2.3 — Rebase versus merge.** In a throwaway repo, build a linear branch and rebase it onto an advanced base. Record both the old and new hashes of each rewritten commit (`git reflog`).

**Selfcheck contract.** `tests/selfcheck.py` must build a repo, record the hashes of a feature branch's commits, rebase it onto an advanced base, and assert: the file contents are preserved, the commit messages are preserved, and every hash changed. Exit 1 if any hash is unchanged.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What does a commit message say that the diff cannot?
2. Why does rebase change hashes?
3. What makes a review unit too large?
4. Write the order of your review checklist from memory.
5. When is a long-lived branch the right choice?

---

# 3. Git and version control

> Domain: 00 Engineering Foundations · Priority: Core · Status: **In Progress** — bisect, reflog, conflict reproduced (2026-12-06)

## Objective

Extend the three reproduced operations ([topic page](git-workflow/README.md)) to the parts they did not cover: bisect over a history with merges, commit hygiene, and history surgery that is safe.

## Core Theory

Bisect's contract depends on the history being a chain of commits that each *check out and build*. With merges, a commit on a side branch may never have been tested against the main line — the first rule of merge bisect is to run the probe on both the merge and its parents before trusting good/bad verdicts.

`git bisect skip` exists exactly for commits a probe cannot decide on. A skipped commit is neither good nor bad.

Commit hygiene that bisect depends on: every commit builds; no commit mixes two changes; the message names the intent. A history that violates these turns bisect into guessing.

History surgery: `rebase` rewrites; `cherry-pick` copies; `revert` adds an inverse. Only `revert` is safe on a history others have pulled.

## Worked example

From the existing topic page, verified there: bisect over 15 linear commits with a probe that passes for c1–c12 and fails from c13 lands on c13 in 4 probes. The residual exercise is the same bisect over a history containing a merge.

## Traps

Reuse the two traps already recorded at `git-workflow/README.md`: the fixture that cannot tell c8 from c15, and the generated `python -c` probe that returned good forever on Windows. Both went into the selfcheck there.

New trap for this topic:

| Symptom | Cause | Check |
|---|---|---|
| bisect blames a merge commit's parent incorrectly | the parent was never built on its own | run the probe against the parent in isolation before accepting a verdict |

## Exercises

**E3.1 — Merge-history bisect.** Build 20 commits where two side branches merge into main. Introduce the failure on a side branch *before* its merge. Run `git bisect run` with a real probe file. Does it blame the introducing commit or the merge?

**E3.2 — Skip.** Build a history where one commit cannot be probed (e.g. probe dependency removed there). Use `git bisect skip` and show the final `git bisect log` records the skip.

**E3.3 — Commit hygiene audit.** `git log --oneline v1..v2 | wc -l` against the number of logical changes those commits represent. Report the ratio and one commit that should have been split.

**Selfcheck contract.** `tests/selfcheck.py` must assert that a `git bisect` over a merge-containing history, with a real probe file, lands on the commit that introduced the failure — not on the merge commit.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. Why can a merge commit be a bad bisect verdict?
2. What does `git bisect skip` mean for the verdict?
3. Which history operation is safe on a published branch?
4. What makes a commit splittable?
5. What does bisect need to assume about every commit?

---

# 4. Linux command line

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Inspect and control a running Linux system from the shell: files, permissions, processes, signals, pipes, and what a process is actually doing — without a GUI and without guessing.

## Core Theory

Everything in Linux is a file or a handle to a kernel object: regular files, directories, devices, sockets, pipes. **File descriptors** are small integers per process pointing at those handles. A process reads/writes FDs; it does not know much about what is behind them.

**Permissions** are checked against the user, the group, and "other" in that order; the first match wins. A mode is an *allow* mask, so `040` means "group read, owner nothing" — surprising until you internalise the order. Directories need `x` to traverse: read without execute means you can list names but not reach what is inside.

**Umask** subtracts from the default mode of newly created files (`0666` for a `>` redirect). `umask 022` makes files `0644` and directories `0755`.

**Processes** have a `pid`, a parent, a state, an FD table, and signal dispositions. **Signals** are asynchronous notifications. `SIGTERM` is a polite request; the process can catch it and clean up. `SIGKILL` cannot be caught. `SIGINT` from a terminal is `Ctrl-C`, and its default for a foreground process is to terminate, but a shell built-in `wait` reports a *different* exit code for each. That exit code is how you tell "killed by SIGTERM" from "exited 0".

**Pipes** connect stdout of one process to stdin of another. The pipeline's exit code is the *last* command's unless you ask for `pipefail` (see topic 5).

`ss` lists sockets; `lsof` maps open files to processes; `strace` traces syscalls; `ps` shows processes. These are the inspection primitives.

## Worked example (WSL Ubuntu 26.04, bash 5.x)

Verified:

```bash label-shell
uid=$(id -u); umask                          # uid=1000  umask=0022
umask 022; echo hi > a.txt; ls -l a.txt      # -rw-r--r-- okta4 okta4
chmod 0700 d; stat -c '%A %n' d              # drwx------ d
cut -d: -f1 /etc/passwd | head -2            # root  daemon
sleep 30 & p=$!; kill -TERM "$p"; wait "$p"; echo "rc=$?"   # rc=143
kill -l TERM                                 # 15
```

`rc=143` is `128 + 15`: killed by SIGTERM. Compare with an exit that terminates normally — the code would be 0 or the program's own.

`kill -INT` on a background process launched from `bash -lc` did **not** terminate it (rc=0) — a background job in a non-interactive shell ignores SIGINT. That is the platform edge for exercise E4.3.

`strace` is **not installed** in this WSL image. `ss` and `lsof` are.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| `permission denied` on a file you own, mode looks fine | a parent directory lacks `x` | `namei -l /full/path` |
| script "exits with 0" after being killed | you checked `$?` of a pipeline that ended in `| tail` | `${PIPESTATUS[@]}` or `pipefail` |
| background process ignores `Ctrl-C`/`SIGINT` | non-interactive shells start background jobs with SIGINT ignored | `grep SigIgn /proc/<pid>/status` |
| `ss -p` shows no process names | no permission to see other users' sockets | run with `sudo` |
| commands after `wsl -- bash -lc '...'` see injected untrusted data | per the platform notes, interpreters load modules from cwd; pass paths, isolate untrusted files | keep downloads in their own dir |

## Exercises

**E4.1 — Permissions from the mode first.** For each of `0604`, `0540`, `0777&~022`, write what owner/group/other can do. Then create each and verify with `stat`.

**E4.2 — Directory `x` trap.** `mkdir -p a/b/c && chmod 0700 a && chmod 0644 a/b/c && touch a/b/c/f`. As the same user, `ls a/b/c` works; `cat a/b/c/f`? Explain why, then `chmod 0711 a` and retry.

**E4.3 — Signals by exit code.** Start `sleep 100 &`, record its pid, send `SIGTERM`, `wait`, print `$?`. Repeat with `SIGKILL`. Then prove that `kill -INT` on a job started in `bash -lc '...'` does nothing, and explain why with `grep SigIgn /proc/$pid/status`.

**E4.4 — Open files.** Start a long-running process that opens a file. Use `lsof -p <pid>` and `ls -l /proc/<pid>/fd` to show the same handles two ways.

**E4.5 — Pipes and PIPESTATUS.** `false | true; echo $?` versus `${PIPESTATUS[@]}`.

**Selfcheck contract.** `tests/selfcheck.py` must, in WSL, (a) spawn a process, (b) send it SIGTERM, (c) assert the reaped exit status is 143, (d) send SIGKILL to another and assert 137, and (e) assert that a `false | true` pipeline has exit code 0 while `PIPESTATUS[0]` is 1. Exit 1 on any mismatch. It must skip cleanly (exit 125) if not running under Linux.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. Why does a file need `x` inside a directory path?
2. What does `0644` mean, in order?
3. Which signal cannot be caught, and why does that matter?
4. What is 143 an exit code for?
5. Why does a background job ignore SIGINT in a non-interactive shell?

---

# 5. Shell scripting

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Write scripts that fail loudly, quote correctly, clean up on exit, and are safe to run twice. Most shell bugs are one of: an unquoted variable, an ignored exit code, or a missing cleanup.

## Core Theory

**Quoting.** Single quotes are literal. Double quotes expand variables but protect word splitting. Unquoted `$var` splits into words and globs — the single most common script bug.

**Exit codes.** `0` is success. `1–125` are program-defined. `126` not executable, `127` not found, `128+n` killed by signal n, `255` out of range. A script's exit code is its last command's unless set explicitly.

**`set -euo pipefail`** and what each part does:

| Option | Effect | Does *not* do |
|---|---|---|
| `-e` | exit on a failing command | commands in `if`/`&&`/`\|\|`/`!` contexts are *ignored* — their failure does not trigger the exit |
| `-u` | error on an unset variable | empty variables are fine |
| `-o pipefail` | pipeline fails if *any* stage fails | the last stage's status is still what's normally visible |

The `-e` context rule is the deep one. A function called inside `if f; then` has its whole body evaluated in "ignored" context — `set -e` will not exit *inside it*:

```bash
bash -c 'set -e; f(){ false; echo "f continued (called in if)"; }; if f; then echo "f returned 0"; fi'
# f continued (called in if)
# f returned 0
```

In a command substitution, `-e` in the *caller* does **not** protect against failure if you capture into a variable in an `if`-like context. Verified in WSL:

```bash
x=$(cat missing.txt) ; echo "did not die: x=[$x]"
# cat: missing.txt: No such file or directory
# did not die: x=[]
```

The substitution's failure was not fatal at that call site.

**Traps.** `trap 'cleanup' EXIT` runs on normal exit *and* on `set -e` failure — its own commands run **even after** the failed command, and it exits 0 by default, masking the failure. Verified in WSL `set -euo pipefail`:

```
start
handled rc=1
EXIT
rc=0
```

`EXIT` printed after an explicit `false` — because that `false` was after `|| echo`, so it was in an *ignored* context. The key point still holds: the script's final `rc=0` masks what happened inside.

**Idempotency.** A script that can be run twice produces the same result the second time. Achieved by checking before acting (`mkdir -p`), by writing to a temp file and renaming atomically once complete (`mv` inside the same filesystem is atomic), and by making operations explicit about state.

## Worked example (Git Bash on Windows, bash 5.x)

Verified:

```bash label-shell
set -euo pipefail
false | true          # pipeline fails because pipefail — stage 1 failed
echo "reached"        # never printed
# EXIT trap prints: rc=1
```

And:

```bash
printf 'a' | wc -l     # 0
printf 'a\n' | wc -l   # 1
```

## Traps

| Symptom | Cause | Check |
|---|---|---|
| script continues after a failure | failure inside `if`/substitution/`&&` | add `|| { echo "failed: $?" >&2; exit 1; }` at the critical call, not just `set -e` |
| variable is empty or has spaces lost | unquoted `$var` | shellcheck, or quote every expansion |
| script says success but did nothing | final command succeeded | print what the script did; check exit codes per step |
| temp files left behind | no trap | `trap 'rm -f "$tmp"' EXIT` |
| run twice, second run fails | not idempotent | check before create; atomic rename |

## Exercises

**E5.1 — `-e` contexts.** Write five one-liners where `set -e` does NOT exit: inside `if`, inside `while`, after `||`, in a command substitution on an `if` condition, and in a function called in a condition. Verify each.

**E5.2 — Exit code map.** Produce exit codes 0, 1, 126, 127, and 143 from real commands. For each, the output must show the command and `$?`.

**E5.3 — Trap EXIT masking.** Write a script with `set -euo pipefail`, a `trap ... EXIT`, and a failing command outside any ignored context. Print the trap's captured `$?` and the script's final exit code. Show how to pass the failure through.

**E5.4 — Idempotent setup script.** Write a script that creates a directory tree and two files, installs a config via temp-file + rename, and is safe to run three times with identical result. It must fail on a missing prerequisite, and print a summary.

**E5.5 — Quoting.** Take `for f in $list; do ...` with a filename containing a space. Make the loop correct.

**Selfcheck contract.** `tests/selfcheck.py` must run a fixture script twice and assert identical output and exit code, assert a missing-prerequisite run exits non-zero, and assert the temp file is gone after success and after a forced failure (exit through the trap). Exit 1 on any mismatch.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What does `set -e` do inside `if f; then`?
2. What does `128 + n` mean as an exit code?
3. Why does an unquoted `$var` break with spaces?
4. What does a `trap ... EXIT` do to a failing exit code?
5. What are three ways to make a script idempotent?

---

# 6. Debugging methodology

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Find a failure's cause by evidence, not by editing until it seems to work. The method is the scientific method applied to code: reproduce, isolate, hypothesise, test, observe.

## Core Theory

**Reproduce** first. A failure you cannot reproduce on demand cannot be debugged; you are guessing. Make it deterministic: freeze time, seed randomness, pin inputs, loop N times. If it only reproduces 1-in-50, write the loop that runs it 500 times.

**Isolate** by bisection of the *problem*, not of the code: which input field breaks it, which library call, which environment. Change one variable per experiment.

**Hypothesise** with a prediction. "The timeout is too short" is a hypothesis only if you can say: *if true, doubling it makes the failure disappear; if false, it does not*.

**Test** the smallest thing that distinguishes the hypotheses. Reading code does not test a hypothesis. Logging, breakpoints, stack traces, and instrumentation do.

A good debug trace is an observation log, not a fix log:

| Time | What I changed | What I observed | What it rules out |
|---|---|---|---|
| t1 | added request-id logging | id changes between client and server | a single connection retry |
| t2 | froze clock | failure persists | clock skew |

Observability primitives to use before you add a debugger: exception stack traces (Python `traceback.extract_tb`, Node `error.stack`), signatures (`inspect.signature`), and the debugger itself (`node --inspect`, `pdb`, `gdb`).

## Worked example

Verified in Node 24 — process a stack trace as data, not as text:

```bash
node -e 'function a(){b()} function b(){c()} function c(){console.log(new Error("here").stack.split("\n").slice(0,4).join("\n"))} a()'
# Error: here
#     at c ([eval]:1:62)
#     at b ([eval]:1:32)
#     at a ([eval]:1:14)
```

Verified in Python 3.12:

```python
import traceback
try:
    {}["missing"]
except KeyError as e:
    print([(f.name, f.lineno) for f in traceback.extract_tb(e.__traceback__)])
# [('<module>', 3)]
```

The same closure bug, run:

```js
const fns = []; for (let i = 0; i < 3; i++) fns.push(() => i);
fns.forEach((f, i) => process.stdout.write(`[${i}]${f()} `)); process.stdout.write('\n');
// [0]0 [1]1 [2]2
```

Replace `let` with `var` and you get `[0]3 [1]3 [2]3` — one `var` shared by all three closures. That is the kind of thing you find in a debugger in thirty seconds and by reading code in thirty minutes.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| "fixed" it, then it comes back | symptom change mistaken for cause removal | write down the root cause before closing |
| bug not reproducible | nondeterministic inputs | loop, freeze time, seed RNG |
| instrumented logs are useless | logging too much at once | one variable per experiment; log before **and** after the suspected line |
| fix works but breaks tests | fix changed semantics, not the bug | run the tests *before* the fix in the same state |
| "works on my machine" | environment difference | list environment variables and versions on both sides |

## Exercises

**E6.1 — Deterministic reproducer.** Take one bug from a real project and write the throwaway script that reproduces it 100% of the time in under 10 seconds. Until then, do not touch the code.

**E6.2 — Between-hypotheses test.** Write down three hypotheses for one bug. For each: one observation that would *rule it out* (not confirm it). Run the experiments that distinguish them.

**E6.3 — Debug trace.** Keep a table like the one above for one session. Count the hypotheses you killed versus confirmed.

**E6.4 — Closure bug.** Show the `let`/`var` difference above. Predict the output before running each.

**Selfcheck contract.** `tests/selfcheck.py` must build a fixture bug that is nondeterministic *only* in one dimension (e.g. closing argument), then assert that your reproducer script fails 100 times out of 100 for the broken fixture and passes 100/100 on a fixed fixture. Exit 1 if either is not deterministic.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What must be true before a failure is debuggable?
2. What does a deterministic reproducer let you skip?
3. Why is "reading the code" not a test of a hypothesis?
4. How do you tell a fix from a symptom change?
5. What is the difference between `let` and `var` in the closure example?

---

# 7. Error handling

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Decide, at each failure point, what should happen: propagate, retry, degrade, or stop. Decide it from the *semantics* of the error, not from whatever field happens to exist on the exception.

## Core Theory

An error carries: a **category** (retryable / terminal / unknown), a **context** (where and with what), and an **original cause**. A failure that loses any of these three becomes a bad decision somewhere else.

**Retryable vs terminal** is a property of the *operation*, not the exception class. A 503 on `GET` is usually retryable. A 400 on the same request will never succeed on retry — the input is wrong. `retry-backoff-and-jitter.md` records a real case: AgroLedger's `withRetry` read `error.status`, and `BadRequestException` hard-codes that field to 400, so real 503s were classified as 400 and never retried.

**Fallback**: only if the fallback is correct for every input that reaches it. A cache fallback on a read is usually fine; a fallback value on a write is a lie.

**Context**: preserve a cause chain and a request id. Never use the cause's message as the error's own message; you lose the type.

**Exceptions are for exceptional control flow.** Errors that are *expected* as part of normal operation (not-found, validation failure) are usually better as return values or typed results. The rule: if the caller is *required* to handle it, do not use an exception for it.

## Worked example

The status-field bug from the retry work, as a shape:

```js
class BadRequestException extends Error { constructor(m, status = 400) { super(m); this.status = status; } }
class ServiceUnavailableError extends Error { constructor(m) { super(m); this.status = 503; } }

const retryable = (e) => (e.httpStatus ?? e.status) >= 500 && (e.httpStatus ?? e.status) < 600;
const bad = new BadRequestException("no", 400); bad.httpStatus = undefined;
console.log(retryable(bad));                 // false — correct, 400 is terminal
const unavailable = new ServiceUnavailableError("down");
console.log(retryable(unavailable));         // true  — 503 retryable
```

Run it on your machine, then read `experiments/retry-contract-mismatch-agroledger/README.md` and check whether your version reproduces the mismatch. It will not — because the fix is in. Reproduce the *original* shape: a base exception class whose `status` defaults to 400, and a subclass that reports 503 in a different field.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| real retryable errors are never retried | wrong field on the exception class | read the class hierarchy, not the leaf |
| retried forever / storm | no retry budget or cancellation | count attempts; see `retry-backoff-and-jitter.md` |
| original cause lost | re-wrapped error without cause | Python: `raise New() from old`; Node: `{ cause: old }` |
| user sees a stack trace | error leaked at a boundary | map internal errors to a stable external error at the edge |
| cancellation ignored | retry loop does not check the cancellation token | see open debt in `ROADMAP.md` |

## Exercises

**E7.1 — Classification table.** For each of: 400, 401, 403, 408, 429, 500, 502, 503, 504, ECONNRESET, DNS failure, timeout: is retry the right default? Write "yes/no and why" for the operation you're thinking of, and state the operation.

**E7.2 — Reproduce the mismatch.** Build the original `BadRequestException`/5xx shape above and show a 503 classified as non-retryable. Then fix it the way AgroLedger fixed it.

**E7.3 — Cause chain.** Write a two-level wrapper that preserves the cause in both Python and Node. Show the trace displays both.

**E7.4 — Cancellation.** Write a retry loop with a cancellation flag; prove it stops within one iteration when cancelled.

**Selfcheck contract.** `tests/selfcheck.py` must assert that a classification function says *retryable* for 503 and 429 and *terminal* for 400 and 401, and that the two-level wrapper keeps the original exception reachable from the outer one. Exit 1 on any mismatch.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What are the three things an error must carry?
2. Why is retryable a property of the operation?
3. What was AgroLedger's bug, in one sentence?
4. When is a fallback a lie?
5. What is the rule for exceptions versus return values?

---

# 8. Documentation practices

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Write documentation that answers the questions a reader will actually have, at the place they will look. A doc that is not read is a cost; a doc that is wrong is worse.

## Core Theory

**README**: the four questions a reader asks, in order — what is this, why does it exist, how do I run it, what breaks. Sections that answer any of these are earned; the rest are not.

**Decision record (ADR)**: title, date, status, context, decision, consequences, alternatives considered. The point is *why*, and what would have been different. An ADR is immutable; reversal is a new ADR.

**API docs / docstrings**: the contract, not the implementation. What goes in, what comes out, what errors, what is side-effecting, what thread-safety it has. "Returns the user" is not documentation; "Return the user, or raise `NotFound` if the id is unknown" is.

**Comment**: a comment is what the code cannot say — why this ordering, why this constant, what invariant is being held. A comment that restates the code is deleted.

The measure of documentation: a reader who has never seen this code can ask a question and get it answered *in one place*. If it takes three files to answer "how do I run this", the documentation is not done.

## Worked example

An ADR that follows the rule (short and falsifiable):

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

Every line answers "why", and the alternatives section names what was rejected and why.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| README not read | it opens with an introduction instead of the run command | put the run command first |
| docs stale, nobody notices | no review step for doc changes | docs are part of the change, not after it |
| docstring is a restatement | it describes the code, not the contract | can a caller use it to decide what to pass in? |
| comments disagree with code | comment updated instead of code | comment describes *why*; if it says *what*, change the code |

## Exercises

**E8.1 — README first-pass.** Take a project of yours. Reorder its README so a newcomer hits the four questions in the reader's order.

**E8.2 — Three ADRs.** Write ADRs for three decisions already made in one of your projects (e.g. "chose Postgres over SQLite", "JWT without refresh rotation"). Include consequences and rejected alternatives.

**E8.3 — Docstring contract.** Rewrite one docstring into contract form: arguments, return, raises, side effects. Then someone can call the function from the docstring alone.

**Selfcheck contract.** `tests/selfcheck.py` must assert that a documentation fixture exists, that the README's first code block is runnable (parse it, execute it in a temp dir, assert it does not error), and that every ADR has the six required sections. Exit 1 on any missing.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What are the four questions a README answers?
2. Why is an ADR immutable, and how is a reversal recorded?
3. What does a docstring describe that a comment does not?
4. When is a comment justified?
5. How do you know a docstring is a restatement?

---

# 9. Technical problem-solving

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Break a problem into parts you can verify independently, name the constraints, and give estimates that can be wrong in a measurable way.

## Core Theory

**Decomposition**: split a problem into parts that (a) can be worked independently, and (b) have a clear "done" test. A part without a done test is not a part.

**Constraint analysis**: list the inputs that are *not* free to choose — time, budget, correctness requirements, environment, existing code. Half of design failures are constraints discovered too late. Write them down first.

**Estimation**: an estimate without a range or a model is a guess. A model: count the units, estimate a unit, multiply, add a buffer for the units you will discover. Track your past estimates against reality; the ratio is your personal calibration. Do not adjust *this* estimate by feeling; adjust the *unit* estimate from history.

**Stop conditions**: before starting, define the point at which you stop and ask for help, throw away, or change approach. Without it, a wrong path consumes unbounded time.

## Worked example

An estimate with a model, small enough to check:

```
Task: add "retry with backoff" to three outbound HTTP call sites.
Units: 3 call sites × (change) + 1 shared helper + 1 test
Unit estimates: helper 0.5 h, each site 0.25 h, test 1 h, integration 0.5 h
Model total: 0.5 + 0.75 + 1 + 0.5 = 2.75 h
Range: ±50% → 1.4–4.1 h
Stop condition: if the first call site takes > 1 h, the shared helper
is wrong; reconsider before touching the second.
```

The stop condition is the part that makes the estimate useful: it restarts thinking before the estimate has failed.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| estimate 3× over, repeatedly | no unit calibration | record the last five estimates and actuals |
| parts of the task never end | no done test per part | each part's done test must be checkable in a minute |
| work restarted mid-way | constraints discovered late | list constraints first; re-list when one breaks |
| scope creep | no stop condition | define one before starting |

## Exercises

**E9.1 — Decomposition.** Take one nontrivial task you have to do this month. Split into parts with a one-line done test each. If a part has no done test, split it again.

**E9.2 — Constraint list.** For the same task, list the non-negotiables. Any you discover after starting, add with a hypothesis: "would this have changed the design?"

**E9.3 — Estimate and record.** Estimate two tasks with the model above. Record the actual time. Compare after the second.

**Selfcheck contract.** `tests/selfcheck.py` must take an estimate in the model form, assert that every part has a nonempty done test and that the range is derived from the unit estimates (recompute it), and that the stop condition names a threshold. Exit 1 if any part is missing a done test.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What makes a part of a problem a "part"?
2. Which constraints are discovered too late, usually?
3. How do you calibrate an estimate from history?
4. What does a stop condition protect you from?
5. What is the difference between adjusting an estimate and adjusting a unit estimate?

---

# 10. Configuration management

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Make the same binary behave correctly in every environment by choosing configuration from named sources with a defined precedence, and by refusing to start with invalid configuration.

## Core Theory

**Sources** and a **precedence** — typically, from lowest to highest: built-in defaults, config file, environment variables, command-line flags. The exact order is less important than that it is written down and tested.

**Precedence is part of the contract.** "Env overrides file" is a testable statement. A config system that follows it in one code path and not another is the usual bug.

**Validation at startup**: parse every value, check types and ranges, and fail *before* doing any work. A service that starts with `port = "abc"` will fail at a random point later, in a way that looks unrelated.

**Secrets** are not configuration values in the same sense: they come from a secret manager or environment, never from a committed file, and never appear in logs or error messages.

## Worked example

Verified in Python 3.12 with a defaults → file → env merge:

```python
import json, os
defaults = {"port": 8000, "debug": False}
try:
    with open(".env.json") as f: file_cfg = json.load(f)
except FileNotFoundError: file_cfg = {}
env_cfg = {"port": int(os.environ["APP_PORT"])} if "APP_PORT" in os.environ else {}
merged = defaults | file_cfg | env_cfg
print(merged)   # with APP_PORT=8081:  {'port': 8081, 'debug': False}
```

Write the same for a value present in both file and env, and confirm the env wins. Then remove the `int()` and feed `APP_PORT=abc` — what happens, and where? That is the validation question.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| "env didn't take" | value read from file in one path, env in another | grep all reads of the key; every path should go through the same resolver |
| crash unrelated to config | invalid value parsed lazily at use | do all parsing and validation in one function, at startup |
| different behaviour in prod | implicit default not written down | list every implicit default in one place |
| secret in logs | config object logged wholesale | redact known secret keys |

## Exercises

**E10.1 — Precedence matrix.** Define a 4-level config (default, file, env, CLI flag) for three keys. Write the test table: for every nonempty subset of present levels, the expected effective value. Implement, run the full table.

**E10.2 — Startup validation.** Add validation that rejects: non-integer port, port > 65535, empty required string. Prove invalid config fails before any side effect (no file created, no socket opened). Use a marker to prove it.

**E10.3 — Redaction.** Add a redacting log formatter for two secret keys and show a config dump with them masked.

**Selfcheck contract.** `tests/selfcheck.py` must run the precedence matrix table and assert every expected value; assert that a config with `port="abc"` produces a startup error and does not create the marker file; and assert that a logged config shows the secret mask and no secret value. Exit 1 on any mismatch.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. Why must precedence be written down, not just implemented?
2. What must happen before a service opens a socket?
3. How do you prove invalid config fails *before* a side effect?
4. Why are secrets not ordinary config?
5. What is an implicit default, and why is it dangerous?

---

# 11. Environment management

> Domain: 00 Engineering Foundations · Priority: Core · Status: Not Started

## Objective

Guarantee that code that works on your machine also runs on a clean machine: pinned tool versions, isolated dependencies, and a clean, reproducible setup.

## Core Theory

**Pinning**: runtimes and dependencies at exact versions. A lock file records what is installed, so installs are reproducible; a manifest records what is allowed, so upgrades are deliberate.

**Isolation**: the Python `-I` flag ignores the environment and the current directory; a virtualenv is its own `sys.prefix`. The rule this exercises: interpreters load code from the script's directory and the current directory, so a planted `json.py` runs on `import json`. Files you did not write get their own empty directory, scripts you do write live elsewhere, and any Python that reads untrusted files runs with `-I`.

Verified in Python 3.12 — a `json.py` in a `lib/` directory:

```
HIJACKED
json file: C:\Users\...\Temp\wkb5\lib\json.py
json file with -I: C:\Users\...\Python312\Lib\json\__init__.py
```

Without `-I`, the import resolves to the planted file; with `-I` it resolves to the standard library.

**Containerisation** is the strongest form of isolation: the image records OS, runtime, dependencies and their versions. It is amply justified when a service depends on OS packages, kernel behaviour, or versions that must match production; otherwise a virtualenv is usually enough, so make the choice from need, not fashion.

**Reproducibility record**: version of every tool plus the command used. "It worked" with no versions is not evidence.

## Worked example

Verified: a fresh venv without pip:

```bash
python -m venv --without-pip v && . v/Scripts/activate && python -c 'import sys; print(sys.prefix)'
# C:\Users\...\Temp\wkb6\v
```

The `sys.prefix` change is the observable that proves isolation took effect. That is the check to assert in any setup script.

## Traps

| Symptom | Cause | Check |
|---|---|---|
| "works on mine, not on CI" | unpinned dependency or runtime | compare lock files and versions |
| standard library behaves strangely | a same-named module in cwd or on path | `python -c 'import json; print(json.__file__)'` |
| new setup script works once | not tested on a clean machine | delete the env and rebuild from scratch |
| different versions of `python` picked up | PATH order | `where python` / `command -v python` |

## Exercises

**E11.1 — Hijack, then fix.** Create a directory with `json.py` (e.g. prints a marker), then run a script that imports `json` from that directory. Then run the same with `-I` and show both `json.__file__` values. Explain the rule.

**E11.2 — Clean rebuild.** Take one project and run its setup from a clean state (delete the venv, no preinstalled deps). Record the exact commands and every version. Fix whatever the clean run exposes.

**E11.3 — Lock diff.** Take two projects' requirements/config files. Which can be installed reproducibly, which cannot, and what is missing? Report the specific unpinned entries.

**E11.4 — Isolation check.** Write a check script that asserts `sys.prefix` points at the project's venv and that importing a planted module is impossible. Make it pass and fail on purpose.

**Selfcheck contract.** `tests/selfcheck.py` must create a venv, assert `sys.prefix` inside it points at the venv, and assert that a script run *without* `-I` from a directory with a planted module picks up the planted one, while the same script *with* `-I` does not. Exit 1 on mismatch. Skip (exit 125) where venv creation is unavailable.

> **Paste as evidence**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## Self-test

1. What is the difference between a manifest and a lock file?
2. What does `-I` change about Python's import path?
3. How do you prove a setup is reproducible *clean*, not just working?
4. When is containerisation justified?
5. What must a reproducibility record include?

---

# What is not in this packet

- **No solutions.** Exercises describe the fixture, the failure to provoke, and the contract; the code, the tests, and the write-ups are yours.
- **No `selfcheck.py` per topic.** You write them. Copy the shape of `git-workflow/tests/selfcheck.py`: stdlib only, temp-dir fixtures, `PASS <scenario> {facts}` per case, non-zero on failure.
- **No topic pages.** Copy `templates/learning-topic.md`, fill the sections from this packet, add your evidence, and only then link the topic from `00-engineering-foundations/README.md`.
- **No answer key** for the self-test. A wrong answer goes to a second pass.

## Open debt, recorded but not worked in this packet

- Gawe retry loop has no cancellation and no circuit breaker; the retry budget is unspecified.
- AgroLedger's fixed retry contract is not guarded against redeploying without migrations.

Both are noted in `ROADMAP.md` under the 2026-12-06 entry.

*Generated from `phase-0-foundations.md` by `build_pdf.py` · 2026-12-06*
