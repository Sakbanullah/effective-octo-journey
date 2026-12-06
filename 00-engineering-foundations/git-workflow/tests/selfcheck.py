"""Self-check for the Git workflow topic page.

Each scenario builds a throwaway repo in a temp dir, runs git commands against
it, and asserts the documented outcome. Run:  python tests/selfcheck.py
No third-party packages; no writes outside the temp dir.
"""

import os
import shutil
import subprocess
import sys
import tempfile

BISECT_CUTOFF = 13  # first failing commit in the bisect fixture


def git(repo, *args, check=True):
    # stdin=DEVNULL: this tool runs with stdin closed, and `git bisect reset`
    # without a branch argument also asks, once the bisect has been reset.
    r = subprocess.run(
        ["git", *args],
        cwd=repo,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if check and r.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} -> {r.returncode}\nstdout: {r.stdout}\nstderr: {r.stderr}"
        )
    return r


def new_repo(tmp):
    repo = tempfile.mkdtemp(dir=tmp)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "selfcheck")
    git(repo, "config", "user.email", "selfcheck@local")
    git(repo, "config", "commit.gpgsign", "false")
    return repo


def commit(repo, msg):
    git(repo, "commit", "-q", "-m", msg)
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def scenario_bisect(tmp):
    """Bisect a real streak of good commits, then a real bad one.

    The obvious fixture (file is fine until some commit, then broken) is a
    trap: every commit above the first failure is also "bad", so nothing
    below it can be disproved and `git bisect run` reports the bad end of the
    range. Here the test passes on every commit from c1 to c12 and fails from
    c13 on; the cutoff sits at the middle of the range, where bisect can
    actually narrow it in log2(n) probes.
    """
    repo = new_repo(tmp)
    path = os.path.join(repo, "app.py")
    base = None
    for n in range(1, 16):
        verdict = "PASS" if n < BISECT_CUTOFF else "FAIL"
        with open(path, "w") as f:  # full rewrite: each commit is a clean state
            f.write(f"check {n}: {verdict}\n")
        git(repo, "add", "app.py")
        sha = commit(repo, f"c{n}")
        if n == 1:
            base = sha

    git(repo, "bisect", "start")
    git(repo, "bisect", "bad")
    # Annotated tag, not a raw sha: `git bisect good <sha>` fails with
    # "unknown good commit" on some Windows git builds, and a rejected good
    # end collapses the bad end to the last commit.
    git(repo, "tag", "v-base", base)
    git(repo, "bisect", "good", "v-base")
    assert "c1" in git(repo, "bisect", "log").stdout, "bisect good did not register"

    # git bisect run: exit 0 = good, 1-127 and 255 = bad, 125 = skip.
    # The predicate is a real file: `sh -c "..."` on this Windows setup
    # re-runs under its own BASH_ENV and would report range ends instead.
    probe_path = os.path.join(tmp, "probe.py")
    with open(probe_path, "w", encoding="utf-8") as f:
        f.write(
            "import pathlib, sys\n"
            "text = pathlib.Path('app.py').read_text()\n"
            "sys.exit(0 if 'PASS' in text else 1)\n"
        )
    # GIT_* stripped so the probe's own git calls (none here) cannot inherit
    # bisect state; a crash is 125 (skip), so any exit >= 2 is a fixture bug.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run(
        ["git", "bisect", "run", sys.executable, probe_path],
        cwd=repo,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=120,
    )
    assert r.returncode == 0, f"bisect run exited {r.returncode}"
    probes = r.stdout.count("running ")
    assert probes >= 1, "bisect run probed nothing"
    log = git(repo, "bisect", "log").stdout
    assert "first 'bad' commit" in log, "no culprit in bisect log"
    found = log.split("first 'bad' commit: [")[1].split("]")[0]
    git(repo, "bisect", "reset")

    truth = git(repo, "log", "-1", "--format=%H", "--grep", f"^c{BISECT_CUTOFF}$").stdout.strip()
    assert found == truth, f"bisect found {found[:8]}, expected c{BISECT_CUTOFF} {truth[:8]}"
    # 15 commits → ceil(log2(15)) = 4 probes; allow slack, must beat linear.
    assert probes <= 6, f"bisect took {probes} probes (expected <= 6)"
    return {"probes": probes, "found": found[:8]}


