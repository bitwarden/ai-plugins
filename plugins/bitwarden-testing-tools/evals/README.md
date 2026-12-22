# Shared skill-trigger eval engine

`run_real_eval.py` is the one eval runner for every skill in this plugin. Each skill ships
only its own eval data — `trigger-eval.json` (the query set) and `baseline.json` (the last
known-good run) under `skills/<skill>/evals/`. There is no per-skill copy of the engine, so
an engine fix lands once and applies everywhere.

## Why a custom runner

The upstream `skill-creator` harness measures triggering by registering a temporary copy of
the skill under a UUID-suffixed name and watching whether the model invokes that exact name.
When the real plugin-registered skill is already installed in the test environment, the model
invokes the real one and the harness records a false negative. This runner instead inspects the
real `claude -p` stream for the target skill's own invocation (the exact match rule is under
_What it does_), ignoring unrelated session-init or workflow skills that may fire first.

## What it does

Spawns parallel `claude -p` subprocesses (one per query × run) via a process pool, parses the
streamed `stream-json` tool-use events, and counts a "trigger" only on a plugin-qualified
`Skill` invocation (`<plugin>:<skill>`) or a `Read` of the skill's own `SKILL.md` — never a
bare token substring elsewhere in a tool input. It prints per-query PASS/FAIL to stderr
and a JSON summary (with per-query trigger rates) to stdout.

Each subprocess is launched with `--allowedTools Skill Read` so the adversarial
should-not-trigger queries can't clone repos or run build/test toolchains, and runs in its
own session so the whole Node process tree is reaped as a group on trigger, completion, or
timeout — `--timeout` bounds anything that stalls.

## Arguments

