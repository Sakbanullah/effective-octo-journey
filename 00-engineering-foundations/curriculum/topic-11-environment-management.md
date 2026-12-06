# 11. Environment management

> Domain: [00 Engineering Foundations](../README.md) · Priority: Deep Dive · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 11](../study-packets/phase-0-foundations.md#11-environment-management). Original theory, traps, exercises and verified output preserved; reordered.
> Shell: Python 3.12 on Windows 11; WSL Ubuntu 26.04 where shown. Outputs produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. Explain what an interpreter needs to *find* code, and what a path and an import are.
2. Explain a virtual environment in terms of `sys.prefix` and why it isolates dependencies.
3. Explain and demonstrate the import-hijack risk, and what `-I` changes.
4. Distinguish a manifest from a lock file and say which one makes installs reproducible.
5. Prove a setup is reproducible from a *clean* state, not just from yours.
6. Decide when containerisation is justified, from need rather than fashion.

## B. Prerequisites

- [Topic 10 — Configuration management](topic-10-configuration-management.md): the idea that the environment supplies values; this topic is about the *runtime* that consumes them.
- Python 3.12 available as `python`; one shell.

## C. Fundamentals

**Why environment matters.** A program's behaviour depends not only on its code but on the interpreter that runs it, the libraries it loads, and the operating system underneath. "It works on my machine" means those three match yours and not the other machine's.

**Finding code.** When Python runs `import json`, it does not look in "json land"; it searches a list of directories in order (`sys.path`) and takes the first file that matches. The first entries include the current directory and the script's directory. That is a feature when you develop and a **vulnerability** when the directory contains files you did not write.

**Isolation.** A **virtual environment** gives a project its own directory of packages and its own interpreter settings; when activated, `sys.prefix` points at the environment, and imports resolve there first. Two projects with conflicting requirements can then live on one machine.

**Pinning.** Versions of the runtime and each dependency are recorded exactly. Without pinning, an install next week gets a newer library, and behaviour changes for reasons nobody chose.

**What happens if you skip it.** Imports that resolve to the wrong file, two projects that cannot coexist, and a CI failure on a dependency published overnight.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| `sys.path` | a search order: look in this drawer, then that one, first match wins | the drawers are decided at *runtime* by where you started the program |
| Virtualenv | a separate toolbox per project | the tools are not copies; they are folders that shadow each other by path order |
| `-I` | "ignore my surroundings, use only the official toolbox" | it also ignores some environment variables, which some programs rely on in development |
| Manifest vs lock | recipe vs shopping list with exact brands | the lock is not a promise the upstream registry keeps that version forever |
| Container image | a sealed room with furniture already installed | the room can still reach the outside network unless you cut it |

## E. Technical deep dive

**The import search.** `sys.path` (roughly): the script's directory or the current directory, then the standard library, then site-packages, then anything added by `PYTHONPATH`. `-I` isolates: it ignores `PYTHONPATH` and the user site directory, and does not put the script's directory first (so `python -I script.py` does not import planted modules from the script's folder). `-P` alone removes only the cwd/script entry.

**The hijack.** A file named `json.py` in a directory that ends up on `sys.path` *earlier* than the standard library is imported instead of the real `json`. Verified in Python 3.12:

```text
HIJACKED
json file: C:\Users\...\Temp\wkb5\lib\json.py
json file with -I: C:\Users\...\Python312\Lib\json\__init__.py
```

The first line is the planted file's `print`; with `-I`, the import resolves to the standard library. The rule, kept verbatim from v1: **interpreters load code from the script's directory and the current directory, so a planted `json.py` runs on `import json`. Files you did not write get their own empty directory, scripts you do write live elsewhere, and any Python that reads untrusted files runs with `-I`.**

**Virtual environments.** `python -m venv .venv` creates a directory with its own `pyvenv.cfg`, a `bin/` (or `Scripts/` on Windows), and a copy of the interpreter configuration. Activating it prepends its directory to `PATH`. The observable proof of activation is `sys.prefix` (verified: `C:\Users\...\Temp\wkb6\v` inside a fresh venv). `pip` inside it installs into that directory only.

**Manifest and lock.** A **manifest** (`requirements.txt`, `pyproject.toml` dependencies, `package.json`) says what is *allowed*: `requests>=2,<3`. A **lock** (`requirements.lock`, `uv.lock`, `poetry.lock`, `package-lock.json`) says what is *installed*: `requests==2.32.3` with hashes. Reproducible installs use the lock. Upgrades edit the manifest deliberately and regenerate the lock in the same commit.

**Reproducibility record.** Exact commands and every version (runtime, package manager, OS/kernel where it matters). "It worked" without the record is not evidence; a lock file alone is not the record of the one-off system package the project needs.

**Containerisation, justified.** The image records OS, runtime, packages and versions — the strongest isolation. It is justified when the program depends on OS packages, kernel behaviour, or versions that must match production; otherwise a virtualenv is usually enough. Make the choice from need, not fashion.

**Common misconceptions.** (1) "A venv copies the interpreter" — it references it; the interpreter version still matters. (2) "Lock file = no surprises ever" — the registry can delete a version (left-pad, 2016), so mirroring or hashes matter. (3) "`-I` is for production only" — it is for any Python that reads files you did not write, including a downloaded fixture in a test.

**Trade-offs.** More isolation (venv, container) is more setup and more places to forget to rebuild; less isolation is faster and fragile. Pin more, upgrade by choice; pin less, discover by surprise.

## F. Worked examples (guided)

### F1. The hijack, then the fix (L1 → L2)

```bash
cd "$(mktemp -d)"
mkdir lib && echo 'print("HIJACKED")' > lib/json.py
python - <<'EOF'
import sys; sys.path.insert(0, "lib"); import json
print("json file:", json.__file__)
EOF
cd lib && python -I -c "import json; print('json file with -I:', json.__file__)"
```

Expected (verified):

```text
HIJACKED
json file: <temp>/lib/json.py
json file with -I: <python installation>/Lib/json/__init__.py
```

Why: `sys.path.insert(0, "lib")` puts the directory first, so the planted `json` wins. `-I` discards the user site and environment paths, so the search resolves to the standard library. Note what `-I` does *not* do: a `sys.path.insert` inside your own code still wins — `-I` protects against *the environment*, not against code that adds paths.

### F2. A clean venv and the proof of isolation (L1 → L2)

```bash
cd "$(mktemp -d)"
python -m venv --without-pip v
. v/Scripts/activate 2>/dev/null || . v/bin/activate
python -c "import sys; print(sys.prefix)"
deactivate 2>/dev/null || true
```

Expected: the path of `v` (verified: `C:\Users\...\Temp\wkb6\v`). Why: `sys.prefix` is the directory of the environment the interpreter believes it lives in; inside the venv it is the venv, outside it is the base installation. That single value is the proof to assert in a setup check.

### F3. Manifest versus lock (L2)

```bash
cd "$(mktemp -d)"
printf 'requests>=2,<3\n' > manifest.txt
printf 'requests==2.32.3\n' > lock.txt
echo "manifest line: $(cat manifest.txt)"
echo "lock line:     $(cat lock.txt)"
```

The install from `manifest.txt` today gives whatever the newest 2.x is; from `lock.txt` gives exactly 2.32.3 or fails. The exercise is not to run pip in a curriculum example (that would install packages on your machine without need); it is to read two real projects' dependency files and classify each line. A project with only a manifest cannot be reproducibly installed; a project with a lock and no manifest cannot be upgraded deliberately.

### F4. A setup that proves itself (L3)

The shape of a `tests/setup_check.py` (write it yourself; this is the contract):

```text
1. record sys.version, sys.prefix
2. assert sys.prefix is inside the project's .venv (or fail with a message)
3. assert a planted module is NOT importable when the check runs with -I
4. print PASS lines with the observed values
5. exit non-zero on any mismatch
```

The hidden part of the exercise is step 3: decide *where* the planted module lives so that the absence of `-I` really would import it (so the check proves something), then run it both ways to show one passes and one should fail.

## G. Real-world engineering applications

**Gawe — verified (read-only).** The checkout `D:\gawe` has `backend/` with its own Python project structure; the case study (`project-case-studies/gawe/README.md`) records 18,211 lines in `backend/src/gawe`. Case studies in this repository record the project's local path and branch per checkout (`D:\gawe`, branch `main`, one untracked file) — that is a reproducibility record in practice. The lesson: a version claim without a commit is not a version.

**This repository — verified.** `00-engineering-foundations/study-packets/build_pdf.py` needs `markdown` and Chrome; both were recorded with versions when the packet was built (Python 3.12.10, `markdown` 3.7, Node 24.19.0, Chrome headless). That is the "record the versions" rule applied to its own tooling.

**Hypothetical.** A project whose README says "pip install -r requirements.txt" while the code needs a system package that is not listed "works" on the author's machine and fails on CI. Illustrative.

## H. Guided practice

**T11-P1: find every path entry.** Run `python -c "import sys; [print(p) for p in sys.path]"` inside a venv and outside it. Classify each entry: standard library, site-packages, script/cwd, environment-added. Then run it with `-I` and list which entries disappeared. Expected observation: `-I` removes the environment-added and user-site entries; the script/cwd entry is the one you can least afford to trust.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E11.1 — Hijack, then fix.** Create a directory with `json.py` (e.g. prints a marker), then run a script that imports `json` from that directory. Then run the same with `-I` and show both `json.__file__` values. Explain the rule.

### Intermediate (L2)
- **E11.3 — Lock diff.** Take two projects' requirements/config files. Which can be installed reproducibly, which cannot, and what is missing? Report the specific unpinned entries.
- **E11.4 — Isolation check.** Write a check script that asserts `sys.prefix` points at the project's venv and that importing a planted module is impossible. Make it pass and fail on purpose.

### Advanced (L3)
- **E11.2 — Clean rebuild.** Take one project and run its setup from a clean state (delete the venv, no preinstalled deps). Record the exact commands and every version. Fix whatever the clean run exposes.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must create a venv, assert `sys.prefix` inside it points at the venv, and assert that a script run *without* `-I` from a directory with a planted module picks up the planted one, while the same script *with* `-I` does not. Exit 1 on mismatch. Skip (exit 125) where venv creation is unavailable.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t11). Read it only after attempting.

## K. Self-assessment

1. What is the difference between a manifest and a lock file?
2. What does `-I` change about Python's import path?
3. How do you prove a setup is reproducible *clean*, not just working?
4. When is containerisation justified?
5. What must a reproducibility record include?
6. **Scenario.** A CI job fails with `ModuleNotFoundError: No module named 'requests'` although your machine has it. Give the three most likely causes in order, each with the check.
7. **Scenario.** A teammate runs a downloaded script with `python script.py` from the download folder. Name the two things you would change in how they run it, and why each matters.

## L. Definition of done

- [ ] You have shown the hijack both ways: planted import, and `-I` resolving to the standard library.
- [ ] You have a fresh venv with `sys.prefix` proving activation, and the same check in a script.
- [ ] You can classify two projects' dependency files as manifest-only, lock, or both, and say what each is missing.
- [ ] You have recorded the exact commands and versions of one setup from a clean state.
- [ ] You can state the criterion you use to decide venv versus container.
- [ ] A `tests/selfcheck.py` exists for the isolation contract and passes (or skips with 125 where venv is unavailable).
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §11](../study-packets/phase-0-foundations.md#11-environment-management).
- Python docs: `python -I`, `venv`, `sys.path` (offline, standard library docs).
- Python 3.12 release notes on isolated mode (`-I`).

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, pinning/isolation/hijack/containerisation/reproducibility-record theory, the verified hijack output and venv `sys.prefix` output, 4-row traps table, E11.1–E11.4, selfcheck contract, 5 self-test questions. Changed: topic priority shown as Deep Dive, matching the domain README.*
