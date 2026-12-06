# 2. Development workflow (branching, code review, change management)

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 2](../study-packets/phase-0-foundations.md#2-development-workflow). Original theory, traps, exercises and verified output preserved; reordered.
> Shell: Git Bash on Windows (git 2.56) and WSL Ubuntu 26.04. Outputs below were produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. Explain what a commit and a branch are and why a change is shaped as a sequence of small commits.
2. State what a review is for, and list the questions in order of importance.
3. Explain why branch lifetime is a cost and what merge debt is.
4. Write down the recovery step for an irreversible change **before** making the change.
5. Explain what a rebase does to a published branch, and why the tested hashes are not the merged hashes.

## B. Prerequisites

- [Topic 3 — Git and version control](topic-03-git-and-version-control.md) is the mechanics of commits, branches, merge and rebase. This topic is the *process* built on the mechanics. If the words commit, branch and rebase are not yet concrete, read topic 3 first.
- A repository you actually work in.

## C. Fundamentals

**The loop.** Development workflow is a repeatable loop: make a small change → commit it with a reason → get it reviewed → integrate → record. The point is not ceremony. A small change can be reviewed in minutes, reverted in seconds, and explained to anyone. A large change is reviewed by skimming, reverted by untangling, and explained by memory.

**The commit.** A commit is the smallest unit of *change* that stands on its own: it is one thing that builds and explains itself. "One thing" is not "one file" — moving a function and renaming a field are two things even if they are in one file.

**The review.** A review is where the change is checked against the requirement and against the rest of the system — not a style test. The **review unit** is the diff: too big and it is skimmed; too small and the reviewer cannot judge it in context.

**Change management.** Any change that cannot be undone in one step — a migration, a dependency upgrade, a configuration default — needs a written recovery step *before* it is made, and a way to verify it landed. The question "how do I reverse this" is not pessimistic; it is the same discipline as a backup.

**What happens if you skip it.** Changes pile up on long-lived branches until merging them takes days. A review that skims lets a bug through. An irreversible change without a recovery step turns a bad release into a data loss incident.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Commit | one paragraph of a letter: a complete thought | paragraphs do not break each other; a commit must still build |
| Branch | a separate sheet of paper with the same starting text | the sheets diverge; merging them is a real operation, not stacking |
| Review | a second reader with the requirement in hand | the reader did not write it and does not share your assumptions — that is the point |
| Merge debt | interest on a loan: small at first, grows with time and size | a merge is not a single payment; it can be a conflict every day |
| Recovery step | a fire drill rehearsed before the fire | rehearsed steps fail too — verify in a copy |
| Rebase | retyping your paragraph after the document's first section was rewritten | the retyped paragraph is a *new* paragraph for everyone who already read it |

## E. Technical deep dive

**Commit hygiene rules** (the reason the review can be quick):
1. Every commit builds and its tests pass.
2. One commit = one intent; do not mix a refactor with a behaviour change.
3. The message states **why** and the intent; the diff says what.
4. A commit that only reformats is separate from one that only changes behaviour — so `git log -p` and `git bisect` remain meaningful.

**Review checklist, in order of importance** (from v1, kept as the order):

| # | Question | Why this order |
|---|---|---|
| 1 | Does it do the requirement? | a change that does the wrong thing is not worth polishing |
| 2 | Can it fail? | error paths, boundaries, inputs |
| 3 | Does it fit existing patterns? | a second way to do the same thing is a future bug |
| 4 | Is anything untested? | the risk of the change, not its style |
| 5 | Is anything unexplained? | names, comments, magic numbers |

A review with a size target: if the real change exceeds about ~400 lines, split it.

**Branch lifetime.** A branch's cost is the **merge debt**: the longer it lives, the more the main line changes underneath it and the more the final merge is a conflict rather than a fast-forward. Short-lived branches rebased (or merged) soon are cheap. Long-lived branches are right only when the work must be released together and cannot be hidden behind a flag — say so before starting.

**Change management.** For each irreversible change, write:
- the change;
- the recovery step (how to undo);
- the verification (how you know it landed);
- the timing (when it is safe to do).

**Rebase and hashes.** A commit's ID is a hash of its content *and* its parent. Rebase replays the commits onto a new base: same content, different parent, therefore **new hashes**. Anything already published on the old hashes (branch labels, CI runs, teammates who pulled) refers to commits that no longer exist on the branch. That is why *"It worked on the branch"* must name a commit hash: the branch name does not identify a commit.

The v1 worked example is kept verbatim in meaning: it recorded that after a rebase the tip of the feature committed at `4f452ed` — the hash it has *after* the rebase, not before. The output line is reproduced here exactly as v1 recorded it:

```bash
working=$(git log --oneline -1); echo "after rebase: $working"
# after rebase: 4f452ed w7      (hash differs from the pre-rebase one)
```

Why the hash differs: identity of a commit includes its parent; a different parent is a different commit. Verified independently in WSL (T2-P1 below builds the fixture and prints both hashes).

**`printf` and `wc -l` — the "how long is this" edge.** v1 recorded this and it matters in reviews. Verified again in WSL:

```bash
printf 'a' | wc -l     # 0    — no trailing newline, no line
printf 'a\n' | wc -l   # 1
```

Why: `wc -l` counts newline *characters*, not lines. A file whose last line has no trailing newline reports one fewer line than it has. The same off-by-one appears when counting changed files or reviewing "how long" a diff is: Git counts hunks, not handwritten lines.

## F. Worked examples (guided)

### F1. A small commit that explains itself (L1, guided)

```bash
cd "$(mktemp -d)" && git init -q repo && cd repo
git config user.email l@e && git config user.name l
echo "def greet(name): return 'hi ' + name" > app.py && git add app.py && git commit -m "greet: add greet(name)"
git commit --allow-empty -m "refactor: extract greeting prefix"
echo "def greet(name): return PREFIX + name" >> app.py && git commit -am "greet: read prefix from PREFIX"
git log --oneline
```

Expected (verified, WSL):

```text
fad6413 greet: read prefix from PREFIX
a821b0e refactor: extract greeting prefix
e0527fa greet: add greet(name)
```

Why: the second commit is empty on purpose — it records the *intent* of a refactor that changes no observable behaviour, separately from the third. A reviewer sees the refactor as a no-op and can focus on the third. If your CI rejects empty commits, make the refactor change something harmless (a rename) and split it the same way.

Variations: `git commit --amend` rewrites the last commit — a new hash, fine before push; never after. `git rebase -i` (interactive) regroups commits, and is history surgery (topic 3), not hygiene.

### F2. Why the review unit matters (L2)

```bash
git diff --stat HEAD~3..HEAD
```

Expected: a table of files and changed line counts. If the total real change exceeds ~400 lines (excluding generated files and formatting), the review will be skimmed. The check to run before asking for a review: `git diff --numstat HEAD~N..HEAD | awk '{a+=$1; d+=$2} END {print "added", a, "deleted", d}'`.

### F3. Branch lifetime and merge debt (L2, guided)

Build a branch, advance the base, and watch the rebase conflict when both changed the same line.

```bash
cd "$(mktemp -d)" && git init -q repo && cd repo
git config user.email l@e && git config user.name l
git checkout -qb main
echo "line 1" > notes.txt && git add . && git commit -qm "notes: start"
git checkout -qb feature
sed -i 's/line 1/line one (feature)/' notes.txt && git commit -qam "feature: reword first line"
git checkout -q main
sed -i 's/line 1/line one (main)/' notes.txt && git commit -qam "main: reword first line"
git checkout -q feature
git rebase main 2>&1 | head -3
git status --short
```

Expected (verified): `CONFLICT (content): Merge conflict in notes.txt`, `error: could not apply <sha>... feature: reword first line`, and `git status --short` showing `UU notes.txt` (`U` = unmerged, both sides changed).

Why: both sides changed the same line. The branch lived long enough for the main line to change the same line. **The debt is the overlap, not the time**: a long-lived branch on files nobody else touches is cheap; a short-lived branch on a hot file can be expensive. The check before merging: `git diff --name-only main...feature` against the files touched on `main` since the fork (`git merge-base main feature`).

Variations: rebase, resolve, `git rebase --continue` — then the feature is a new commit on the new base. Merge instead of rebase keeps both versions and produces a merge commit with two parents.

### F4. Recovery step first (L3 exercise in prose, verified pattern)

For a migration: the recovery step is the down-migration *plus* a restore of a backup taken before, because a down-migration after a partial failure is not guaranteed to be lossless. For a dependency upgrade: the recovery step is pinning the previous version in the lock file and rebuilding the environment — verify the lock file changed in the same commit. For a configuration default change: the recovery step is the old default, named in the commit message. In each, the verification is a command whose output proves the new state.

## G. Real-world engineering applications

**Gawe — verified.** `D:\gawe` has its own `AGENTS.md`, `PLAN.md` (160 KB) and `docs/` per the case study (`project-case-studies/gawe/README.md:35`). Its `git log` (read-only, branch `main`, `247b380`) shows commits such as `fix(ai): read httpStatus so real 503 errors retry` — type, scope, why. That is the commit-message shape this topic's checklist rewards, and it is what makes bisect and review cheap later.

**AgroLedger — verified.** `project-case-studies/agroledger/README.md:17` records the retry fix as `abd602b`; `git log --oneline -3 -- backend/src/ai/ai.service.ts` returned `abd602b`, `38ef3b2`, `77d9bd9` — the fix, its feature, its feature. Three commits with three intents. Read-only inspection.

**Hypothetical, labelled.** "We merged a 3-day branch and needed a 2-day conflict resolution" is the merge debt in this document's terms; not a project claim.

## H. Guided practice

**T2-P1: rebase, and both hashes.**

1. Build two commits on a branch, then advance the base on `main` without touching the same line. Record the two feature SHAs (`git rev-parse`).
2. `git rebase main`. Record the new SHAs and compare; run `git reflog` on the feature branch to see the old tip still recorded.
3. Predict what `git merge --ff-only` will do after the base advanced (the branch is now a straight line): `git checkout main; git merge --ff-only feature`.

Expected observations (verified in WSL 2026-12-06): all hashes change after the rebase; the recorded messages are unchanged; old SHAs remain in the reflog; `git merge-base --is-ancestor main HEAD` says the feature now contains main; and `git merge --ff-only feature` from `main` **succeeds** (the branch is a straight line after the rebase), so `git log --oneline --graph` on `main` shows `feat2`, `feat1`, `main`, `base` in one column. v1's worked example `after rebase: 4f452ed w7` is the same observation on v1's fixture. If the base touched the same line, step 2 stops at a conflict — that is F3.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E2.2 — Recovery step first.** Pick an irreversible change you will have to make in the next month (migration, dependency bump). Write its recovery step before starting it.

### Intermediate (L2)
- **E2.1 — Review checklist.** Write your own five-item review checklist, ordered by what matters. Then take one PR you have merged and re-review it against yours. Log one thing you would have blocked.

### Advanced (L3)
- **E2.3 — Rebase versus merge.** In a throwaway repo, build a linear branch and rebase it onto an advanced base. Record both the old and new hashes of each rewritten commit (`git reflog`).

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must build a repo, record the hashes of a feature branch's commits, rebase it onto an advanced base, and assert: the file contents are preserved, the commit messages are preserved, and every hash changed. Exit 1 if any hash is unchanged.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t2). Read it only after attempting.

## K. Self-assessment

1. What does a commit message say that the diff cannot?
2. Why does rebase change hashes?
3. What makes a review unit too large?
4. Write the order of your review checklist from memory.
5. When is a long-lived branch the right choice?
6. **Scenario.** A migration ran at 14:00, half the rows converted, then the process died. The down-migration exists and was never tested against a partial state. What should have been written before 14:00, and what do you do now?
7. **Scenario.** A reviewer approves a 1,200-line diff in four minutes. Give three questions you would ask them, in the order from your checklist.

## L. Definition of done

- [ ] You have written your own five-item review checklist in priority order and used it on a real PR.
- [ ] You can show a rebase that preserves content and messages while changing every hash, and say why.
- [ ] You have written a recovery step and a verification for one irreversible change before making it.
- [ ] You can state the merge-debt measure (file overlap, not branch age) and the command that estimates it.
- [ ] A `tests/selfcheck.py` exists for the rebase contract and passes.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §2](../study-packets/phase-0-foundations.md#2-development-workflow).
- `git help rebase`, `git help commit`, `git help bisect` (bisect depends on this topic's hygiene).
- `man wc` for the newline-count behaviour.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, commit-hygiene/review/branching/change-management theory, review order, the verified `4f452ed` rebase line and the `wc -l` line, 4-row traps table, E2.1–E2.3, selfcheck contract, 5 self-test questions.*
