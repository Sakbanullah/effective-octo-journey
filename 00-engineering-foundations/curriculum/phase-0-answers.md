# Phase 0 — Answer key

> Part of [Phase 0 curriculum](README.md). Solutions to the independent exercises in each topic document.
> **Read after attempting, not before.** Each entry gives: the approach, the expected output where there is one, two common wrong answers and *why* each is wrong, and what the exercise teaches.
> Self-assessment (section K) questions are **not** answered here by design; they are discussed with the author so the answer is theirs.

Answers to guided examples (F and H sections) are in the topic documents themselves, show the verified output.

---

## T1 — Software engineering fundamentals

### E1.1 Requirement trace
**Approach.** Three requirements in the form *input, boundary, output, scope*, each with the test that would prove it.

Model answer shape (login rate limit):
1. "Five failed logins for one account within 15 minutes make the next attempt return 429." Test: five wrong passwords, sixth request, assert 429.
2. "A successful login resets the counter for that account." Test: four failures, successful login, four more failures, assert no 429 yet.
3. "The counter is per account, not per IP." Test: four failures from IP A, one from IP B to a *different* account, then one failure from IP B to the first account, assert the first account is now at five and returns 429.
**Wrong answers and why.** *"The login should be secure"* — no observable output, no test possible; that is the wish, not the requirement. *"The system locks the account after five failures"* — locks for how long, checked against what, reset by what? Every clause you leave out is a clause the implementation is free to get wrong.
**Teaches.** The number of interpretations a requirement excludes is its strength.

### E1.2 Coupling audit
**Approach.** Find `save(user, skip_validation=True)`-style flags; list call sites; propose two named functions (`save_validated`, `save_unvalidated`) with the flag removed.
**Wrong answers.** *"Keep the flag, just document it"* — documentation does not stop the next caller adding a third meaning to the same boolean. *"Remove validation from the function entirely"* — that is not a boundary change; it moves the risk to the caller with no record.
**Teaches.** Control coupling in the caller's vocabulary, and the shape of data coupling as the replacement.

### E1.3 Change-set measurement
**Approach.** `git log --name-only --format='' <range> | sort | uniq -c | sort -rn | head` (verified: an empty format suppresses the commit header, the file list remains).
**Expected output.** A frequency table: file names with how often each changed in the range.
**Wrong answers.** *"The top file is the most important module"* — frequency is a signal for "changes together", not for "important". *"Use one commit"* — one change tells you which files moved together once; the measurement is over a range.
**Teaches.** Real modules are defined by change, not by directory layout.

---

## T2 — Development workflow

### E2.1 Review checklist
**Approach.** Five items, ordered: (1) does it do the requirement, (2) can it fail, (3) does it fit existing patterns, (4) is anything untested, (5) is anything unexplained. Re-review one merged PR and log one block.
**Wrong answers.** *A checklist of style items* (formatting, naming) — style is automatable; the order matters because a change that does the wrong thing is not worth polishing. *More than five items* — the value is that it is short enough to use every time.
**Teaches.** A review is a judgement against requirements, ranked by risk.

### E2.2 Recovery step first
**Approach.** For a migration: the down-migration **and** a pre-migration backup with a restore that was actually tested. Verification: run the down path on a copy. For a dependency bump: the previous version pinned in the lock, verified in the same commit.
**Wrong answers.** *"We can redeploy the previous build"* — only if the schema did not change; after a migration the old build may not run on the new schema. *"The tool has a down migration"* — unless you ran it, you have a hope, not a recovery step.
**Teaches.** Reversibility is designed, not assumed.

### E2.3 Rebase versus merge
**Approach.** Record SHAs, rebase onto an advanced base, compare. Verified output from the curriculum run: every hash changes; messages preserved; `git merge-base --is-ancestor main HEAD` true afterwards; `git merge --ff-only feature` from `main` succeeds because the branch is linear.
**Wrong answers.** *"The files are the same, so the commits are the same"* — a commit's identity includes its parent, so the same content on a new base is a different commit. *"Rebase is always better"* — on a published branch it rewrites what others already have.
**Teaches.** Hash identity and the safety rule for published history.

