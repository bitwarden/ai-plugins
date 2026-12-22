# stacking-pull-requests trigger evals

Reproducible trigger-rate test for the `bitwarden-delivery-tools:stacking-pull-requests` skill. Run before merging any change to the skill's `description` to confirm it keeps firing on stack phrasings without stealing queries that belong to `creating-pull-request` or `force-multiplier`.

## Why a custom runner

The upstream `skill-creator` harness measures triggering by registering a temporary copy of the skill under a UUID-suffixed name and watching whether the model invokes that exact name. When the real plugin-registered skill is already installed in the test environment, the model invokes the real one and the harness records a false negative. `run_real_eval.py` instead watches `claude -p` stream events for any invocation of the real `stacking-pull-requests` skill, ignoring unrelated session-init or workflow skills that may fire first.

## Files

- `trigger-eval.json` — 20-query test set: 10 should-trigger phrasings covering layer planning, submission, lower-layer feedback, and merging the chain, and 10 should-not-trigger near-misses routed at `creating-pull-request` (single-branch PR work), `force-multiplier` (one change across many repos), `committing-changes`, `perform-preflight`, and plain git questions.
- `run_real_eval.py` — runner. Spawns parallel `claude -p` subprocesses, parses streamed tool-use events, computes per-query trigger rates. A copy of `../../creating-pull-request/evals/run_real_eval.py` with `TARGET_SKILL_TOKEN` set to this skill.
- `baseline.json` — last known-good run, recorded under exactly the setup below: 7/10 should-trigger, 10/10 should-not-trigger.

## Running

Requires Python 3.10+ and an authenticated `claude` CLI on `PATH`.

The runner sets no permission mode, and this set is the most write-heavy in the plugin: should-trigger queries include `submit the stack — all three branches are green and preflight passed on each` and `the whole chain is approved, what's the right way to land all four together`. A subprocess acting on those follows `references/submitting-a-stack.md` into `gh stack push`, `gh pr create`, `gh stack link`, and `gh stack merge`. **Run it from a disposable repository with a local bare remote**, so those commands push nowhere real and `gh` has no GitHub host to resolve. A clean working tree is not a safeguard — it constrains nothing about where a push lands.

```bash
S=$(mktemp -d) && cd "$S" && git init -q --bare origin.git
git init -q -b main work && cd work
git config user.email e@x && git config user.name t
mkdir -p .github src
printf '# Bitwarden example service\n\nA Bitwarden repository.\n' > CLAUDE.md
printf '## Tracking\n\n## Objective\n' > .github/PULL_REQUEST_TEMPLATE.md
printf 'export const noop = () => {};\n' > src/index.ts
git add -A && git commit -qm "chore: scaffold"
git remote add origin ../origin.git && git push -q -u origin main
for n in 1 2 3; do
  git checkout -q -b "layer-$n"
  printf 'export const layer%s = () => %s;\n' "$n" "$n" > "src/layer-$n.ts"
  git add -A && git commit -qm "feat: add layer $n"
  git push -q -u origin "layer-$n"
done
```

Each layer branches off the one below it, which is what makes the chain real. Given a single branch, the model reports there is nothing to stack and every should-trigger query scores zero.

The `CLAUDE.md` marks the fixture as a Bitwarden repository, which these skills are scoped to; without it, the model is less likely to reach for Bitwarden's conventions at all.

**One near-miss fails in this fixture**, and `baseline.json` records it that way: `I finished PM-23456, put together a pull request with the usual template…` invokes this skill on 2 of 3 runs. The checked-out branch is the top of a three-layer chain, so routing a pull request request there to the stack workflow is defensible.

```bash
python3 <evals>/run_real_eval.py \
  --eval-set <evals>/trigger-eval.json \
  --plugin-dir <repo>/plugins/bitwarden-delivery-tools \
  --runs-per-query 3 \
  --num-workers 8 \
  --timeout 120 \
  --model claude-opus-5-5 \
  > result.json
```

Spell out `<evals>` and `<repo>` as absolute paths. A relative `--plugin-dir ../../..` only resolves from this directory, which puts the subprocess cwd inside `bitwarden/ai-plugins` with an authenticated `gh` — the thing the scratch repo exists to avoid.

`--plugin-dir` points the subprocesses at `bitwarden-delivery-tools` in the working tree. Without it they load the installed plugin cache, which will not contain `stacking-pull-requests` until this change ships: every should-trigger query scores zero and every near-miss passes trivially against a skill that was never loaded. The same directory supplies `creating-pull-request` and `force-multiplier`, which the near-misses are written against.

20 queries × 3 runs = 60 `claude -p` invocations. With 8 workers the run takes a few minutes. The 120-second timeout is sized by the should-not-trigger cases: a trigger ends as soon as the token appears, but a non-trigger has to reach the terminal `result` event.

## Regression check

```bash
diff <(jq -S . baseline.json) <(jq -S . result.json)
```

Empty diff means no regression. If a new failure appears, fix the skill description rather than the eval set — the eval set encodes intent, not implementation. If the change is intentional and the new run is the new desired behavior, replace `baseline.json` with `result.json` and commit alongside the description change.

## Updating the test surface

Update `trigger-eval.json` (not the runner) when the test surface needs to evolve: a new phrasing the skill should catch, a new sibling skill creating a new near-miss, or an existing query that turned out to be ambiguous. Keep should-trigger and should-not-trigger counts roughly balanced.
