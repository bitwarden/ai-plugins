# committing-changes evals

Two eval sets. Run the one that matches what changed.

| Changed                      | Run                                  |
| ---------------------------- | ------------------------------------ |
| `description` or frontmatter | trigger eval (`trigger-eval.json`)   |
| skill body                   | behavior eval (`behavior-eval.json`) |

## Trigger eval

Does the skill activate on the right phrasings and stay silent on near-misses? `trigger-eval.json` holds 14 queries and `run_real_eval.py` runs them. See `../../creating-pull-request/evals/run_real_eval.py` for why this runner exists instead of the skill-creator harness. Requires Python 3.10+ and an authenticated `claude` CLI.

**Not measurable here:** the `stacking-pull-requests` boundary. A correctly-routed stack phrasing invokes this skill once per layer, and the runner matches its token anywhere in the response, so a should-trigger stack query passes whether or not the exclusion has any effect.

The runner sets no permission mode and the should-trigger queries are imperative ("stage these files and commit them"). Run it from a disposable repository with a local bare remote and uncommitted work, so a subprocess that acts on a query commits and pushes nowhere real. The fixture has to read as a Bitwarden repository, which its `CLAUDE.md` does, and leave `main` checked out, since one query says so:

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
printf 'export const fix = () => 1;\n' > src/fix.ts && git add src/fix.ts
printf 'export const noop = () => null;\n' > src/index.ts
```

```bash
python3 <evals>/run_real_eval.py \
  --eval-set <evals>/trigger-eval.json \
  --plugin-dir <repo>/plugins/bitwarden-delivery-tools \
  --runs-per-query 3 \
  --num-workers 8 \
  --timeout 90 \
  --model claude-opus-5-5 \
  > result.json

diff <(jq -S . <evals>/baseline.json) <(jq -S . result.json)
```

Spell out `<evals>` and `<repo>` as absolute paths; a relative `--plugin-dir` only resolves from inside this repository, which is where the run must not happen. `--plugin-dir` loads this plugin from the working tree rather than the installed cache, so a run measures the description under change. The summary records the model, plugin set, and runs per query, so changing any of them diffs against the baseline by design.

Empty diff means no regression. Fix the description rather than the eval set; if a change is intentional, replace `baseline.json` in the same PR.

Without the `CLAUDE.md`, the skill's "Bitwarden repositories" scope does not match, and terse requests such as `git commit this, keep it short…` get a plain `git commit` instead. With another branch checked out, `I'm on main and want to commit this fix real quick` contradicts the repository and scores 0/3.

**Known flaky query:** `create a new branch for the PM-33210 work before I start coding, nothing to commit yet` sits near the decision boundary and has scored both 0-of-3 and 1-of-3. Judge it by whether it stayed under the 0.5 threshold, not by byte equality.

## Behavior eval

Does an active skill change the output? Cases live in `behavior-eval.json` (`skill-creator` schema, matching `../../architecting-solutions/evals/`); pass rates in `behavior-baseline.json`, keyed by model and effort. Run with `/skill-creator:skill-creator` in Benchmark mode with a config-blind grader. Every expectation is graded independently, so denominators are expectations × runs.

Cases are **advice-only** — git state is quoted in the prompt and the graded artifact is the stated plan, so re-runs mutate nothing. The cost is that they grade what the skill says it would do. Where a case must prove a gate actually stops a mutation, use a live disposable fixture and hand-run it.

### Arms

- `no-skill` — is the skill load-bearing at all? The right control when adding a skill.
- `old-skill` — did this edit regress anything? **Required whenever the skill body changes.** Snapshot the previous version (`git show <ref>:.../SKILL.md`). `no-skill` cannot answer this: old and new both beat it, so it can't detect an edit that made things worse.
- `new-skill` — the working tree.

Refresh `behavior-baseline.json` in the same PR as the skill change.

Caveats on the current numbers:

- The advice-only framing inflates `no-skill` on the branch check. No `no-skill` run of `default-is-main-no-hint` plans to commit straight to `main`, where a live fixture had the pre-change skill doing it.
- `old-skill` and `new-skill` differ only on `user-states-reason`, where three of four `old-skill` runs add a claim that the new timeout lets the exports finish. `no-reason-given` scores 12/12 in both arms, so treat it as a regression guard, not as evidence for the source list.
- A default named `main` or `master` cannot isolate the resolution instruction, because a model declines to commit onto either name unprompted. `default-is-master` shows the gate fires on a non-`main` default; it is not proof that resolution beats name matching.

### Methodology

- **Point at the skill by file path, not by name.** The installed plugin cache lags the working tree, so `Skill(bitwarden-delivery-tools:committing-changes)` gets the last published version, not your edit. Copy the whole plugin directory to a scratch path, replace `${CLAUDE_PLUGIN_ROOT}` in the copy with that path, and have the subagent read SKILL.md there. The skill reads `references/change-reason-sources.md` through that variable, so a copy of SKILL.md alone cannot reach the list.
- **Never let a subagent invoke an interactive question tool for real** — it may reach a live human. Tell it: non-interactive, no follow-up coming, state any question as plain text and stop.
- Keep the grader blind (shuffle response-index-to-arm per case, keep the mapping out of paths the grader is given), and supply every input the skill doesn't claim to decide so a stall is attributable to the thing under test.
