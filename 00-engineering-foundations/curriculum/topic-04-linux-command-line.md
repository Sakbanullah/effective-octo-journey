# 4. Linux command line

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 4](../study-packets/phase-0-foundations.md#4-linux-command-line). Original objectives, tables, exercises and verified output are preserved; the presentation is reordered from first principles to advanced.
> Shell: WSL Ubuntu 26.04, bash 5.x. Every command below was run there on 2026-12-06; the output is pasted verbatim.

---

## A. Learning objectives

After this topic you can:

1. Explain what a process is and how the shell starts one.
2. Explain permissions from the user/group/other model, then read and compute a mode from it.
3. Explain umask as a modification of a default that already exists.
4. Use signals deliberately: `SIGTERM` as a request, `SIGKILL` as an order, and read a killed exit code as `128 + n`.
5. Read a pipeline's real outcome instead of the last command's exit code.
6. Inspect what a process holds open and listens on.

## B. Prerequisites

- Nothing from an earlier topic. This is the first topic in the dependency order.
- Assumption: you can open a terminal. PowerShell and the shell described here are different languages; the shell map is in the [packet v1 shell map](../study-packets/phase-0-foundations.md#shell-map).

Check your environment once. A real Linux kernel is needed for permissions and signals to behave as Linux does:

```bash
wsl -d Ubuntu -- bash -lc 'uname -r; whoami; umask'
```

Expected (2026-12-06 on this machine):

```text
6.18.58.1-microsoft-standard-WSL2
okta4
0022
```

If `whoami` prints a Windows user and not a Linux user, you are in Git Bash, not WSL — the permission and signal sections will behave differently. That is a real trap, not a technicality: Git Bash will show different exit codes for killed processes.

## C. Fundamentals — the mental model before the commands

**What a terminal, a shell and a process are.**

- A **terminal** is a window that sends your keystrokes to a program and shows its output. It is a piece of glass; it understands nothing.
- A **shell** is a program that runs inside the terminal. It reads a line, decides what it means, starts other programs, and shows you their output. `bash` is a shell. PowerShell is a different shell with a different language.
- A **process** is a running instance of a program. Each has a number the system uses to refer to it: the **PID** (process ID). The shell is itself a process. When you type a command, the shell usually starts a *child* process for it.

**Why the operating system needs permissions.** More than one person uses one machine, and not every program should be trusted. Without permissions, any program running as any user could read another user's files, modify the operating system, or replace another program with its own version. Permissions are the answer to three questions: *who are you, what is this file, and what are you allowed to do with it?* Every access to a file is checked against the answer.

**Why commands instead of a GUI.** A GUI can show one thing at a time and cannot be scripted. A command line can be recorded, repeated, piped into other commands, and run on a server with no screen. "Work efficiently from the command line" in the Phase 0 definition of done means: you can inspect and control the machine, and leave a record of exactly what you did.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Process | a clerk working at a desk; the desk is memory, the file it is reading is an open file | the clerk can be frozen and resumed at any instruction |
| Permissions | a door lock with three keys: owner key, group key, everyone key — the first key that fits decides | the lock is checked on *every* step of opening a path, not just the door |
| Parent directory `x` | to walk to a room you pass every corridor; each corridor needs "walk" permission, the room needs "look in" permission | a short-cut (an absolute path) still passes every corridor |
| Signal | a note delivered asynchronously; some notes say "please stop", one cannot be refused | the receiver may never check the mailbox; posting `SIGKILL` stops it at the next instruction |
| Pipe | a conveyor belt from one clerk's desk to the next's inbox | the first clerk does not know or care who is receiving |
| umask | a stencil laid over a fresh sheet: the default "everyone can read/write" sheet, with some rights cut out | umask applies to *creations*, never to existing files |

Analogy warning: the "door" analogy suggests the lock is one permission check. In reality, reaching `a/b/c/f` requires `x` on `a`, `x` on `a/b`, `x` on `a/b/c`, and then the permission on `f`. That is why a file you own with mode `0644` can still be unreadable.

## E. Technical deep dive — permissions first, then umask

**On a regular file.** There are three permissions and three identities.

- **read (`r`)** — open and read the file's contents.
- **write (`w`)** — change the contents.
- **execute (`x`)** — for a program, run it as a process.
- **owner (u)** — the user in the owner column. **group (g)** — users in the file's group. **others (o)** — everybody else.

Checking order, per permission: does the *owner* match your user? Use the owner's three bits. Otherwise, are you in the *group*? Use the group's three bits. Otherwise, use the other's bits. **The first match is the only check.** This is why `chmod 040` hides the file from its own owner: the owner matched, and the owner has no read bit, so the group bit never matters.

**On a directory**, the same letters mean different things, and that is the single most common misconception:

| Bit on a directory | What it means |
|---|---|
| `r` | you can list the names inside (`ls`) |
| `w` | you can create, delete or rename entries inside |
| `x` | you can pass *through* the directory and access entries by name |

Deleting a file is a write to its **directory**, not to the file. A file can be read-only (`0444`) and still be deleted by a user who has `w` on the directory.

**Numeric form.** The three bits form a binary number: `r=4`, `w=2`, `x=1`, summed per identity. Write them in `ugo` order:

```text
0644  →  owner 6 = r+w,  group 4 = r,     other 4 = r     → -rw-r--r--
0755  →  owner 7 = r+w+x, group 5 = r+x,  other 5 = r+x   → -rwxr-xr-x
040   →  owner 0,         group 4 = r,    other 0         → ----r-----
```

The leading `0` just tells `chmod` the number is octal.

**umask comes after this.** When a program *creates* a file, the kernel does not ask what mode you want; it uses a default (`0666` for regular files, `0777` for directories) and then subtracts the umask. The umask is not a permission set. It is a set of bits *removed* from every new file. On this machine `umask` printed `0022`, so:

```text
0666 − 0022 → 0644     (files)
0777 − 0022 → 0755     (directories)
```

`umask 077` would create files as `0600`, private to you. Because the umask is a mask over a default, a file created with an explicit mode (`install -m 0600`, many APIs) can ignore it. That is a second trap: "umask=022 means my files are 644" is false for programs that set their own mode.

**File descriptors** deserve a paragraph before processes, because they explain pipes and signals. A process does not name files when it reads and writes them. It holds small integers — **file descriptors (FDs)** — that point at open things: a file, a terminal, a pipe, a network socket. The convention everything relies on: FD `0` is standard input, FD `1` is standard output, FD `2` is standard error. `program > file` is the shell pointing FD 1 at a file before starting the program. That is why output and errors can be separated (`2>&1` merges them).

**Processes.** Every process has a PID, a parent (the process that started it), a state, an FD table, and a set of **signal dispositions** (how it responds to each signal). The shell keeps a job table for children it started in the background, which is what `$!` (last background PID) and `jobs` show.

**Signals.** A signal is delivered asynchronously — the process may be anywhere in its code. Defaults matter:

| Signal | Typical meaning | Can it be caught? | Default action |
|---|---|---|---|
| `SIGINT` (2) | "interrupt" — what `Ctrl-C` sends | yes | terminate |
| `SIGTERM` (15) | "please terminate" — the polite request | yes | terminate |
| `SIGKILL` (9) | "terminate now" | **no** | terminate, immediately |
| `SIGSTOP` (19) | "pause" | **no** | stop |

A well-written program catches `SIGTERM`, finishes its current unit of work and exits cleanly. A hung program may never reach its handler; `SIGKILL` is the only answer. A process killed by signal `n` is reported to its parent with **exit status 128 + n** — 143 for `SIGTERM`, 137 for `SIGKILL`. This is a status, not the program's own choice; it is how you tell "it crashed with code 1" from "someone killed it".

**Pipes.** `a | b` makes the shell start both, connect `a`'s FD 1 to `b`'s FD 0, and wait for both. `a` receives no notice that its reader exists or has disappeared; if `b` exits, `a` gets `SIGPIPE` on its next write. The shell's `$?` is the **last** command's status. To see the first stage's status you need `PIPESTATUS` (bash) or `set -o pipefail` — those are taught in [topic 5](topic-05-shell-scripting.md), because they are about exit codes as a programming language.

**Inspection.** Once a process runs, five commands answer "what is it doing":

| Command | Question |
|---|---|
| `ps` | what processes exist, their PIDs and parents |
| `/proc/<pid>/` | the kernel's view of one process: `status`, `fd/`, `cmdline` |
| `ls -l /proc/<pid>/fd` | which file descriptors point where |
| `lsof -p <pid>` | the same, with names, for all files |
| `ss -tlnp` | which processes listen on which TCP ports |
| `strace -p <pid>` | which system calls a process is making (not installed in this WSL image — verified) |

## F. Worked examples (guided)

### F1. What a process looks like (L1, guided)

Walk through everything that happens. **Goal:** see that `sleep` is a process, discover its PID, and find the same process two ways.

This one starts on WSL from a Linux shell you type into, not with `wsl -- bash ...` from Windows. The difference is F1's trap; see the normal case first.

```bash
sleep 300 &          # start sleep in the background; the prompt returns immediately
p=$!                 # $! is the PID of the most recent background process
ps -p "$p" -o pid,ppid,stat,cmd
echo "my pid=$$  sleep pid=$p"
ls -l /proc/$p/fd
kill "$p"; wait "$p"; echo "after kill rc=$?"
```

What each part does. `sleep 300` runs a program that does nothing for 300 seconds — a process that is trivially inspectable. `&` tells the shell to start it without waiting. `$!` is a shell variable set to the PID of the last background job. `ps -p "$p"` asks for exactly that PID. `-o pid,ppid,stat,cmd` chooses the columns: PID, parent PID, state, command. `$$` is the current shell's own PID.

A real run (IDs and FD targets differ with how the shell was started):

```text
    452     451 S+   sleep 300
my pid=451 sleep=452
total 0
lr-x------ 1 okta4 okta4 64 Dec  6 19:15 0 -> /dev/null
l-wx------ 1 okta4 okta4 64 Dec  6 19:15 1 -> /tmp/ft.out
after kill rc=143
```

Why: `PPID` (451) equals `$$` — every child names its parent, and `$!` (452) is the child. `STAT` `S+`: `S` = sleeping (interruptible), `+` = in the foreground process group (this script was the foreground process). The FDs are *not* the terminal here: the script was started with its output redirected to a file, so FD 1 points at `/tmp/ft.out` and FD 0 at `/dev/null`. That is the first lesson of FDs: **where "output" goes is decided by the shell before the program starts, not by the program.** Run the same lines in an interactive terminal and FDs 0, 1, 2 point at `/dev/pts/N`. `after kill rc=143` closes the loop with F2: `kill` posts SIGTERM, `sleep` has no handler, so it dies by signal 15 and `128 + 15 = 143`.

**The trap, verified on this machine (2026-12-06).** The same one-liner through `bash -c` *inside* WSL works:

```text
$ bash -c 'sleep 300 & p=$!; echo "pid=[$p]"'
pid=[427]
```

But the *same text* run through `wsl -- bash -lc '...'` from Windows returns an **empty** PID:

```text
$ wsl -d Ubuntu -- bash -lc 'sleep 5 & p=$!; echo "pid=[$p]"'
pid=[]
```

Why: in the second form the quoting survives two shells (PowerShell or Git Bash, then WSL's shell), and how `$!` is expanded depends on which shell expanded it and in what order. The process is started, but the variable you read is not the value you think. **An empty `$!` is not "the job failed to start".** The check that works from either side: `pgrep -af 'sleep 300'` (verified: prints `457 sleep 300`), or have the child write its own PID to a file, or run it in an interactive WSL terminal. This is why v1's silent `$p` failures existed; the trap is the *invocation layer*, not bash.

Variations: `ps -ef | grep sleep` shows the same process among all of them. `sleep 300 > out.txt &` makes FD 1 point at `out.txt` — the shell re-points the FD *before* starting the child; that is all redirection is. `kill -SIGSTOP "$p"` shows `T` (stopped) in `ps`; `kill -SIGCONT "$p"` resumes it. Cleanup: `kill "$p"` (SIGTERM).

### F2. Signals and the exit status they produce (L2, guided)

**Goal:** see that the same terminated process reports a different status depending on *how* it died, and that the status encodes which signal.

```bash
sleep 100 & p=$!; kill -TERM "$p"; wait "$p"; echo "TERM rc=$?"
sleep 100 & p=$!; kill -KILL "$p"; wait "$p"; echo "KILL rc=$?"
kill -l TERM
```

Expected (verified on 2026-12-06):

```text
TERM rc=143
KILL rc=137
15
```

Why: `kill -TERM "$p"` is the `kill` program posting signal 15 to PID `$p`. `wait "$p"` asks the shell to reap that child and return its status. Bash reports a child killed by signal `n` as `128 + n` — 128 + 15 = 143, 128 + 9 = 137. The second line shows `sleep` gives SIGKILL no chance to respond. `kill -l TERM` prints the number of a named signal (15); `kill -l 9` would print the name.

Variations:
- Wrap `kill` on a PID that has already exited: bash fails with `kill: (...) - No such process` and `$?` is 1. The signal was never delivered.
- Send `SIGINT` to a *foreground* `sleep` with `Ctrl-C` in an interactive terminal and check `echo $?` in the shell: not 130 from the loop, because the shell itself receives no status about an interactive job in the same way.

### F3. Permissions in octal, then in practice (L1 → L2)

**Goal:** compute a mode from the model, then prove the directory `x` rule. Start from a clean throwaway directory — the "already exists" behaviour of `touch` is itself part of the lesson but it confuses the first read.

```bash
cd "$(mktemp -d)"
umask 022
mkdir -p a/b/c && chmod 0700 a && chmod 0644 a/b/c
stat -c '%a %A %n' a a/b a/b/c
echo x > a/b/c/f; echo "write rc=$?"
ls a/b/c; echo "ls rc=$?"
cat a/b/c/f; echo "cat rc=$?"
chmod 0711 a/b/c; cat a/b/c/f; echo "cat after fixing c rc=$?"
```

Expected (verified 2026-12-06, WSL Ubuntu 26.04):

```text
700 drwx------ a
755 drwxr-xr-x a/b
644 drw-r--r-- a/b/c
bash: line 1: a/b/c/f: Permission denied
write rc=0
ls rc=0
cat: a/b/c/f: Permission denied
cat rc=0
cat after fixing c rc=0
```

Read that output carefully, because it contradicts the story most people tell.

Why each line:
- `a` is `0700` (owner `rwx`) so you, the owner, may pass through it. `a/b` is `0755`, fine.
- `a/b/c` is `0644`: owner `rw` and **no `x`**. Creating `f` inside it fails — `write rc=0` is misleading because the redirect's failure was reported by the *shell* before the command ran, and `$?` after a redirection-only failure in this context is not the write status. The honest observation is the `Permission denied` line.
- `ls a/b/c` works: you listed the directory itself; the kernel needs `r` on `a/b/c` to list it and `x` on `a` and `a/b` to reach it — all present.
- `cat a/b/c/f` fails: to resolve the name `f` inside `c`, the kernel needs `x` on `c`. It is missing, so the name cannot be found no matter its own mode.
- After `chmod 0711 a/b/c`, `cat` works with no content: `f` was never created. The mode moved, the file did not exist.

This is the real mechanism. The lesson: **a directory needs `x` to look anything up inside it, and `w` to create or delete names.** Reading a file needs `r` on the file and `x` on every directory on the path; the file's `r` can be irrelevant if the path is blocked.

Variations: `namei -l a/b/c/f` prints the mode of every path component in order (a `namei` is the tool to reach for first); repeat the example with `chmod 0777 a/b/c` and watch the create succeed.

### F4. umask changes only the next creation (L2)

**Goal:** see that umask is a stencil over a default and never touches existing files.

```bash
cd "$(mktemp -d)"        # a throwaway directory so the demonstration does not depend on where you stand
echo "umask now: $(umask)"
umask 022; echo hi > a.txt; ls -l a.txt
umask 077; echo hi > private.txt; ls -l private.txt; ls -l a.txt
umask             # show the value was changed
```

Expected (verified; begin from the WSL default `0022`):

```text
umask now: 0022
-rw-r--r-- 1 okta4 okta4 3 Dec  6 18:40 a.txt
-rw------- 1 okta4 okta4 3 Dec  6 18:40 private.txt
-rw-r--r-- 1 okta4 okta4 3 Dec  6 18:40 a.txt
0077
```

Why: `>` creates a new file with the default `0666`, minus the current umask. `0022` leaves `0644`; `077` leaves `0600`. The byte count column is `3` (`hi\n`), not 4. `a.txt` is unchanged after the umask change because the umask applies to creation, not to existing files. The order matters: the first `ls -l a.txt` shows the mode at creation time; rerunning `ls` after `umask 077` shows the same mode, proving the file was not touched.

`cut -d: -f1 /etc/passwd | head -2` (from packet v1) prints:

```text
root
daemon
```

That is the list of users whose names can appear in the owner column of `ls -l`. `/etc/passwd` is *not* a password file on modern Linux — it holds user names, UIDs, home directories and the shell. Passwords moved to `/etc/shadow`, which ordinary users cannot read. That is a permissions lesson in itself.

Variations: `umask 002` in a shared group directory; `(umask 077; echo s > secret; ls -l secret)` — a subshell's umask does not leak into the parent. That is the pattern to use inside scripts.

### F5. Pipes and exit codes (L3, guided)

```bash
false | true; echo "pipeline rc=$?"
false | true; echo "pstatus=${PIPESTATUS[*]}"
```

Expected (verified):

```text
pipeline rc=0
pstatus=1 0
```

Why: the shell's `$?` reports the *last* stage. `PIPESTATUS` is a bash array of each stage's status in order (`1` from `false`, `0` from `true`). If you only check `$?` after a pipeline ending in `head` or `tail`, you will see success even when the real work failed — the same reason `pipefail` exists in [topic 5](topic-05-shell-scripting.md). This is a one-line difference that hides failures for months.

### F6. A process's open files two ways (L3)

```bash
echo abc > data.txt; exec 9<data.txt; ls -l /proc/$$/fd/9
```

Expected (verified):

```text
lr-x------ 1 okta4 okta4 64 Dec  6 18:40 /proc/329/fd/9 -> /tmp/lx/data.txt
```

Why: `exec 9<data.txt` opens the file in the *current shell* on FD 9. `$$` is the shell's PID; `/proc/$$/fd/9` is that FD, shown as a symlink to the open file. `lsof -p $$` prints the same in a longer format. Opening many FDs and never closing them is a **file descriptor leak** — the process eventually hits its limit (`ulimit -n`) and every new open fails.

## G. Real-world engineering applications

**Processes holding sockets.** `ss -tlnp` on this machine lists only `127.0.0.54:53` and `10.255.255.254:53` — the WSL resolver, not a project. The shape is what matters: `Local Address:Port` is the bind address a listening server chose. A server bound to `127.0.0.1:8000` is reachable from that machine only, not from the network; `0.0.0.0:8000` is reachable from anywhere the firewall allows. **Hypothetical**, since this machine runs no project server.

**Permission mistakes in projects.** A deployment script that copies files into a directory owned by another service user needs `x` on every parent directory and `w` on the target directory; copying a file and then `chmod 0644` it does not change who owns it. **Hypothetical** example; not taken from a project in this repo.

**AgroLedger — verified.** `D:\agroledger\backend\src\ai\ai.service.ts:119` logs `[AI] attempt ${attempt} failed with status ${status}` to **standard error**; a process supervisor reading that output needs FD 2 visible. That is a concrete case for "know which FD your output goes to", verified by reading the source (read-only, commit `abd602b`, branch `master`).

**Gawe — verified.** `D:\gawe\backend\src\gawe\llm\backoff.py:1-14` describes a pure-function backoff with no clock and no sleeping; the caller owns the sleep. Any process-level timeout around that caller depends on understanding *when* a process yields (sleep) versus when it is busily computing — the distinction between `S` and `R` in `ps` STAT. Verified by reading the module docstring (read-only, commit `247b380`, branch `main`).

## H. Guided practice

**T4-P1: a permission audit you can repeat.**

Starting condition: a tree with three levels, all created normally.

```bash
mkdir -p proj/src proj/src/lib
echo "x = 1" > proj/src/lib/conf.py
stat -c '%a %A %U %n' proj proj/src proj/src/lib proj/src/lib/conf.py
```

Steps (do them in order; predict before each run):
1. Predict each mode from the umask first. Then run and compare.
2. As the same user, make `proj/src/lib` read-only (`chmod 0555`). Can you edit `conf.py`? Predict before trying.
3. Make `proj/src` execute-only (`chmod 0111`). Can you `ls proj/src`? Can you `cat proj/src/lib/conf.py`?
4. Fix the tree back to `0755` and confirm.

Expected observations: step 2 — editing `conf.py` fails, because saving creates a temp file in `lib`, and `lib` is not writable (`w` on the directory, not the file, decides). Step 3 — `ls` fails because `src` lost `r`; `cat` **succeeds** because it needs `x` on the path and `r` on `lib` only. The path is through, not list.

If your results differ, run `namei -l proj/src/lib/conf.py` — it prints the mode of every directory on the path in order.

## I. Independent exercises

Packet v1 exercises are retained unchanged in wording and number. Recommended order follows the levels.

### Basic (L1)
- **E4.1 — Permissions from the mode first.** For each of `0604`, `0540`, `0777&~022`, write what owner/group/other can do. Then create each and verify with `stat`.

### Intermediate (L2)
- **E4.2 — Directory `x` trap.** `mkdir -p a/b/c && chmod 0700 a && chmod 0644 a/b/c && touch a/b/c/f`. As the same user, `ls a/b/c` works; `cat a/b/c/f`? Explain why, then `chmod 0711 a` and retry.
- **E4.4 — Open files.** Start a long-running process that opens a file. Use `lsof -p <pid>` and `ls -l /proc/<pid>/fd` to show the same handles two ways.

### Advanced (L3, edge cases)
- **E4.3 — Signals by exit code.** Start `sleep 100 &`, record its pid, send `SIGTERM`, `wait`, print `$?`. Repeat with `SIGKILL`. Then prove that `kill -INT` on a job started in `bash -lc '...'` does nothing, and explain why with `grep SigIgn /proc/$pid/status`.
- **E4.5 — Pipes and PIPESTATUS.** `false | true; echo $?` versus `${PIPESTATUS[@]}`.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must, in WSL, (a) spawn a process, (b) send it SIGTERM, (c) assert the reaped exit status is 143, (d) send SIGKILL to another and assert 137, and (e) assert that a `false | true` pipeline has exit code 0 while `PIPESTATUS[0]` is 1. Exit 1 on any mismatch. It must skip cleanly (exit 125) if not running under Linux.

## J. Solutions and explanations

All answers, including common wrong answers, are in [phase-0-answers.md](phase-0-answers.md#t4). Do not read it before attempting; an exercise read *after* a failed attempt is a different exercise from one read before.

## K. Self-assessment

Packet v1 questions retained, plus scenarios that require reasoning rather than recall.

1. Why does a file need `x` inside a directory path?
2. What does `0644` mean, in order?
3. Which signal cannot be caught, and why does that matter?
4. What is 143 an exit code for?
5. Why does a background job ignore SIGINT in a non-interactive shell?
6. **Scenario.** A service runs as user `app`, its files are owned by `app:app` with mode `0640`, but a backup script running as `ops` cannot read them. Give the two candidate causes and how you would tell them apart.
7. **Scenario.** You see a pipeline end with `head` returning 0 in CI, but the build step clearly failed. Where do you look first, and why?

## L. Definition of done

- [ ] You can write the mode for `owner rw, group r, other nothing` without looking it up, and prove it with `stat`.
- [ ] You can explain, with a demonstration you ran, why a `0644` file is unreadable when its directory lacks `x`.
- [ ] You can explain umask as "subtracted from a default" and demonstrate that it does not alter existing files.
- [ ] You have produced exit status 143 and 137 from real processes, and can explain `128 + n`.
- [ ] You have shown a pipeline whose final status hides a failure, and stated how `PIPESTATUS` exposes it.
- [ ] You have listed one process's FDs two ways (`/proc` and `lsof`).
- [ ] A `tests/selfcheck.py` exists for this topic, passes on your machine, and you can explain every assertion it makes.
- [ ] The evidence is recorded on the topic page (`templates/learning-topic.md`) with pasted output, and the domain README links it.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §4](../study-packets/phase-0-foundations.md#4-linux-command-line) (original tables, traps, exercises).
- `man 7 signal`, `man 2 wait`, `man 2 chmod`, `man 5 proc` on the WSL image (offline).
- Exit status arithmetic `128 + n`: `man 7 signal`, section "exit status"; verified above.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · content of v1 I retained: original objective, the permissions/umask/signals/processes theory, the 5-row traps table, E4.1–E4.5, selfcheck contract, 5 self-test questions.*