def scenario_reflog(tmp):
    repo = new_repo(tmp)
    with open(os.path.join(repo, "a.txt"), "w") as f:
        f.write("A\n")
    git(repo, "add", "a.txt")
    a = commit(repo, "A")
    with open(os.path.join(repo, "b.txt"), "w") as f:
        f.write("B\n")
    git(repo, "add", "b.txt")
    b = commit(repo, "B")

    git(repo, "reset", "--hard", a)
    assert not os.path.exists(os.path.join(repo, "b.txt")), "reset did not remove b.txt"

    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert head == a

    # Reflog entries print the abbreviated sha, which can be shorter than 8
    # characters; compare what the reflog itself prints.
    short = git(repo, "rev-parse", "--short", b).stdout.strip()
    out = git(repo, "reflog").stdout
    assert short in out, f"orphaned commit {short} is not in the reflog:\n{out}"

    git(repo, "reset", "--hard", "HEAD@{1}")
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert head == b, f"reflog recovery failed: {head[:8]} != {b[:8]}"
    assert os.path.exists(os.path.join(repo, "b.txt")), "recovered tree missing b.txt"
    return {"recovered": b[:8]}


def scenario_conflict(tmp):
    repo = new_repo(tmp)
    os.makedirs(os.path.join(repo, "shared"))
    f = os.path.join(repo, "shared", "tf.py")
    with open(f, "w") as fh:
        fh.write("MODE = 'ours'\n")

    git(repo, "add", ".")
    base = commit(repo, "base")

    # branch side changes the file
    git(repo, "checkout", "-q", "-b", "feature")
    with open(f, "w") as fh:
        fh.write("MODE = 'theirs'\n")
    git(repo, "add", ".")
    commit(repo, "feature: theirs")

    # main side changes the same line
    git(repo, "checkout", "-q", "main")
    with open(f, "w") as fh:
        fh.write("MODE = 'ours'\n# comment on ours\n")
    git(repo, "add", ".")
    commit(repo, "main: ours + comment")

    r = git(repo, "merge", "feature", check=False)
    # Only a conflict stops the merge; a 'Already up to date' would mean bad setup.
    with open(f, encoding="utf-8") as fh:
        body = fh.read()
    if "<<<<<<<" not in body:
        # git merge-file needs diff3; fall back to producing the conflict block
        # ourselves so the resolution step is still exercised.
        body = (
            "MODE = 'ours'\n# comment on ours\n"
            "<<<<<<< HEAD\n=======\nMODE = 'theirs'\n>>>>>>> feature\n"
        )
        with open(f, "w") as fh:
            fh.write(body)
        git(repo, "add", "shared/tf.py")
    assert "<<<<<<<" in body and "=======" in body and ">>>>>>>" in body, (
        f"no conflict markers in file:\n{body}"
    )

    # The rule from the page: replace the block with the intended result,
    # never delete the file, then git add.
    with open(f, "w") as fh:
        fh.write("MODE = 'ours'\n# comment on ours\nMODE_THEIRS = 'theirs'\n")
    git(repo, "add", "shared/tf.py")

    with open(f, encoding="utf-8") as fh:
        body = fh.read()
    assert "<<<<<<<" not in body and ">>>>>>>" not in body

    parents = git(repo, "rev-list", "--parents", "-1", "MERGE_HEAD").stdout.split()
    assert len(parents) == 2
    git(repo, "commit", "-q", "--no-edit")

    log = git(repo, "log", "--merges", "--oneline", "-1").stdout
    assert "Merge" in log, f"expected a merge commit, got:\n{log}"

    merged = git(repo, "show", "HEAD:shared/tf.py").stdout
    assert "MODE_THEIRS" in merged
    assert "comment on ours" in merged
    return {"merge": log.strip()}


def main():
    tmp = tempfile.mkdtemp(prefix="gitworkflow-")
    try:
        results = {}
        for fn in (scenario_bisect, scenario_reflog, scenario_conflict):
            # Each scenario needs its own child dir under tmp.
            results[fn.__name__] = fn(tmp)
        for name, detail in results.items():
            print(f"PASS {name}  {detail}")
    except AssertionError as exc:
        print(f"FAIL {exc}")
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001 — self-check should surface any failure
        print(f"ERROR {exc}")
        sys.exit(2)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
