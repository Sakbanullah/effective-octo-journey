#!/usr/bin/env bash
# Walk git bisect through 15 commits where the probe starts failing at c13.
# Run from anywhere; builds a scratch repo in a temp dir and removes it.
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"

git init -q -b main
git config user.name  "bisect-demo"
git config user.email "bisect-demo@local"
git config commit.gpgsign false

for n in $(seq 1 15); do
    if [ "$n" -lt 13 ]; then v=PASS; else v=FAIL; fi
    printf "check %d: %s\n" "$n" "$v" > app.py
    git add app.py
    git commit -q -m "c$n"
done

cat > probe.py <<'PY'
import pathlib, sys
sys.exit(0 if "PASS" in pathlib.Path("app.py").read_text() else 1)
PY

git bisect start
git bisect bad
git tag v-base "$(git rev-list --max-parents=0 HEAD)"
git bisect good v-base
git bisect run python probe.py
git bisect log | grep "first 'bad'"
git bisect reset