- `--eval-set` (required) — path to the skill's `trigger-eval.json`.
- `--skill` — the target skill token. Omit it and the runner infers the token from the
  eval-set path (the eval file's grandparent directory is the skill directory), so a run from
  a skill's `evals/` dir needs no flag.
- `--plugin` — the plugin token that qualifies a `Skill` invocation (`<plugin>:<skill>`).
  Omit it and the runner infers it from the eval-set path (the plugin root is the eval file's
  great-great-grandparent directory), so a run from a skill's `evals/` dir needs no flag. Pass
  it explicitly when running the engine from a layout the path inference does not fit.
- `--runs-per-query` (default `3`) — samples per query; use `7` for a baseline.
- `--num-workers` (default `3`) — concurrency, and the memory knob. Each `claude -p`
  subprocess holds ~1GB while it runs, so raising this raises peak memory.
- `--timeout` (default `90`) — per-query wall-clock bound in seconds. An expiry is recorded as
  a non-trigger and warns on stderr, so a slow run is not silently read as a real failure.
- `--model` (default `claude-opus-4-8`) — pass the same model the baseline was recorded on so
  verdicts are comparable. Each `baseline.json` records its model in a top-level `model` field;
  match it. Four of the five current baselines were recorded on `claude-opus-4-8`, the model most
  users run. The `writing-manual-test-cases` baseline was recorded on `claude-opus-5-5`.

## Running

Requires Python 3.10+ and an authenticated `claude` CLI on `PATH`. The plugin must be installed
and enabled (`claude plugin install bitwarden-testing-tools@bitwarden-marketplace`), or every
query records a false non-trigger. The eval reads the installed copy, not this working tree, so
**reinstall after editing a skill** (uninstall + install) before running.

Run from the skill's `evals/` directory so the `--skill` and `--plugin` tokens are inferred:

```bash
cd skills/<skill>/evals
python3 ../../../evals/run_real_eval.py \
  --eval-set trigger-eval.json \
  --runs-per-query 7 \
  --num-workers 3 \
  --timeout 90 \
  --model claude-opus-4-8 \
  > result.json
```

A 20-query set at `--runs-per-query 7` is 140 `claude -p` invocations; with 3 workers it takes
several minutes. `--num-workers` is the memory knob (see _Arguments_). The two coverage skills
share trigger space, and so do `assessing-requirement-readiness` and `designing-test-plans`. After
a description change to either skill in a pair, re-run both evals in that pair to confirm neither
cannibalizes the other's triggers.

## Regression check

Run the eval before merging any change to a skill's `description`, then diff each query's
PASS/FAIL verdict, not the raw `trigger_rate` values (which are stochastic and flag sampling
noise):

```bash
project='{
  model, should_trigger_pass, should_not_trigger_pass,
  results: [.results[] | {query, should_trigger, pass: ((.trigger_rate >= 0.5) == .should_trigger)}]
}'
diff <(jq -S "$project" baseline.json) <(jq -S "$project" result.json)
```

Empty diff means no regression; a non-empty diff means a query flipped PASS↔FAIL (the changed
`pass` field names it). A baseline may _record_ a should-trigger query below threshold (see
below) — a run that leaves it there still diffs clean. If a new failure appears, fix the skill
`description` rather than the eval set — the eval set encodes intent, not implementation. If the
change is intentional, replace `baseline.json` with `result.json` and commit it alongside the
description change.

## Known below-threshold queries

- `assessing-requirement-readiness`: `is CL-1221 actually testable or is it hand-wavy`, 2/7 should-trigger on `claude-opus-4-8`. Too short and vague to route.
- `assessing-requirement-readiness`: `the autofill story we're refining next has a figma link and two lines of description. will that hold up or should I send it back to the PO now?`, 2/7 should-trigger on `claude-opus-4-8`. Names no Jira ticket, and the skill starts from a Jira story.
- `assessing-test-coverage`: `is the new CipherService.RestoreAsync path covered by any existing tests? I'm not asking you to add any — just tell me what's already there`, 1/7 should-trigger on `claude-opus-4-8`. Before this change it also scored 0/7 on the same model.
- `assessing-test-coverage`: `which behaviors of the passkey enrollment flow we just merged already have tests? permalinks if you can`, 1/7 should-trigger on `claude-opus-4-8`. A 14-run recheck scored 5/14 before this change and 6/14 after.
- `assessing-test-coverage`: `audit the current test coverage on the feat/cipher-key-rotation branch — I just want to see what exists, not recommendations`, 3/7 should-trigger on `claude-opus-4-8`. Before this change it scored 4/7 on the same model, on the threshold.
- `assessing-test-coverage`: `got the test plan for PM-39988 from designing-test-plans at ./designing-test-plans/PM-39988-plan.md. before anyone writes new cases, which of these do we already have that we should update instead?`, 2/7 should-trigger on `claude-opus-4-8`. Claude reads the plan file the query names instead of picking a skill.
- `assessing-test-coverage`: `PM-41861 and PM-42581 have the same title -- did we end up with two sets of Testmo cases for the same thing?`, 0/7 should-trigger on `claude-opus-4-8`. Also 0/7 on `claude-opus-5-5`; two Jira keys and a yes/no question read as something to answer directly.
- `writing-manual-test-cases`: `here are the ACs for the free-user health upgrade banner. write the manual test cases with Background, Given, When, Then`, 3/7 should-trigger on `claude-opus-5-5`. Recorded runs have scored it 1/7, 2/7, 5/7, and 3/7, so it moves around the threshold from run to run.

On `claude-opus-4-8` the `recommending-test-layers` baseline passes every query, 10/10 should-trigger and 10/10 should-not-trigger. The `assessing-test-coverage` baseline was re-recorded on 2026-10-29 with 28 queries. On that date the version before this change also scored below threshold on the RestoreAsync, passkey, and cipher-key-rotation queries on the same model, so those results come from the setup, not the skill change. The mechanism still allows a baseline to _record_ a should-trigger query below threshold and diff clean. If one drops below threshold on a future run, list it here rather than editing the eval set.

## Add evals for a new skill

No engine copy, no token to set:

1. Create `skills/<new-skill>/evals/trigger-eval.json` — a balanced set of should-trigger
   phrasings and should-not-trigger near-misses (`{"query": ..., "should_trigger": ...}`).
2. Record the first run as the baseline:
   ```bash
   cd skills/<new-skill>/evals
   python3 ../../../evals/run_real_eval.py --eval-set trigger-eval.json \
     --runs-per-query 7 --num-workers 3 --timeout 90 --model claude-opus-4-8 > baseline.json
   ```
   The runner writes the model into a top-level `"model"` field, so the baseline records the
   model it was measured on with no manual step.
3. If the skill has a should-trigger query recorded below threshold, add a line for it under
   _Known below-threshold queries_ above. No per-skill README — this one covers every skill.

## Behavior evals

<!-- cspell:ignore caffeinate -->

`writing-manual-test-cases/` holds behavior evals: each case runs the skill on a fixed input and
checks what it writes. A case folder has:

- `case.yaml`: case name, `scaffold_script`, and the expected outcome in plain words.
- `prompt.md`: a settings block (`allowed_tools`, `max_turns`, `timeout_seconds`) and the prompt.
- `files/`: the input the prompt names, such as `story.md` or `test-plan.md`.
- `place-files.sh`: copies `files/` into the run directory. Only `claude plugin eval --scaffold`
  calls it; the runner below copies `files/` itself.
- `graders/`: one rule per file. A `type: regex` grader checks the final reply with `pattern`,
  `flags`, and `match` (`contains` or `not_contains`). A `type: llm` grader needs judgement.

`claude plugin eval` reads this layout but cannot log in from its sandbox here (it stops with
`auth_failed`), so `writing-manual-test-cases/run_behavior_eval.py` runs the cases instead. It runs
each prompt through `claude -p` in a fresh temp directory with `--plugin-dir`,
`--permission-mode dontAsk`, the prompt's `allowed_tools` and `max_turns`, and `--setting-sources project,local`, so
no user settings, personal skills, installed plugins, or user CLAUDE.md load. Run it from a
separate terminal, not inside a Claude Code session, and keep the Mac awake: the timeout counts
only awake time, so a sleep stalls the run. Each run's timeout is the prompt's `timeout_seconds`
unless `--timeout` overrides it.

```bash
cd writing-manual-test-cases
caffeinate -i python3 -I run_behavior_eval.py --runs 3 --model claude-opus-5-5 \
  --out-dir <results dir>
```

`--case <name part>` runs one case. Each run writes `trace.jsonl`, `final.txt`, and `stderr.txt`
under `<results dir>/<case>/run-<n>/`. dontAsk denies the skill's writes to its plugin data
folder, so the reply carries both files. The runner scores the regex graders against `final.txt`
and writes each run's results to `regex_graders` in `summary.json`. The llm graders are scored by
hand from `final.txt`. A grader counts as passed when it passes in all 3 runs. Record the result in
`writing-manual-test-cases/behavior-baseline.md`.
