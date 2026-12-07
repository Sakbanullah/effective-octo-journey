# Git Workflow — Reproduce, Isolate, Bisect

A reproduction of the three Git operations a debugging loop actually needs: `git bisect`, `git reflog`, and conflict resolution. Every scenario in `tests/selfcheck.py` builds a throwaway repo in a temp dir; the working directory is never touched.

## The three operations

| Need | Operation | Why it is a debugging primitive, not just a nicer workflow |
|---|---|---|
| Where did this break? | `git bisect run <cmd>` | Turns "which of these commits" into log₂(n) runs. The command only has to say good or bad via its exit code. |
| I threw my work away. | `git reflog` | Records every HEAD move, including commits a `reset --hard` just orphaned. |
| Merge stopped on a conflict. | Manual edit, then `git add` | Git will not commit until no `<<<<<<<` markers remain in tracked files. |

## Worked examples

### Bisect — find the commit that broke things

```bash
git bisect start
git bisect bad                 # HEAD is known bad
git bisect good v1.0.0         # an earlier known-good ref
git bisect run python probe.py # exit 0 = good, 1-127 and 255 = bad, 125 = skip
git bisect reset
```

The self-check writes fifteen commits where the probe passes for c1–c12 and fails from c13 on, and asserts that `git bisect run` lands exactly on c13 in four probes.

Two traps cost me time building this and are worth knowing:

1. **The fixture was wrong, not the tool.** A file that is fine until commit N and broken from N on makes every commit above N "bad" as well. A test that cannot tell c8 from c15 never narrows the range, and bisect reports the last commit — correctly, given what it was told. A bisect needs a probe that **passes on some commits after the first failure is possible**: the failure has to be distinguishable from "everything after it".
2. **The probe has to actually run in the checked-out tree.** `python -c "..."` composed from a caller's string, and `sh -c "..."` in this Windows environment, both yielded endless `good` verdicts. A real probe file, passed as its own path to `git bisect run`, gives the same exit-code contract without a string being re-parsed.

Other platform edges the self-check encodes:

- `git bisect good <sha>` is rejected on this git build ("unknown good commit"); tag the base commit and pass the tag name.
- After `git bisect run`, HEAD sits on the last probe, not the culprit; `git bisect log` records `# first 'bad' commit: [...]`.
- `bisect run`'s exit code is 0 even when the probe crashed, unless the probe exits 125 explicitly.

### Reflog — recover a hard reset

```bash
git reflog                 # HEAD@{0} is current; HEAD@{1} is the commit reset --hard threw away
git reset --hard HEAD@{1}  # restore it
```

The commit is still reachable; `reset --hard` moves the branch pointer, it does not delete history. `git reflog expire --expire=now --all` plus `git gc --prune=now` is the only thing that makes it unreachable on purpose.

### Conflict resolution — finish the merge

1. Replace each conflict block with the intended result. Never delete the file to make the marker go away.
2. `git add <file>` marks it resolved.
3. `git commit` completes the merge; the result is a merge commit with two parents.
4. Run the tests before considering it done — an auto-merged file can still be semantically wrong.

## Self-check

```bash
python 00-engineering-foundations/git-workflow/tests/selfcheck.py
```

Expected: three `PASS` lines, exit code 0. Three consecutive runs must pass — a flaky bisect is a broken bisect.

## Deliberate simplifications

- `git bisect` is walked over a linear history. Merge-heavy histories may need `git bisect skip`; not exercised.
- Conflict resolution is a single-line union. Real conflicts inside functions need the same checklist, more care.

*Status: In Progress · Started 2026-12-06*