---

## T3 — Git and version control

### E3.1 Merge-history bisect
**Approach.** Build side branches, introduce the defect on a side commit before the merge, tag a known-good commit before the fork, and `git bisect run` with a real probe file. Verified (WSL): bisect names the introducing side commit (subject `side: add broken upper.py`), not the merge commit.
**Wrong answers.** *"Bisect reports the merge, so bisect is broken"* — check what the probe said at the side commit first; a malformed probe passes everywhere and bisect then names the tip. *"Use `git bisect good/bad` by hand around the merge only"* — the verdict contract is per commit; the automation exists to apply it in graph order.
**Teaches.** Bisect's output is only as honest as the probe.

### E3.2 Skip
**Approach.** One commit where the probe cannot run (the dependency it needs was removed there); `git bisect run` returns 125 from the probe for that commit, which marks it skip; `git bisect log` records it.
**Wrong answers.** *Skip the commit above and below too* — skipping is for undecidable commits, not for avoiding work; an over-skipped range gives no culprit. *Exit 1 to make it bad* — that lies to the algorithm and shifts the blame.
**Teaches.** 125 is a third answer, not a failure.

### E3.3 Commit hygiene audit
**Approach.** Count commits (`| wc -l`) against logical changes; name one commit that mixes two intents, and say how to split it.
**Wrong answers.** *"Low count = bad"* — one commit may legitimately be one change. *"Every file worth of change should be a commit"* — a commit is a change with an intent, not a file.
**Teaches.** Bisect and review depend on one-intent commits.

---

## T4 — Linux command line

### E4.1 Permissions from the mode first
**Approach.** Write `ugo` order from the octal: `0604` = owner `rw`, group `---`, other `r`. `0540` = owner `r-x`, group `r--`, other `---`. `0777&~022` = `0755` = owner `rwx`, group `r-x`, other `r-x`. Then verify with `stat` (verified output: `604 -rw----r--`, `540 -r-xr-----`, `644 -rw-r--r--`, `777 -rwxrwxrwx`).
**Wrong answers.** *Reading the digits left-to-right as three independent "levels"* — right; the trap is reading them as `other, group, owner`. *"`0777 & ~022` is `0755` so everyone can write"* — no: `0755` leaves `w` only for the owner.
**Teaches.** The numeric form is a summary of three identities, in that order.

### E4.2 Directory `x` trap
**Approach.** From a clean directory (verified): creating a file inside a `0644` directory fails (`Permission denied`); `ls` of the directory works (it needs `r` on it and `x` on the path); `cat` of the file fails until `x` is restored on the directory.
**Wrong answers.** *"A file you own is always readable by you"* — the path blocks it first. *"`ls` failing on a `x`-less directory"* — listing needs `r`, traversal needs `x`; they are different bits and the exercise tests that difference.
**Teaches.** Directories: `r` lists, `w` creates and deletes names, `x` traverses; the first missing bit on the path decides.

### E4.3 Signals by exit code
**Approach.** `sleep 100 &` then `kill -TERM` → `wait` → 143; `kill -KILL` → 137. `bash -lc` background job: `$!` may be empty (verified on this machine!), so use `pgrep` or an interactive shell; `grep SigIgn /proc/<pid>/status` shows SIGINT ignored for a job in a non-interactive shell.
**Wrong answers.** *Expecting 1 for "killed"* — 1 is the program's own failure code, 143 is "killed by 15"; 137 is "killed by 9". *"`kill -INT` works the same everywhere"* — job control dispositions differ between interactive and non-interactive shells.
**Teaches.** Exit status encodes *how* a process ended, and the environment changes the answer.

### E4.4 Open files
**Approach.** Start a process that opens a file; compare `lsof -p <pid>` with `ls -l /proc/<pid>/fd`. Verified variant: `exec 9<data.txt` in the current shell, then `ls -l /proc/$$/fd/9`.
**Wrong answers.** *"`lsof` needs root"* — the owner can see its own files. *"`/proc` is for the kernel only"* — it is the userspace view of the kernel's process table.
**Teaches.** FDs are the real handles; names are just paths that pointed at them once.

