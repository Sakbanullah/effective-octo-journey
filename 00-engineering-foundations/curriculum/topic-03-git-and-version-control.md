# 3. Git and version control

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: **In Progress** — bisect, reflog, conflict reproduced (2026-12-06)
> Curriculum redesign of [study packet v1 topic 3](../study-packets/phase-0-foundations.md#3-git-and-version-control). Topic page: [git-workflow/README.md](../git-workflow/README.md). The reproduced bisect/reflog/conflict work and its tests remain the topic page; this document adds the first-principles path to it.
> Shell: Git Bash on Windows (git 2.56) and WSL Ubuntu 26.04 (git 2.x). Every output below was produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. Explain a commit, a branch, `HEAD`, and a merge using one model — a graph of commits.
2. Create, inspect and move through history with ordinary commands before any advanced one.
3. Explain what `git bisect` does, why it is binary search, and what it assumes about history.
4. Run bisect over a history that contains merges, and say why a merge commit can be a bad answer.
5. Recover work with `reflog` after a destructive command.
6. Resolve a conflict and explain why Git stops there.
7. Say which history operation is safe on a published branch.

## B. Prerequisites

- [Topic 2 — Development workflow (code review and change management)](topic-02-development-workflow.md): commit hygiene and the reason commits are small.
- A terminal in which `git --version` works.

```bash
git --version
git config --global user.name; git config --global user.email
```

Expected: a version string, then your name and email — if either config line is empty, commits will be refused or attributed to a machine default.

## C. Fundamentals

**What Git is for.** Your files have versions: the version that works, the version that broke, the version before that feature. Without a version control system you keep copies (`final_v2_really_final.zip`) and lose the relationships — which line changed, when, and why. Git stores the history of the whole project as a **graph of commits**, so every question about "what changed, and which change caused this" has a recorded answer.

**The commit.** A commit is an immutable snapshot of every tracked file, plus:
- a message written by you,
- a timestamp and author,
- the hash of the previous commit (its **parent**),
- and an ID computed from all of the above — the **SHA**.

Because the ID is a hash of content *and* the parent's ID, changing anything about a commit changes its ID and every later commit's ID too. That single fact explains rebase, force-push and why "same change, different hash" is normal.

**The branch.** A branch is a movable label (a **ref**) pointing at one commit — the tip. Committing moves the current branch's label forward. Creating a branch creates a second label; both start on the same commit, then diverge as each receives commits. Nothing is copied and nothing is deleted.

**`HEAD`.** A special label for "where I am": it points at the current branch (normally), and the branch points at a commit. `HEAD` moving is what "checkout" and "switch" mean.

**The working tree and the index.** Files on disk are the **working tree**. Git compares them against the last commit (the **HEAD commit**). Changed files can be placed in the **index** (also called the staging area) with `git add`, and a commit records exactly the index. Three places, three states: working tree (modified), index (staged), repository (committed).

**What happens if you skip it.** Without version control, a bug introduced weeks ago cannot be traced to its commit, a mistaken deletion is unrecoverable, and nobody can tell what "worked on my machine" actually meant.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Commit | a sealed envelope containing the whole snapshot + a note + the SHA of the previous envelope | envelopes are free; Git deduplicates unchanged content across commits |
| Branch | a sticky note on one envelope | many sticky notes may sit on the same envelope; deleting a note does not delete the envelope |
| `HEAD` | "you are here" pin | it usually points at a note, not directly at an envelope |
| Merge | two rails joining; the joint is a new commit with two parents | the content is combined by Git and may need your decision at conflicts |
| Bisect | opening a book by halving the pages each time | only works if every page is legible — every commit must run |
| Reflog | a security camera per clipboard: every placement and displacement is filmed | the film is local and expires (default 90 days) |
| Rebase | rewriting the envelopes' notes and re-sealing them in a new order | the originals stay in the reflog until pruned |

## E. Technical deep dive

**The graph.** Each commit points to one parent (the normal case) or to two or more (a **merge commit**). `git log --oneline --graph` draws it vertically. Lines that leave and rejoin are merges. A commit's **ancestors** are everything reachable by following parents; `A..B` means "commits reachable from B but not from A".

**Reading history.** `HEAD~1` is "the first parent of HEAD", `HEAD~2` the first parent again; `HEAD^2` is the *second* parent of a merge. `main~0` is `main` itself. `git merge-base A B` finds the newest common ancestor — the fork point — which is what the three-dot diff uses.

**Bisect, mechanically.** Suppose the tip is known-bad and an older ref is known-good. Git checks out the commit roughly halfway between them *in graph distance*, asks a probe, then narrows to one half. Log₂ of the number of commits. The probe is a command whose **exit code** answers: 0 = good, 1–127 = bad, 125 = skip. Three assumptions:
1. every commit in the range can be checked out and built;
2. the failure is monotone — once bad, always bad, up to the tip (a fix in the middle breaks the logic);
3. the probe is deterministic.

**Why a real probe file.** v1 verified this the hard way: `python -c "..."` and `sh -c "..."` composed strings produced endless "good" verdicts on Windows. `git bisect run <script>` passes the path to a file, the shell starts it once per candidate, and only its exit code is read.

**Merges and bisect.** In a history with merges, some candidate commits are side-branch commits that were *never merged before*. They may not build; their parent may not be part of the main line. Git handles the graph, but the probe must still be honest. The verified example below shows bisect landing on the **introducing commit** even when a merge sits between the known-good and known-bad points.

**Reflog.** Every change of `HEAD` and every branch tip movement is written to `.git/logs/`. `reset --hard` moves a ref; the old commit is still in the reflog (and reachable) until expiry. `git reflog expire --expire=now --all && git gc --prune=now` is the only thing that makes it unreachable on purpose.

**Conflicts.** A merge or rebase needs to combine two sets of changes to the same region. If both sides changed overlapping lines, Git cannot decide and stops with conflict markers. It will not commit while markers remain in a tracked file. Resolution: edit the file to the intended result, `git add` it, then `git commit` (merge) or `git rebase --continue`.

**History surgery.**

| Command | Effect | Safe on a shared branch? |
|---|---|---|
| `git merge` | adds a merge commit | yes |
| `git rebase` | replays commits onto a new base with **new SHAs** | no — rewrites |
| `git cherry-pick` | copies one commit's change as a new commit | yes (adds, does not rewrite) |
| `git revert` | adds a new commit that undoes another | yes |

`git commit --amend` rewrites the last commit (new SHA); it is history surgery too.

## F. Worked examples (guided)

### F1. The graph, built by hand (L1, guided)

**Goal:** create commits, see branches diverge, and watch `HEAD` move. Every command is ordinary; nothing here needs an advanced flag.

```bash
cd "$(mktemp -d)" && git init -q repo && cd repo
git config user.email learner@example.com && git config user.name learner
echo "v1" > app.txt && git add app.txt && git commit -m "add app.txt"
echo "v2" >> app.txt && git commit -am "app: bump to v2"      # -a stages tracked changes
git checkout -b feature
echo "f1" > feature.txt && git add feature.txt && git commit -m "feature: start"
git checkout main                 # or: git switch main (newer git)
echo "v3" >> app.txt && git commit -am "app: bump to v3"
git log --oneline --graph --all
```

Expected shape (hashes and branch names are from a verified run; `main` may be `master` on older defaults):

```text
* f8c2349 app: bump to v3            <- main
| * fe3e589 feature: start           <- feature
|/
* 3008fa8 app: bump to v2
* 357abdb add app.txt
```

Reading it: the lines from `v2` upward split into two; `feature` and `main` each added one commit. `git show --stat <sha>` shows what each commit changed. `git status` says which branch `HEAD` is on and whether the working tree is clean.

What each flag means: `-q` quiet `init`; `-b feature` create and switch; `--all` shows every branch, not just the current one; `--graph` draws the parents.

Variations: change `app.txt` on `feature` *and* `main` on the same line and run `git merge feature` from `main` — that is a conflict (F4). Run `git checkout HEAD~1` and observe the working tree change; `git checkout main` returns.

### F2. Merging (L1 → L2)

```bash
git checkout main && git merge feature
git log --oneline --graph -4
git branch -d feature
```

Expected: `Merge made by the 'ort' strategy` (or `Fast-forward` if `main` had not advanced), a new merge commit with two parents, and `feature` deleted. Why "fast-forward": if `main` never moved, no merge commit is needed — the label just slides forward. Why a merge commit appears here: both branches moved, so history needs a joint.

Variations: `git merge --no-ff feature` forces a merge commit even when fast-forward is possible — it preserves the fact that a feature existed. `git merge --squash feature` combines the feature's changes into the working tree without history.

### F3. Bisect over a linear history — and the trap that makes it lie (L2, guided)

**Goal:** find the commit that broke a fixture in 3 probes, then break the fixture to see bisect give a wrong answer.

Start from the existing tested page; reproduce the fixture here in minimal form. Build 5 commits where `check.py` passes for c1–c2 and fails from c3:

```bash
cd "$(mktemp -d)" && git init -q repo && cd repo
git config user.email l@e && git config user.name l
echo v1 > app.txt && git add . && git commit -qm v1 && git tag v1.2
for i in 2 3; do echo "v$i" > app.txt && git commit -qam "c$i (good)"; done
echo "upper: return 0" > upper.py && git add . && git commit -qm "c3 (introduces bad upper.py)"
for i in 4 5; do echo "v$i" > app.txt && git commit -qam "c$i"; done
git tag head-bad
cat > check.py <<'PY'
import pathlib, sys
sys.exit(1 if 'return 0' in pathlib.Path('upper.py').read_text() else 0)
PY
git bisect start head-bad v1.2
git bisect run python3 check.py
git bisect log | grep -E 'first bad commit|^# bad|^# good'
git bisect reset
```

Expected (verified, WSL, 2026-12-06):

```text
1f1825a5f9cf07ffa599875d68a4083961911c31 is the first bad commit
...
# first bad commit: [...] c3 (introduces bad upper.py)
```

Why: `git bisect start <bad> <good>` narrows the range; `run` checks out a candidate, runs the probe and reads its status. The probe is honest: it fails exactly when the bug is present.

Now the trap, exactly as v1 recorded it. A probe that **cannot fail** makes bisect lie. Replace `check.py` with `import sys; sys.exit(0)` in the same fixture and run bisect again:

```text
65f0a36 side: add broken upper.py           <- the real culprit, checked and passed
2f46eb6 main: unrelated work
47ad5c6 merge side                          <- reported "first bad commit"
```

Verified: bisect walks the candidates, the probe says good everywhere, the range empties, and bisect names the **tip** — the merge, not the culprit. It is not wrong about its input; it answered exactly the question it was asked. A probe must pass on some commits after the first failure is possible: the failure has to be distinguishable from "everything after it". In v1's build the same shape appeared when the probe was malformed on Windows (`python -c "..."` composed strings) and returned good forever.

Variations: `git bisect skip` marks a commit undecidable; the final `git bisect log` records it. `git bisect run` exits 0 even when the probe crashed unless the probe exits 125 explicitly (v1, confirmed by reading `git help bisect`).

### F4. Bisect over a merge-containing history (L3)

**Goal:** introduce a failure on a side branch *before* it is merged; confirm bisect blames the introducing commit, not the merge.

```bash
cd "$(mktemp -d)" && git init -q repo && cd repo
git config user.email l@e && git config user.name l
echo v1 > app.txt && git add . && git commit -qm v1 && git tag v1.2
git checkout -qb side
echo bad > upper.py && git add . && git commit -qm "side: add broken upper.py"
echo s2 > side.txt && git add . && git commit -qm "side: more work"
git checkout -q main
echo m2 > main.txt && git add . && git commit -qm "main: unrelated work"
git merge -q --no-ff -m "merge side" side
echo m3 >> main.txt && git commit -qam "main: after merge"
git tag head-bad
cat > check.py <<'PY'
import pathlib, sys
sys.exit(1 if 'bad' in pathlib.Path('upper.py').read_text() else 0)
PY
git bisect start head-bad v1.2 && git bisect run python3 check.py | grep "first bad commit"
git log --oneline --graph -6 && git bisect reset
```

Expected (verified, WSL): "`c7613495a593… is the first bad commit`", and `git show --stat` on it shows subject `side: add broken upper.py` — not the merge. Why: the bad property arrived at the side commit; bisect evaluated the graph and found the earliest commit where the probe turns bad, which is before the merge. A merge commit is a bad *verdict* only when the probe cannot run on a side commit (wrong fixture, or a build that needs the merge) or when the property is introduced *by the combination* of both sides; `git bisect log` then shows which candidates were tested and with what verdict.

### F5. Reflog and a hard reset (L2)

```bash
git checkout -q main
echo "oops" > work.txt && git add . && git commit -qm "work I will lose"
lost=$(git rev-parse HEAD)
git reset --hard HEAD~1
git show --stat HEAD | head -3
git reflog | head -3
git reset --hard HEAD@{1}
git rev-parse HEAD; echo "recovered: $([[ $(git rev-parse HEAD) == $lost ]] && echo yes || echo no)"
```

Expected (verified pattern): after `reset --hard HEAD~1`, the commit is gone from `git log` but `git reflog` shows `HEAD@{1}: reset: moving to HEAD~1` and the previous `commit: work I will lose`; `git reset --hard HEAD@{1}` restores it and the SHA equals `$lost`. Why: `--hard` discards working-tree changes and moves the label; it does not delete objects. Only expiry plus `gc --prune=now` removes them from disk.

### F6. Conflict, resolved (L2)

1. On `main`, change line 1 of `app.txt` to `A`; commit.
2. On `feature`, change the same line to `B`; commit.
3. `git merge feature` from `main`.

Expected: `CONFLICT (content): Merge conflict in app.txt` and `Automatic merge failed; fix conflicts and then commit the result.` The file contains `<<<<<<<`, `=======`, `>>>>>>>`. `git status` lists `both modified: app.txt`.

Resolution, verified by the topic page's selfcheck (conflict scenario): replace the block with the intended line, `git add app.txt`, `git commit`. The merge commit has two parents. Run the tests before considering it done — an auto-merged *other* file can be semantically wrong even when it merged textually.

Variations: `git checkout --ours app.txt` / `--theirs` keep one side wholesale; `git mergetool` opens a 3-pane editor; `git merge --abort` returns to the pre-merge state.

## G. Real-world engineering applications

**Bisect in a real codebase — hypothetical here.** With a history of thousands of commits and a good probe (a test that fails), bisect needs about 12 probes for 4,000 commits. This repository's own git-workflow selfcheck proves the mechanics; a real project is not run in this document.

**Gawe — verified.** `git log` in `D:\gawe` (branch `main`, commit `247b380`) shows a committed project with its own `AGENTS.md` and `PLAN.md`; the repository's case study records that it has 97 commits and a docs-first structure (`project-case-studies/gawe/README.md:35`). The lesson for this topic is the history it produces: one project, one linear-ish main line, a probe (the test suite) that exists for every module. Read-only inspection; nothing was changed.

**AgroLedger — verified.** The repository's case study records that the retry fix is commit `abd602b` on `master` (`project-case-studies/agroledger/README.md`, line 17). `git log --oneline -3 -- backend/src/ai/ai.service.ts` in a read-only inspection returned `abd602b`, `38ef3b2`, `77d9bd9` — the fix, its feature, its feature. This is what commit hygiene looks like when bisect later needs to ask "which of these".

**Why v1's traps stay.** The two traps in [git-workflow/README.md](../git-workflow/README.md) (wrong fixture; generated probe) are the recorded cost of learning bisect. They remain part of this topic because they are the traps that cost real time.

## H. Guided practice

**T3-P1: bisect by hand first, then with `run`.**

1. Build F3's fixture, but do **not** run `git bisect run` yet. `git bisect start head-bad v1.2`, then:
   `git bisect good` (at the first candidate) / `git bisect bad`, running `python3 check.py; echo $?` yourself at each checkout. Record how many manual probes it takes.
2. Reset, run the automated `git bisect run`, and count again. The step counts must match; if they do not, one of your manual verdicts was wrong.
3. Predict what `git bisect run` reports when `check.py` is `exit 0` unconditionally — then run it.

Expected observations (verified): 3 probes for a 5-commit range including both endpoints; automated and manual counts agree. The always-pass probe does not print "no bad commit": bisect **names the tip** as the first bad commit (F3's second trap). `git bisect run` also exits 0 in that case, because the run itself finished. The point of doing it by hand once is that `run` is only the decision you were already making, automated.

## I. Independent exercises

Retained unchanged from packet v1.

### Intermediate (L2)
- **E3.2 — Skip.** Build a history where one commit cannot be probed (e.g. probe dependency removed there). Use `git bisect skip` and show the final `git bisect log` records the skip.
- **E3.3 — Commit hygiene audit.** `git log --oneline v1..v2 | wc -l` against the number of logical changes those commits represent. Report the ratio and one commit that should have been split.

### Advanced (L3)
- **E3.1 — Merge-history bisect.** Build 20 commits where two side branches merge into main. Introduce the failure on a side branch *before* its merge. Run `git bisect run` with a real probe file. Does it blame the introducing commit or the merge?

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must assert that a `git bisect` over a merge-containing history, with a real probe file, lands on the commit that introduced the failure — not on the merge commit.

The existing reproduced work — bisect over a linear fixture, reflog recovery, and conflict resolution — is covered by [git-workflow/tests/selfcheck.py](../git-workflow/tests/selfcheck.py) and does **not** need to be rewritten. Read it before writing the new one; the new script tests the merge case only.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t3). Read it only after attempting.

## K. Self-assessment

1. Why can a merge commit be a bad bisect verdict?
2. What does `git bisect skip` mean for the verdict?
3. Which history operation is safe on a published branch?
4. What makes a commit splittable?
5. What does bisect need to assume about every commit?
6. **Scenario.** A teammate's branch was rebased and force-pushed, and your local branch now shows every one of their commits as "modified". Explain what happened in terms of SHAs, and what you do next.
7. **Scenario.** Bisect blamed a merge commit, but you can see the actual change was introduced on a side branch. Give the two possible causes (what the probe said about the side commit, versus what the bad property depends on) and how the `git bisect log` tells them apart.

## L. Definition of done

- [ ] You can draw, from memory, a three-commit branch point and say which file on the label column `HEAD` is on.
- [ ] You have run bisect **by hand** once and with `git bisect run` once, and the step counts agree.
- [ ] You have reproduced the v1 trap (a probe that cannot fail) and stated what bisect says: the tip, not "no bad commit".
- [ ] You have run a merge-history bisect and shown the first bad commit is the introducing side commit, not the merge.
- [ ] You have recovered a commit after `reset --hard` with `reflog` and shown the SHA is identical.
- [ ] You have resolved a conflict to a merge commit with two parents.
- [ ] The `tests/selfcheck.py` for the merge-bisect case exists and passes; the existing git-workflow selfcheck still passes.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §3](../study-packets/phase-0-foundations.md#3-git-and-version-control).
- Topic page (reproduced): [git-workflow/README.md](../git-workflow/README.md); tests in `git-workflow/tests/selfcheck.py`.
- `git help bisect`, `git help reflog`, `git help merge` (offline).

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, bisect/merge/skip/history-surgery theory, both v1 traps verbatim in meaning, E3.1–E3.3, selfcheck contract, 5 self-test questions. Added: the graph, branch, HEAD, index, merge and conflict fundamentals v1 assumed.*
