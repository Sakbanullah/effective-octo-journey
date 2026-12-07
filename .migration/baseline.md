# Baseline — captured before the redesign (Task 1), 2026-12-07

## HEAD
```
35588e9bfcbe3674984be043de4de5b0696c3c8b
```

## Branch and working-tree status (`git status --short --branch -uall`)
```
## main...origin/main
?? .migration/domain-map.md
?? .migration/topics-source.md
?? .migration/user-spec-verbatim.md
?? .redesign/REDESIGN-PLAN.md
?? .redesign/audit-agroledger.md
?? .redesign/audit-bapas-oku.md
?? .redesign/audit-gawe.md
?? .redesign/audit-raccoon-coffee.md
?? .redesign/audit-tryoutsim.md
?? .redesign/bug-register.md
?? .redesign/experience-matrix.md
?? docs/superpowers/plans/2026-12-07-learning-system-redesign.md
```

## Ignored files (`git status --ignored --porcelain -uall`, `!!` rows)
```
!! .claude/settings.local.json
!! 00-engineering-foundations/curriculum/pdf/README.pdf
!! 00-engineering-foundations/curriculum/pdf/phase-0-answers.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-01-software-engineering-fundamentals.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-02-development-workflow.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-03-git-and-version-control.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-04-linux-command-line.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-05-shell-scripting.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-06-debugging-methodology.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-07-error-handling.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-08-documentation-practices.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-09-technical-problem-solving.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-10-configuration-management.pdf
!! 00-engineering-foundations/curriculum/pdf/topic-11-environment-management.pdf
!! 00-engineering-foundations/git-workflow/tests/__pycache__/_dbg.cpython-312.pyc
!! 00-engineering-foundations/git-workflow/tests/__pycache__/_dbgmod.cpython-312.pyc
!! 00-engineering-foundations/git-workflow/tests/__pycache__/selfcheck.cpython-312.pyc
!! 00-engineering-foundations/study-packets/__pycache__/build_pdf.cpython-312.pyc
!! AGENTS.md
```

## `.redesign/` state
- `git check-ignore -v .redesign/a` → exit 1 (not ignored; untracked).
- Contents (8 files), with sha256:

| file | bytes | sha256 |
|---|---|---|
| `.redesign\REDESIGN-PLAN.md` | 19885 | 8b2c3eb1f270add6… |
| `.redesign\audit-agroledger.md` | 17260 | 6dc264b7dd69a407… |
| `.redesign\audit-bapas-oku.md` | 19022 | 4d9d845fd50458e9… |
| `.redesign\audit-gawe.md` | 10650 | 1e7c0554791a57b2… |
| `.redesign\audit-raccoon-coffee.md` | 10639 | 959ddf8c8f55db7c… |
| `.redesign\audit-tryoutsim.md` | 5788 | 32cdb453daf63835… |
| `.redesign\bug-register.md` | 8807 | a30d7ff9630ed654… |
| `.redesign\experience-matrix.md` | 6186 | d9d13a8e45b25292… |

## `.migration/` state at capture time
These three files were created **earlier in the same session (pre-approval phase)** while locating the authoritative topic list. They are listed here so the baseline is complete and the timeline is honest.

| file | bytes | sha256 | note |
|---|---|---|---|
| `.migration/domain-map.md` | 1745 | 51614125485b6c86… | hand-written; counts derived from verified line boundaries |
| `.migration/topics-source.md` | 4479 (at capture) | 45304dd9d46f270f… (at capture) | regenerated in Task 1 after the spec file was restored; now 157 topics, 15+14+14+14+24+19+17+14+12+14 |
| `.migration/user-spec-verbatim.md` | 29533 | 12278c55bd05eeed… | byte-identical to transcript record 12 (`sha256 12278c55…`); one earlier one-byte discrepancy (an inserted blank line after "Technical Decision Making") was detected by diff and corrected in Task 1 |

## Tracked file count
75 tracked files.

## Phase 0 counts
- Written topic files (`topic-*.md`): **11**
- Curriculum index rows: 11 in the working order + 2 "Deep Dive outside the main order" = **13 indexed** (11 written, 2 not written)
- `REDESIGN-PLAN.md` §1 A6 says "13 Phase 0 topics"; it conflates the written list (11) with the indexed list (13). Corrected: **Phase 0 = 11 written topics**.

## Discrepancies from the expected initial state

| # | Expected | Observed | Status |
|---|---|---|---|
| D1 | `.redesign/` untracked, not ignored | untracked, `check-ignore` exit 1 | expected |
| D2 | no `.migration/` content at baseline | 3 files present, created pre-approval | recorded; not removed (their content is the verbatim spec) |
| D3 | `AGENTS.md` tracked | tracked but also in `.gitignore` (commit `b3a01e3` "ignore local agent instruction files") | tracked file wins; will remain tracked |
| D4 | clean tree except untracked redesign files | 12 untracked rows, 0 modified | expected |
| D5 | "~300 topics" in the original request | enumerated list = **157** | 157 is authoritative |
| D6 | `.migration/user-spec-verbatim.md` byte-identical | was 1 byte longer (blank line inserted at line 205) | **corrected in Task 1**; sha256 matches transcript |

## Markdown files in the working tree (not just tracked)
70 `.md` files (excludes `node_modules`, `.git`).

## Commands executed in Task 1
```
git rev-parse HEAD
git status --short --branch -uall
git check-ignore -v .redesign/a
ls -la .redesign ; ls -la .migration
git status --ignored --porcelain | grep ^!!
git ls-files
python -c <sha256/diff of .migration/user-spec-verbatim.md against transcript record 12>
python -c <regenerate .migration/topics-source.md from domain-map line boundaries>
```

No git operation wrote to the index, working tree, stash, remotes or history. No file outside `.migration/` was touched.