### E4.5 Pipes and PIPESTATUS
**Approach.** `false | true; echo $?` → `0`; `false | true; echo ${PIPESTATUS[@]}` → `1 0`. Verified.
**Wrong answers.** *"A pipeline fails if any stage fails"* — only with `pipefail` or by reading `PIPESTATUS`. *"`PIPESTATUS` survives the next command"* — it is overwritten by every command, so capture it in the same line.
**Teaches.** The default pipeline status hides the first stages.

---

## T5 — Shell scripting

### E5.1 `-e` contexts
**Approach.** Five places where `set -e` does not exit: condition of `if`, condition of `while`, after `||`, a command substitution used as an `if` condition, a function called from a condition (verified: `false` inside `f` does not exit; `echo` returns 0).
**Wrong answers.** *"`set -e` exits on any non-zero"* — the context list is the rule. *"Wrap in a function to be safe"* — the function is disarmed when called from a condition.
**Teaches.** `-e` is not a global "stop on error"; it is a rule with exceptions that callers trigger.

### E5.2 Exit code map
**Approach.** 0 (`true`), 1 (`false`), 126 (execute a directory: `bash -c 'exec /tmp'`), 127 (`/nonexistent`), 143 (`kill -TERM $$`). Verified in WSL.
**Wrong answers.** *"126 = not found"* — 127 is not found; 126 is found but not executable. *"143 = a program error code"* — it is `128 + 15`, produced by the shell.
**Teaches.** The shell owns a few codes; the program owns the rest.

### E5.3 Trap EXIT masking
**Approach.** Without `||`, a bare `false` under `-e` triggers the trap, which exits with the last command's status: `trap 'echo cleanup'` → exit 1; `trap 'echo cleanup; exit 0'` → exit 0 (masked); `trap 's=$?; echo cleanup; exit $s'` → exit 1 (passed through). Verified.
**Wrong answers.** *"The trap always masks the failure"* — verified: a handler ending in `echo` leaves 1. *"`$?` inside the handler is the failed command's status"* — it may be the handler's own status; capture it first.
**Teaches.** Exit status is a decision made by the last executed command, and a trap is a command.

### E5.4 Idempotent setup script
**Approach.** `${1:?usage}`, `mkdir -p`, temp file + `mv`, `trap 'rm -f "$tmp"' EXIT`. Verified: two runs → identical output; `app.conf` has one line; no argument → usage message, exit 1.
**Wrong answers.** *`>>` instead of `>` for the config* — a second run appends a duplicate. *A fixed temp name* — two concurrent runs collide; `mktemp` does not.
**Teaches.** Idempotency by checking, atomic publish, cleanup on every path.

### E5.5 Quoting
**Approach.** `while IFS= read -r f; do ... done < list`, or an array: `mapfile -t files < list; for f in "${files[@]}"; do ...`. Verified behaviour: unquoted `$name` produced `[Ada]` and `[Lovelace]`; quoted produced one argument.
**Wrong answers.** *`for f in $(cat list)`* — splits on whitespace and globs; file names with spaces break. *`"${files[*]}"`* — joins into one argument.
**Teaches.** Expansion splitting happens unless quoted.

---

## T6 — Debugging methodology

### E6.1 Deterministic reproducer
**Approach.** Throwaway script, loop it, remove nondeterminism (seed RNG, fix clock, single thread, stub service) until 100% in under 10 s. Before that, do not edit the project.
**Wrong answers.** *"It failed three times in a row on my machine, so it is reproducible"* — three runs is not a reproduction; a loop is. *Editing the project "just to add a log"* — that changes what is being observed.
**Teaches.** Reproducibility is a property of the reproducer, not of the bug.

### E6.2 Between-hypotheses test
**Approach.** Three hypotheses; for each, an observation that would *rule it out*; run the experiments that separate them.
**Wrong answers.** Three hypotheses tested the same way (three logs) — they cannot be separated. *An observation that would "confirm"* — confirmation is easy to interpret loosely; ruling out is decisive.
**Teaches.** Design experiments by what they can eliminate.

