# 5. Shell scripting

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 5](../study-packets/phase-0-foundations.md#5-shell-scripting). Original theory, traps, exercises and verified output preserved; reordered and explained.
> Shell: Git Bash on Windows (bash 5.x) and WSL Ubuntu 26.04. Every output below was produced on 2026-12-06 in the stated shell.

---

## A. Learning objectives

After this topic you can:

1. Explain what a script is and what the shell does with it, line by line.
2. Explain exit codes, including `126`, `127` and `128 + n`, and why a script's code is its last command's.
3. Quote expansions correctly and explain why one unquoted variable can change the meaning of a whole script.
4. Read `set -euo pipefail` as three separate decisions, and say exactly when `-e` does *not* fire and why.
5. Write a cleanup with `trap` and explain how it can mask a failure.
6. Write a script that is safe to run twice (idempotent) and prove it.

## B. Prerequisites

- [Topic 4 — Linux command line](topic-04-linux-command-line.md): processes, FDs `0/1/2`, signals, exit status of a killed process, and the pipeline.
- You should be able to run `bash --version` and say why it matters (bash's features differ from `sh`/`dash`).

Check your two shells give the same behaviour for the basics:

```bash
bash -c 'echo $BASH_VERSION; echo hi | test -n "$(/bin/cat)" && echo ok'
```

Expected (Git Bash, verified 2026-12-06): prints a bash version and `ok`. If your script starts with `#!/bin/sh` on Debian/Ubuntu, it is `dash`, which lacks arrays and `pipefail` — that is why the scripts below say `#!/usr/bin/env bash`.

## C. Fundamentals

**What a script is.** A script is a text file of commands, one per line, that a shell reads and carries out. It is not compiled; there is no separate binary. Line one, `#!/usr/bin/env bash`, is the **shebang** — a comment to the shell, but an instruction to the kernel: "run this file using `bash` from `PATH`". Without it, `./script` may run under whatever shell your environment picks.

**What "running a command" means.** The shell's job per line: expand words (`$var`, globs, arithmetic), decide whether the word names a built-in (`cd`, `echo`), a function, or an external program, start it (external programs only), wait for its **exit status**, and move on. That is the entire loop.

**Why exit status matters.** Every program tells its parent whether it succeeded, as a number from 0 to 255. `0` means success; anything else is a failure code whose meaning the program defines. Without checking it, a script is a list of "attempts" with no idea which succeeded — the single most common reason a script reports success after doing nothing.

**What happens if you ignore quoting.** The shell splits unquoted expansions on whitespace and expands globs (`*`). A variable holding a filename with a space becomes two words; an empty variable becomes *zero* arguments. So `rm $f` with `f=""` becomes `rm` with no arguments — and `rm` prints a usage error — while `rm -rf $dir/` with `dir` unset, before `set -u` existed, became `rm -rf /`. The same syntax, different blast radius.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Script | a recipe card the shell reads aloud | the shell cannot remember line 2 while running line 1 unless written to do so |
| Exit status | a delivery receipt: 0 = delivered, other = the delivery's failure code | the code is chosen by the sender, not the courier |
| `set -e` | a tripwire on the floor after every step | tripwires in a branch, test, or `if` are deliberately not armed |
| `trap ... EXIT` | a "finally" block you install once | it can call `exit 0` and erase the failure that triggered it |
| `pipefail` | listening to every stage of an assembly line, not only the last | it still cannot tell you *why* a stage failed, only its status |
| Idempotency | pressing the elevator button twice | pressing it a hundred times may still be wrong if the button opens a door |

## E. Technical deep dive

**Quoting, precisely.**

| Form | `$var` expanded? | Word splitting? | Globs expanded? | Use when |
|---|---|---|---|---|
| `'text'` | no | no | no | literal text, code that must reach a program unchanged |
| `"text $var"` | yes | no | no | almost always — any expansion |
| `text $var` | yes | **yes** | **yes** | never for data; only in `(( ))` or word-list contexts you control |

**Exit codes.**

| Code | Meaning | Made by |
|---|---|---|
| `0` | success | any program |
| `1`–`125` | program-defined | the program |
| `126` | found but not executable | the shell (a directory, or missing `x`) |
| `127` | command not found | the shell |
| `128 + n` | killed by signal `n` | the shell, from `wait` |
| `255` | out of range / some programs' generic error | the program or the shell |

A script's exit code is the status of its **last executed command** unless the script calls `exit`. `set -e` changes which command is last executed.

**`set -euo pipefail`, three decisions.**

- `set -e` — exit when a command fails. But "fails" means *a command returns non-zero and it is not in an ignored context*. The ignored contexts are: the condition of `if`, `while`, `until`; any command joined with `&&` or `||` except the last; any command prefixed with `!`; and **everything inside a function that is called from one of those contexts**. That last clause is the deep rule: calling `f` inside `if f; then` disarms `-e` for the entire body of `f`.
- `set -u` — reading an unset variable is an error. `${var:-default}` is the explicit way to supply a default.
- `set -o pipefail` — a pipeline's status is the first non-zero status of any stage (reading left to right), not only the last. `PIPESTATUS` (topic 4) remains available but is reset by every new command, so capture it immediately.

**Command substitutions and `-e`.** `x=$(cmd)` is a command run in a subshell whose stdout is captured. If `cmd` fails, the substitution's status is non-zero, but in `x=$(...)` as a standalone statement under `set -e`, bash exits; in an ignored context (an `if` condition, a function called from one), it does not. This is why a script with `set -e` can still continue after a failed capture — verified in v1 and below.

**Traps.** `trap 'handler' EXIT` runs the handler when the shell exits for any reason. By default the handler's own last command's status becomes the shell's exit status — so a cleanup ending in `echo` turns a failure into `0`. The fix is to capture `$?` at the top of the handler and `exit "$saved"` at the end.

**Idempotency.** Achieved by:
1. checking before creating (`mkdir -p`, `test -f || ...`);
2. writing to a temp file then renaming atomically (`mv` within the same filesystem);
3. keeping a marker of completed work, or making every step naturally convergent.

## F. Worked examples (guided)

### F1. The shell's loop, step by step (L1, guided)

**Goal:** watch the shell expand, split, start, and check a command.

```bash
name="Ada Lovelace"
echo "Hello $name"          # quoted: one word, spaces preserved
echo Hello $name            # unquoted: splits into words, echo rejoins with single spaces
printf '[%s]\n' $name       # unquoted: two arguments in, two lines out
printf '[%s]\n' "$name"     # quoted: one argument in, one line out
set -- $name; echo "words=$#"   # $# = number of positional parameters
```

Expected (verified, WSL + Git Bash):

```text
Hello Ada Lovelace
Hello Ada Lovelace
[Ada]
[Lovelace]
[Ada Lovelace]
words=2
```

Why: `echo` joins its arguments with a single space, so the unquoted and quoted lines *look* identical — a trap for readers. `printf` with a format that consumes one argument per line exposes the difference: the unquoted version received **two** arguments (`words=2`). In a loop that reads a file list, the unquoted form opens a file named `Ada` that does not exist.

Variations: `set -f` disables globbing; `IFS=$'\n'` changes the split separator; with `name="*"`, `echo $name` expands the glob into the current directory's names while `echo "$name"` prints `*`.

### F2. Exit codes, including the shell's own 126 and 127 (L1 → L2)

```bash
bash -c 'true'; echo "true: $?"
bash -c 'false'; echo "false: $?"
bash -c '/nonexistent'; echo "missing: $?"
bash -c 'exec /tmp'; echo "directory: $?"
bash -c 'kill -TERM $$'; echo "signal: $?"
```

Expected (verified, WSL):

```text
true: 0
false: 1
bash: line 1: /nonexistent: No such file or directory
missing: 127
bash: line 1: /tmp: Is a directory
directory: 126
Terminated
signal: 143
```

The `bash: ...` and `Terminated` lines are diagnostics on stderr; they explain the code that follows. `Terminated` is printed by the *outer* bash when it reports a job killed by a signal.

Why: `true` and `false` are built-ins returning 0 and 1. An unknown path yields `127`; an existing but non-executable target yields `126`. `$$` inside `bash -c` is the *new* shell's PID; `kill -TERM $$` kills that shell, and its parent reports `128 + 15 = 143`. The pattern to remember: `127` is "I could not find it", `126` is "found it, could not run it" — different causes, same "nothing ran".

Variations: `(exit 255)` and check `$?` in the parent; `bash -c 'command_that_does_not_exist'` prints `command not found` on stderr *and* exits 127.

### F3. `set -e` and its ignored contexts (L2 — the deepest example)

Everything here is verified; the surprise is the point.

```bash
bash -c 'set -e; false; echo "after false: unreachable"'
bash -c 'set -e; if false; then echo no; fi; echo "after if: still alive"'
bash -c 'set -e; false | true; echo "after pipeline (no pipefail): still alive"'
bash -c 'set -e; set -o pipefail; false | true; echo "after pipeline (pipefail): unreachable"'
bash -c 'set -e; f(){ false; echo "inside f: still alive"; }; if f; then echo "f returned 0"; fi'
```

Expected (verified; `rc1`/`rc4` are the exit statuses echoed by the caller):

```text
(no output)
rc1=1
after if: still alive
after pipeline (no pipefail): still alive
(no output)
rc4=1
inside f: still alive
f returned 0
```

Why line by line:
1. A bare failing command under `-e` exits before the next line. Nothing printed, status 1.
2. `false` is the `if` condition — ignored context. The script continues.
3. Without `pipefail`, the pipeline's status is the last stage's (`true` → 0). `false`'s failure is invisible.
4. With `pipefail`, the pipeline is a failing command at a normal position → exit.
5. **The one nobody expects.** `f` is called as the `if` condition, so bash evaluates the *whole function body* in ignored context. `false` inside `f` does not exit; execution continues to `echo`, which returns 0, so the function "succeeds" and the `if` takes the true branch. Writing a function that relies on `set -e` to abort **does not work** when the function is used in a condition.

Variations: `f || true` (same disarming); `x=$(false)` alone under `-e` exits, but `if x=$(false); then :; fi` does not; `{ false; } && echo` disarms the group's last command only — test which disappears.

### F4. Command substitution and traps masking failure (L2 → L3)

Verified. The v1 findings are kept word for word in meaning:

```bash
#!/usr/bin/env bash
set -euo pipefail
x=$(cat missing.txt)
echo "never"
```

Expected (verified, WSL):

```text
cat: missing.txt: No such file or directory
```

The script exits with status 1 at the `x=$(...)` line; `never` is not printed. A command substitution as a standalone statement *is* protected by `-e`. The v1 finding is about the ignored context: `bash -c 'set -euo pipefail; if x=$(cat missing.txt); then :; fi; echo "did not die: x=[$x]"'` prints:

```text
cat: missing.txt: No such file or directory
did not die: x=[]
```

The same failure, in an `if` condition, does not stop the script.

Now the `trap` masking, from v1's `set -euo pipefail` run (WSL):

```bash
#!/usr/bin/env bash
set -euo pipefail
trap 'echo "EXIT rc=$?" >&2' EXIT
false || echo "handled rc=$?"
```

Run as `bash script.sh; echo "script status=$?"` (verified, WSL):

```text
handled rc=1
EXIT rc=0
script status=0
```

Why: the last command executed is the trap's `echo`, so the shell exits 0. The failure was "handled" by `||`, and the trap then erased even the record. To pass the failure through, capture `$?` at the first line of the handler and exit with it:

```bash
set -euo pipefail
trap 's=$?; rm -f "$tmp"; exit $s' EXIT
```

However, on the `false || echo` line above, `||` itself already made the failure "handled", so the script legitimately exits 0. The masking that matters is the case with **no** `||`. Three traps run on a script whose last command is a bare `false`, verified in WSL:

```bash
#!/usr/bin/env bash
set -euo pipefail
trap 'echo cleanup' EXIT          # version A
false
exit 0
```

| Handler | Output | Status |
|---|---|---|
| `trap 'echo cleanup' EXIT` | `cleanup` | **1** |
| `trap 'echo cleanup; exit 0' EXIT` | `cleanup` | **0** (masked) |
| `trap 's=$?; echo cleanup; exit $s' EXIT` | `cleanup` | **1** (passed through) |

So the masking is not automatic. What happens is more specific, and worse in a different place: **the handler's `$?` is not necessarily the failing status** — it reports the status of the handler *itself* when it runs, which is why the handler must capture `$?` on its first line (`s=$?`) before doing anything. `set -u` catches the error if a handler refers to an unset variable: `trap "s=$?; ..."` with double quotes expands `$?` when the trap is *defined* and again later, which produced `s: unbound variable` in a verified run. Single quotes are the rule for trap bodies.

### F5. A small idempotent script (L2, guided)

Start from this, predict its output before running it, then run it twice.

```bash
#!/usr/bin/env bash            # use bash from PATH, not /bin/sh
set -euo pipefail              # fail on error, on unset vars, and in any pipeline stage

target="${1:?usage: setup.sh DIRECTORY}"   # ${1:?...} prints the message to stderr and exits 1 if no argument
tmp=$(mktemp)                  # a unique temporal file; never fixed names in /tmp
trap 'rm -f "$tmp"' EXIT       # cleanup on every exit path

mkdir -p "$target/sub"         # mkdir -p: safe when it exists (idempotent)
printf 'key=value\n' > "$tmp"  # build the content completely before publishing it
mv "$tmp" "$target/sub/app.conf"   # rename is atomic within a filesystem
printf 'ready: %s\n' "$target/sub/app.conf"
```

Expected (verified, WSL): first run `ready: out/sub/app.conf`, second run the same, `run1=0`, `run2=0`, `app.conf` has 1 line, and with no argument `setup.sh: line 3: 1: usage: setup.sh DIRECTORY` and `noarg=1`.

Why each guard: no `target` → `${1:?}` exits with a message and status, before anything is created. `mkdir -p` runs twice without error. The temp-then-rename means a reader never sees a half-written config. The trap removes the temp file even when `mv` fails.

Variations: run with `bash -x setup.sh` to trace; run with `TMPDIR` unset to see what breaks; remove `-p` from `mkdir` and the second run fails — the observable difference between idempotent and "works once".

## G. Real-world engineering applications

**Gawe — verified.** `D:\gawe\backend\src\gawe\llm\backoff.py:1-14` is documented as "pure functions over numbers and headers; no clock, no I/O, no sleeping. The caller (`LLMClient`) owns the sleep". This is the design reason its retry timing can be tested deterministically. The shell-level equivalent: put deciding in a function, doing in the caller, and test the decider. Verified by reading the module (read-only, commit `247b380`, branch `main`).

**AgroLedger — verified.** `D:\agroledger\backend\src\ai\ai.service.ts:99-120` uses fixed `delays = [2000, 4000]` and only retries `status === 503`; every other failure is thrown on the first attempt. The script equivalent of "check the condition, act only when it is true" is F5's `${1:?}` guard: decide before acting, and exit with a specific status when the decision is "no". Verified by reading the source (read-only, commit `abd602b`, branch `master`).

**Restart loops and exit codes — hypothetical.** A service manager restarts a program that exits non-zero. A script that ends with a trap whose `echo` returns 0 is seen as a clean exit and is not restarted; the failure is hidden. This is exactly F4's masking, experienced daily by anyone who writes a naive `trap`, but not taken from a project in this repository.

## H. Guided practice

**T5-P1: predict, then run.**

Write a script named `predict.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
echo "start"
if grep -q NOMATCH /etc/passwd; then echo "found"; else echo "not found"; fi
echo "after if"
ls /definitely/not/here || echo "ls failed but handled"
echo "end"
```

1. Predict every line of output and the final status before running.
2. Run `bash predict.sh; echo "status=$?"`. Compare.
3. Delete the `|| echo ...` line. Predict again, then run. Explain the difference using E's table.
4. Now wrap the whole `if` condition as `if ! grep ...` and predict which branch runs.

Expected (verified, WSL): step 1 prints `start`, `not found`, `after if`, the `ls: cannot access ...` diagnostic, `ls failed but handled`, `end`, and `status=0`. Step 3: removing the `|| echo` line — **and it is `ls`, not `grep`, that must fail** — stops the script at the `ls` line, status 2 (ls's "no such file" code). If you instead expect a failure at `grep -q`, look again: `grep` returning 1 is the *condition* of `if`, an ignored context, so it never stops the script. Step 4: rewriting as `if ! grep -q NOMATCH /etc/passwd; then echo "found-not"; else echo "not found-inv"; fi` prints `found-not` (verified) — `grep` exits 1 on no match, `!` inverts it to success, so the first branch runs. That inversion is a real source of bugs in `set -e` scripts.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E5.5 — Quoting.** Take `for f in $list; do ...` with a filename containing a space. Make the loop correct.

### Intermediate (L2)
- **E5.2 — Exit code map.** Produce exit codes 0, 1, 126, 127, and 143 from real commands. For each, the output must show the command and `$?`.
- **E5.3 — Trap EXIT masking.** Write a script with `set -euo pipefail`, a `trap ... EXIT`, and a failing command outside any ignored context. Print the trap's captured `$?` and the script's final exit code. Show how to pass the failure through.

### Advanced (L3)
- **E5.1 — `-e` contexts.** Write five one-liners where `set -e` does NOT exit: inside `if`, inside `while`, after `||`, in a command substitution on an `if` condition, and in a function called in a condition. Verify each.
- **E5.4 — Idempotent setup script.** Write a script that creates a directory tree and two files, installs a config via temp-file + rename, and is safe to run three times with identical result. It must fail on a missing prerequisite, and print a summary.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must run a fixture script twice and assert identical output and exit code, assert a missing-prerequisite run exits non-zero, and assert the temp file is gone after success and after a forced failure (exit through the trap). Exit 1 on any mismatch.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t5). Read it only after attempting.

## K. Self-assessment

1. What does `set -e` do inside `if f; then`?
2. What does `128 + n` mean as an exit code?
3. Why does an unquoted `$var` break with spaces?
4. What does a `trap ... EXIT` do to a failing exit code?
5. What are three ways to make a script idempotent?
6. **Scenario.** A backup script exits 0 every night but the backup directory is empty. Name three lines of output you would add first and what each would prove.
7. **Scenario.** `set -euo pipefail` is on, `count=$(grep -c ERROR app.log)` is run, and the script stops when there are no errors. Why, and what do you change?

## L. Definition of done

- [ ] You have produced exit codes 0, 1, 126, 127 and 143 from real commands, with the command shown for each.
- [ ] You can demonstrate five contexts where `set -e` does not fire, including a function called in an `if`.
- [ ] You have a quoting example where unquoted and quoted output *look* the same and another where they differ, and can explain both.
- [ ] You have a script where `trap ... EXIT` masks a failure, plus the corrected version that passes the status through.
- [ ] Your idempotent setup script runs three times with identical output, and deletes its temp file on both success and failure.
- [ ] A `tests/selfcheck.py` exists for this topic and passes on your machine.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §5](../study-packets/phase-0-foundations.md#5-shell-scripting).
- `help set`, `help trap`, `help wait` inside bash; `man bash` § "SHELL BUILTIN COMMANDS" (offline).

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, quoting/exit-code/`set -e`/trap/idempotency theory verbatim in meaning, 5-row traps table, E5.1–E5.5, selfcheck contract, 5 self-test questions.*
