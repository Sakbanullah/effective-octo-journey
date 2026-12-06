# 10. Configuration management

> Domain: [00 Engineering Foundations](../README.md) · Priority: Core · Level: L1 → L4 · Status: Not Started
> Curriculum redesign of [study packet v1 topic 10](../study-packets/phase-0-foundations.md#10-configuration-management). Original theory, traps, exercises and verified output preserved; reordered.
> Shell: Python 3.12 on Windows 11; WSL where a Linux shell is shown. Outputs produced on 2026-12-06.

---

## A. Learning objectives

After this topic you can:

1. Explain why a program's settings must live outside its code, and what breaks when they do not.
2. Define configuration **sources** and a **precedence**, state the precedence as a written contract, and test the full matrix of source combinations.
3. Explain why validation must happen at startup, and prove it happens before any side effect.
4. Treat secrets as a separate class of value and keep them out of logs and error messages.
5. Find where the same setting is read differently by two code paths.

## B. Prerequisites

- [Topic 7 — Error handling](topic-07-error-handling.md): a startup failure is an error with a decision — stop, do not degrade silently.
- Python 3.12 (`python --version`); a shell.

## C. Fundamentals

**Why settings live outside code.** The same binary must run in development, test and production with different databases, ports and secrets. If values are written in the code, every environment needs a different build; the build that was tested is not the build deployed. If values are read from the *user's* environment at random points in the code, a missing or misspelled value fails late, in a place that looks unrelated.

**What configuration is.** Configuration is every value that can legitimately differ between environments without changing the program: connection targets, feature flags, limits, timeouts. **Code** decides what to do; **configuration** decides with what and against where.

**Sources and precedence.** Values come from named sources. Each source has a strength. Typical, from weakest to strongest:
1. built-in defaults (in the code),
2. a configuration file (per environment),
3. environment variables (per process),
4. command-line flags (per run).

**Precedence is the contract.** "Environment overrides the file, the file overrides the default" is a statement that can be tested. A configuration system that follows it in one place and not another is the usual bug: one code path reads the file, another reads the environment.

**Validation at startup.** Every value is parsed, type-checked and range-checked **once, before any work**. A service that starts with a mis-typed port and fails an hour later at the first request is not validating; it is discovering.

**Secrets** are values that grant access: passwords, tokens, API keys. They come from a secret store or the environment, never from a committed file, and they never appear in logs or error messages. A secret in a log is a secret that has to be rotated.

**What happens if you skip it.** Deployments that only work on one machine, a crash whose cause is unrelated to the failing line, and secrets in git history forever.

## D. Mental models and analogies

| Concept | Analogy | Where the analogy stops |
|---|---|---|
| Sources | layers of paint; later layers win | paint mixes; configuration replaces |
| Precedence | a chain of command: the nearer boss wins | the chain must be written down, or people argue about it |
| Validation at startup | inspecting passengers before boarding | and refusing the flight, not boarding and finding out mid-air |
| Defaults | the factory setting | an *implicit* default nobody wrote down is a hidden decision |
| Secrets | a key kept in a safe, not taped to the door | the safe is only as good as who can read the logs |

## E. Technical deep dive

**A resolver.** The clean implementation is one function: read every source, merge in precedence order, return a validated, typed object. Every consumer takes the object; no consumer reads the environment or the file. That single point of reading is what makes "which source won" answerable.

**Merging.** Precedence merges are shallow for scalars and need a decision for maps/lists: does a map merge key-by-key or replace wholesale? Both are defensible; the decision must be written in the contract and tested. A common bug: an env var sets one key of a map, and the code replaces the whole map instead of merging.

**Parsing is validation.** An environment variable is always a string. `"8080"` → 8080 is `int()`; a failure there is a validation failure, not a runtime surprise. Range checks (port 1–65535, timeouts > 0) and cross-field checks (if `TLS=true`, then cert paths are required) belong with the parse.

**Validation before side effects.** "Before work" has a mechanical meaning: before opening a socket, writing a file, connecting to a database, or starting a background worker. The test is a **marker**: a file the program would create if it got past validation. If invalid configuration is rejected and the marker does not exist, validation ran first.

**Redaction.** A redacting log formatter replaces known secret keys with `[REDACTED]` wherever an object is logged. It cannot protect a secret that is interpolated into a plain string, so the rule is *never* log the raw config object; log the redacted form.

**Common misconceptions.** (1) "Env overrides file" — only if every code path goes through one resolver. (2) "Parsing at use time is fine" — it moves the failure to an unrelated place. (3) "A default is safe because it works locally" — an implicit default is a decision with no author.

**Trade-offs.** More sources means more combination states to test (4 sources × 3 keys is not 4 + 3 tests; it is the full matrix). Fewer sources means fewer ways to override in an emergency. The test matrix is what makes the number of sources honest.

## F. Worked examples (guided)

### F1. Defaults → file → env, and who wins (L1, guided)

Verified in Python 3.12 (v1 example, kept):

```bash
cd "$(mktemp -d)"
printf '{"port": 8000, "debug": true}' > app.json
python - <<'EOF'
import json, os
defaults = {"port": 8000, "debug": False}
try:
    with open("app.json") as f: file_cfg = json.load(f)
except FileNotFoundError: file_cfg = {}
env_cfg = {"port": int(os.environ["APP_PORT"])} if "APP_PORT" in os.environ else {}
merged = defaults | file_cfg | env_cfg
print(merged)
EOF
APP_PORT=8081 python - <<'EOF'
import json, os
defaults = {"port": 8000, "debug": False}
file_cfg = json.load(open("app.json"))
env_cfg = {"port": int(os.environ["APP_PORT"])}
print(defaults | file_cfg | env_cfg)
EOF
```

Expected (verified):

```text
{'port': 8000, 'debug': True}
{'port': 8081, 'debug': True}
```

Why: the dictionary `|` operator merges left to right, so the rightmost source wins per key. Without `APP_PORT`, the file's `8000` beats the default; `debug` comes from the file. With `APP_PORT=8081`, the environment beats the file. The v1 comment "with APP_PORT=8081: {'port': 8081, 'debug': False}" assumed no file; with a file present the debug value is the file's. Record exactly what ran.

Variations: set `APP_PORT=abc` and the `int()` raises `ValueError` at startup — that is validation firing at the right time. Remove the file and the default wins. Add a CLI flag as a fourth merge step.

### F2. The full precedence matrix (L2)

For three keys and four sources, the test table has every *combination* of present sources. Build it as data, not as separate scripts:

```python
import itertools
SOURCES = ["default", "file", "env", "flag"]          # weakest → strongest
def resolve(present):
    value = "default"
    for s in SOURCES:
        if s in present:
            value = s
    return value
rows = []
for r in range(1, 5):
    for combo in itertools.combinations(SOURCES, r):
        rows.append((combo, resolve(combo)))
for combo, v in rows:
    print("+".join(combo), "->", v)
```

Expected: 15 combinations; each prints the strongest source present. `file+env+flag -> flag`, `env -> env`, and so on. This table is the contract: put it in a test and run it on every change. The bug to look for in real code is a path that skips a source — `env -> file` instead of `env` for one key.

Variations: separate keys with separate rules (one key env-only, one flag-only); a map key that must merge; a required key with no default (fails when absent).

### F3. Validation before side effects, proven with a marker (L2 → L3)

The right design is: **nothing that has a side effect runs before `validate` returns**. The marker goes *after* validation — and the lesson of this example is that the naive version of the exercise gets it wrong in a way that proves nothing.

```bash
cd "$(mktemp -d)"
printf 'import os, pathlib, sys
def validate(port):
    p = int(port)
    if not 1 <= p <= 65535:
        raise ValueError(f"port out of range: {p}")
    return p
port = validate(os.environ.get("PORT", "8000"))   # fail here, before any work
pathlib.Path("started.marker").write_text("")     # side effect only after validation
\
' > app.py
python app.py && echo "valid -> marker: $(ls started.marker)"
rm -f started.marker
PORT=abc python app.py 2>&1 | tail -1; echo "invalid -> marker: $(ls started.marker 2>/dev/null | wc -l)"
PORT=70000 python -c "import os; exec(open('app.py').read())" 2>&1 | tail -1
```

Expected (verified, WSL):

```text
valid -> marker: started.marker
ValueError: invalid literal for int() with base 10: 'abc'
invalid -> marker: 0
ValueError: port out of range: 70000
```

Why: with the write *before* `validate`, the invalid run still creates the marker (`invalid marker: 1` in a verified wrong version) and the proof is worthless. With the order reversed, the invalid runs stop with a `ValueError` and no marker exists. That ordering is the whole exercise; keep the marker in the *last* line of the setup, not scattered.

### F4. Redaction (L3)

```python
SECRET_KEYS = {"password", "api_key", "token"}
def redact(obj):
    return {k: "[REDACTED]" if k.lower() in SECRET_KEYS else v for k, v in obj.items()}
print(redact({"host": "db", "password": "hunter2", "api_key": "sk-1"}))
```

Expected: `{'host': 'db', 'password': '[REDACTED]', 'api_key': '[REDACTED]'}`. Why: whitelisting is impossible (new secret keys appear); a documented deny-list of key names plus a rule "never log the raw config" is the practical design. The residual risk is a secret nested one level deeper or embedded in a URL string — redaction is a safety net, not a guarantee.

## G. Real-world engineering applications

**Raccoon Coffee — verified (read-only, commit `fd61b11`, branch `master`).** The signature of this topic, in a real framework:
- `D:/racoon/backend/src/main.ts:15-27` — `bootstrap()` calls `validateConfig()` **before** `NestFactory.create`, and on `!config.ok` prints an aggregated report and exits with code 1 *without* starting the framework. The inline comment says exactly this: "Fail fast BEFORE Nest loads any module".
- `D:/racoon/backend/src/config/config.validation.ts:51` — `validateConfig(env = process.env)` takes the environment as a **parameter**, which is what makes the precedence matrix (F2) testable with a fake environment instead of the real process.
- `config.validation.ts:57-96` — errors are collected (JWT rules, `DATABASE_URL` shape) rather than thrown on the first one, so the operator sees every problem in one run.
- `main.ts:18` — warnings are *printed, not fatal*: a production-risk setting is made visible, and the choice to start anyway is explicit. That is the trade-off in E: fail on invalid, warn on risky.
This is the F3 ordering (validate, then side effects) at framework scale; `ensureUploadDir()` runs only after validation passed.

**AgroLedger — verified (read-only).** `backend/src/ai/ai.service.ts:107-112` reads `httpStatus` first and `status` second, and checks that the value is an integer in 100–599. That is the same "parse and validate one value at one boundary" discipline: a status from outside the process is untrusted and is checked before use. Not configuration, but the same decision point.

**Gawe — verified (read-only).** `backend/src/gawe/llm/backoff.py:28-30` declares `base_s` and `cap_s` as module constants and the docstring says they are "internal constants, not config". So Gawe *chose* not to make them configurable — a deliberate trade-off (fewer combination states to test), recorded in the topic page at `11-reliability-engineering/retry-backoff-and-jitter.md`. This topic's rule is not "everything must be configurable"; it is "every environment-dependent value must have one source and one precedence".

**Hypothetical.** A service that reads `PORT` in `main.ts` and again in `server.ts` will disagree one day. Illustrative.

## H. Guided practice

**T10-P1: one resolver, or two.** Find a service you have written. Grep for every read of one setting (`grep -rn "PORT\|process.env.PORT\|os.environ\[" src/`). Count the code paths. If more than one path reads it, write the two-line change that routes both through one resolver, and a test that sets the value in the environment and asserts the resolved value is what the environment said. Expected observation: most projects have one path; the exercise is to prove it, not assume it.

## I. Independent exercises

Retained unchanged from packet v1.

### Basic (L1)
- **E10.3 — Redaction.** Add a redacting log formatter for two secret keys and show a config dump with them masked.

### Intermediate (L2)
- **E10.1 — Precedence matrix.** Define a 4-level config (default, file, env, CLI flag) for three keys. Write the test table: for every nonempty subset of present levels, the expected effective value. Implement, run the full table.

### Advanced (L3)
- **E10.2 — Startup validation.** Add validation that rejects: non-integer port, port > 65535, empty required string. Prove invalid config fails before any side effect (no file created, no socket opened). Use a marker to prove it.

**Selfcheck contract (mechanically testable).** `tests/selfcheck.py` must run the precedence matrix table and assert every expected value; assert that a config with `port="abc"` produces a startup error and does not create the marker file; and assert that a logged config shows the secret mask and no secret value. Exit 1 on any mismatch.

## J. Solutions and explanations

See [phase-0-answers.md](phase-0-answers.md#t10). Read it only after attempting.

## K. Self-assessment

1. Why must precedence be written down, not just implemented?
2. What must happen before a service opens a socket?
3. How do you prove invalid config fails *before* a side effect?
4. Why are secrets not ordinary config?
5. What is an implicit default, and why is it dangerous?
6. **Scenario.** Production reads `DATABASE_URL` correctly but `DATABASE_POOL` is ignored. Give the three places you would look, in order.
7. **Scenario.** An operator pastes a log into a ticket and it contains `password=hunter2`. List what must happen, and in what order.

## L. Definition of done

- [ ] You have a written precedence contract and a matrix test covering every combination of sources.
- [ ] You have shown a resolver that parses and range-checks at startup, with a marker proving no side effect before validation.
- [ ] You have a redacting formatter, and can name the case it cannot catch (secrets inside free-form strings).
- [ ] You have checked one real project for the number of code paths that read one setting.
- [ ] A `tests/selfcheck.py` exists for the matrix, the marker, and the redaction contract and passes.
- [ ] The evidence is recorded on the topic page with pasted output and linked from the domain README.

> **Paste as evidence (topic page, Findings section)**
> Started: ____
> What I did: ____
> Command output (paste): ____
> What I got wrong: ____
> Status now: In Progress

## References

- Packet v1 source: [phase-0-foundations.md §10](../study-packets/phase-0-foundations.md#10-configuration-management).
- Raccoon Coffee evidence: `00-engineering-foundations/README.md` § Project Evidence; checkout `D:\racoon`.

*Curriculum v2 · moved from packet v1 on 2026-12-06 · retained: objective, sources/precedence/validation/secrets theory, 4-row traps table, the defaults→file→env example (with the file present, so the printed debug value is the file's), E10.1–E10.3, selfcheck contract, 5 self-test questions.*