### E6.3 Debug trace
**Approach.** Table of time / change / observation / what it rules out; count killed vs confirmed.
**Wrong answers.** *A list of fixes tried* — that is a fix log; it does not say what each step proved. *Zero kills in a long session* — the hypotheses were too broad to be refuted.
**Teaches.** Progress is measured in eliminated hypotheses.

### E6.4 Closure bug
**Approach.** Predict `[0]0 [1]1 [2]2` for `let` and `[0]3 [1]3 [2]3` for `var`, then run.
**Wrong answers.** *"`var` behaves like `let` in newer engines"* — it does not. *"The arrow function captures the value"* — it captures the binding; the binding for `var` is one per function.
**Teaches.** Scope of bindings versus scope of values.

---

## T7 — Error handling

### E7.1 Classification table
**Approach.** For an idempotent `GET`: 400 terminal, 401 terminal (until re-authenticated), 403 terminal, 408 retry, 429 retry-after-delay, 500 mostly terminal until diagnosed, 502 retry, 503 retry, 504 retry, ECONNRESET retry, DNS failure retry (bounded), timeout retry for GET, not for a non-idempotent write.
**Wrong answers.** *"All 5xx retry"* — a 500 caused by bad input retries forever. *"429 is terminal"* — it is the canonical retry-with-delay.
**Teaches.** Status gives a prior; the operation and idempotency override it.

### E7.2 Reproduce the mismatch
**Approach.** Parent exception with `status = 400`; subclass carrying `httpStatus = 503`; old classifier reading `status` says `false`; new classifier reading `httpStatus ?? status` says `true`. Verified: `old: false new: true`; explains AgroLedger `abd602b`.
**Wrong answers.** *"The bug is that 503 is the wrong code"* — the code was right; the classification read the wrong field. *"Fix by changing the parent's default to 503"* — that makes every request error a retryable server error.
**Teaches.** Read the class hierarchy before trusting a field.

### E7.3 Cause chain
**Approach.** Node `new Error(msg, { cause: e })`; Python `raise New() from e`; show both in the trace. Verified: `save failed <- disk full`; `['RuntimeError', 'KeyError'] | cause is original: True`.
**Wrong answers.** *Concatenating the message* — you keep the text and lose the type and the stack. *`raise New(e)` in Python* — a weak reference kept in `__context__` but not printed as a direct cause the same way as `from e`.
**Teaches.** The chain is data; preserve it at the boundary.

### E7.4 Cancellation
**Approach.** Check a cancellation token at the top of each iteration; abort between attempts. Verified: `cancelled before attempt 3 | attempts: 2`.
**Wrong answers.** *Check only before the first attempt* — a run that is mid-retry never sees the cancel. *Kill the process* — not a cancellation, and loses the state the cancel was meant to flush.
**Teaches.** Cancellation must be checked by the loop; a token nobody reads cancels nothing.

---

## T8 — Documentation practices

### E8.1 README first-pass
**Approach.** Reorder to: what it is; run command; behaviour; what breaks; dev notes. Deliverable: the reordered README.
**Wrong answers.** *Adding a table of contents* — structure is not the problem; order is. *A long introduction before the run command* — the reader cannot use history.
**Teaches.** The reader's order is not the author's order.

### E8.2 Three ADRs
**Approach.** Each with context, decision, consequences, alternatives. Reversal is a new ADR.
**Wrong answers.** *A changelog entry* — records what, not why. *An ADR without alternatives* — a decision with no rejected options is a preference.
**Teaches.** The reason and the rejected alternative are the value.

### E8.3 Docstring contract
**Approach.** Arguments and constraints, return, raises, side effects, thread-safety where relevant.
**Wrong answers.** *A restatement of the function name* — the caller learns nothing about failure. *The implementation steps* — the contract is what the caller can rely on, not how it is done.
**Teaches.** A docstring is a promise; a comment is a note.

---

## T9 — Technical problem-solving

### E9.1 Decomposition
**Approach.** Parts with a one-minute done test each; split any part without one.
**Wrong answers.** *Parts named by phase* ("design", "build", "test") — a phase has no done test you can check in a minute. *One part per file* — a part is a unit of verification, not a file.
**Teaches.** "Done" must be checkable by someone else.

### E9.2 Constraint list
**Approach.** Non-negotiables listed before design; later discoveries recorded with "would it have changed the design?".
**Wrong answers.** *Constraints listed after* — the design is already made. *Wishes listed as constraints* ("should be fast") — a constraint binds; a wish is an objective.
**Teaches.** Late constraints are the expensive kind.

### E9.3 Estimate and record
**Approach.** Unit counts × unit estimates + stated buffer; range from the units; record actuals; calibrate the *unit* estimate, not this estimate.
**Wrong answers.** *A buffer from feeling* — cannot be checked or improved. *Adjusting the total to match last time's overrun* — the unit estimate is the thing that carries the history.
**Teaches.** Estimates are models with errors you can measure.

---

## T10 — Configuration management

### E10.1 Precedence matrix
**Approach.** Fifteen combinations of four sources, each expected value = the strongest present. Verified variant: `{'port': 8000, 'debug': True}` without env; `{'port': 8081, 'debug': True}` with `APP_PORT`.
**Wrong answers.** *Testing only "env overrides file"* — the other twelve combinations hide the bug. *Assuming map merging* — a shallow merge replaces the whole map unless the contract says key-by-key.
**Teaches.** The matrix is the contract.

### E10.2 Startup validation
**Approach.** Parse and range-check before any side effect; prove with a marker file written only *after* validation. Verified: valid → marker exists; `PORT=abc` → `ValueError`, no marker; `PORT=70000` → `ValueError: port out of range: 70000`.
**Wrong answers.** *Validating at first use* — the failure moves to an unrelated line. *Writing the marker before validating* — the proof is worthless (verified: marker created on the invalid run in the wrong order).
**Teaches.** Validation is a point in startup time, not a habit.

### E10.3 Redaction
**Approach.** Deny-list of secret key names, replace values; never log the raw config.
**Wrong answers.** *A regex on the whole log line* — misses secrets without known key names, redacts other things. *Whitelist of safe keys* — new keys default to leaking.
**Teaches.** Redaction is a safety net; the rule is not to log the object.

---

## T11 — Environment management

### E11.1 Hijack, then fix
**Approach.** Planted `json.py` printed `HIJACKED` and was imported; with `-I` the import resolved to the standard library. Verified on Python 3.12 (Windows) and 3.14 (WSL): `json file with -I: /usr/lib/python3.14/json/__init__.py`.
**Wrong answers.** *"`-I` is only for security tools"* — it is for any Python that reads files you did not write. *"A venv prevents the hijack"* — a venv protects packages, not the script's directory on `sys.path`.
**Teaches.** Import resolution order is attack surface.

### E11.2 Clean rebuild
**Approach.** Delete the environment, rebuild from commands only, record every version.
**Wrong answers.** *Rebuilding without deleting* — you have built on top of your machine. *Recording versions after* — the record must describe what was used.
**Teaches.** Reproducible means from nothing.

### E11.3 Lock diff
**Approach.** Classify each project: manifest only (not reproducible), lock only (not upgradable deliberately), both. List unpinned entries.
**Wrong answers.** *"requirements.txt is a lock"* — only if pinned with `==` (preferably with hashes). *"package-lock.json is a manifest"* — it is the lock; `package.json` is the manifest.
**Teaches.** The two files answer different questions.

### E11.4 Isolation check
**Approach.** `sys.prefix` inside the venv; planted module importable without `-I` and not with it; pass and fail on purpose. Skip 125 where venv is unavailable.
**Wrong answers.** *Checking `VIRTUAL_ENV`* — an environment variable, not what the interpreter actually used. *A check that always passes* — make it fail on purpose to prove it checks anything.
**Teaches.** A check you have not seen fail is a decoration.

---

*Answer key v1 · written 2026-12-06 after the topic documents were frozen. Companion to [README.md](README.md).*
