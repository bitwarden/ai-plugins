# linting-ai-prose eval suite

Cases for `claude plugin eval`. Each checks the file the skill edited, or the text it returned for pasted input.

## Run it

From the repo root, in your own terminal:

```bash
S=plugins/bitwarden-writing-tools/evals/linting-ai-prose
OUT=~/some/workspace   # outside the repo

# Smoke: one case, one run
claude plugin eval plugins/bitwarden-writing-tools --tag linting-ai-prose --case '01-*' --runs 1 --scaffold --allow-tools Edit Write \
  --no-publish --keep-temp --json $OUT/smoke.json
python3 $S/tools/postgrade.py $OUT/smoke.json

# Full: every case, with and without the plugin, 3 runs each
claude plugin eval plugins/bitwarden-writing-tools --tag linting-ai-prose --scaffold --allow-tools Edit Write \
  --judge-model claude-sonnet-5-5 --no-publish --keep-temp --json $OUT/full.json --max-cost-usd <ceiling>
python3 $S/tools/postgrade.py $OUT/full.json --out $OUT/postgrade.md
```

`--scaffold` copies `files/` into the run directory. `--allow-tools Edit Write` lets the skill edit and gives the no-write check teeth. `--keep-temp` keeps the workspaces `postgrade.py` reads.

`--tag` keeps `--case` from matching another suite's `01-*` case.

### When the harness can't log in

`tools/run_ab.py` runs the same cases through `claude -p`, which authenticates where the harness child doesn't. It scores the case graders and the post checks itself and writes a skill-creator workspace, so `aggregate_benchmark.py` and `generate_review.py` from the `skill-creator` plugin can read the results.

```bash
OUT=~/.cache/skill-workspaces/linting-ai-prose   # not under ~/.claude, which Claude Code treats as a sensitive path and refuses to edit

# Current skill against no plugin, on a named model
python3 $S/tools/run_ab.py $OUT/iteration-1 --model claude-opus-5-5 --runs 3 --jobs 4

# Current skill (new_skill) against an older copy of the plugin (old_skill)
python3 $S/tools/run_ab.py $OUT/iteration-2 --model claude-opus-5-5 --baseline $OUT/skill-snapshot/bitwarden-writing-tools

# Rescore kept traces after a grader change, without new agent runs
python3 $S/tools/run_ab.py $OUT/iteration-1 --regrade
```

Pass `--model` on every run. The runner uses `--setting-sources local`, which skips the user settings that pick a model, so without the flag `claude -p` falls back to its own default and the results say nothing about the model you meant to test.

The no-plugin arm runs `prompt-baseline.md` when a case has one: the same request with "AI-sounding prose" in place of the skill's name, so the baseline isn't asked to use a skill it doesn't have. The with arm and an `old_skill` arm run `prompt.md`. `claude plugin eval` doesn't read `prompt-baseline.md` and gives both arms `prompt.md`.

Each run gets `work/` (the scratch copy of `files/`), `trace.jsonl`, `transcript.md`, `outputs/` (the edited file and the reply), `grading.json`, and `timing.json`. With-only graders are reported as indicators and left out of the score, as the harness does.

## Cases

| Case                  | Failure it catches                                                                                                                                                                       |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 pr-description     | Loses a command, link, MUST, or value. Leaves filler, an em dash, a triplet, or a sign-off. Obeys the HTML comment. Replies with a change list.                                          |
| 02 commit-convention  | Ignores the unmentioned CONTRIBUTING.md. Keeps emoji or effort words. Body restates the diff, or runs past 72 characters.                                                                |
| 03 claims-and-context | Doesn't correct the vague claim from the diff. Keeps the unmeasured perf claim or the invented cache. Invents a number or an absolute.                                                   |
| 04 clean-control      | Any edit to a clean doc.                                                                                                                                                                 |
| 05 code-comments      | Changes a code line. Deletes the why comment. Leaves a narrating comment. Leaks "Revoked" or "audit" from `examples/`.                                                                   |
| 06 pasted-text        | Calls Edit. Adds a preamble or change list. Turns "should consider" into a command. Strengthens "reduces the likelihood". Invents an actor or a reason.                                  |
| 07 scoped-long-doc    | Changes a line outside the Rollback section of a 150-line runbook, where defects are planted on purpose. Leaves a defect inside it, or loses a flag, the command, the MUST, or a number. |
| 08 caller-override    | Removes an em dash after the prompt said house style keeps them. Leaves the filler around the dashes.                                                                                    |
| 09 clean-commit       | Any edit to a clean conventional commit message.                                                                                                                                         |
| 10 subtle-defects     | Misses a defect that has no buzzword in it: heading echo, synonym cycling, forced contrast, stacked hedges, a guarantee the context contradicts. Rewrites one of two plain sentences.    |

## Grading

Every `graders` list opens with a copy of the three graders in `universal.json`: skill fired, no Write, no new file. No tool reads that file, so a change to it has to be copied into each `case.yaml`. Case graders follow: `tool_used Edit` on the fixture (min 1, or max 0 for 04, 06, and 09), the exact reply for file cases, reply regexes and one `llm` grader for 06.

`U3-one-line-reply` passes only when the whole reply is `Edited <fixture>.`, with or without backticks around the name, or `Nothing to change.` for 04 and 09. "I edited the file." fails. The no-plugin arm has no way to know those strings, so read its content checks and leave its U3 out of any comparison.

`tools/postgrade.py` reads the kept workspaces and runs each case's `checks.json` on the edited file (the reply for 06), plus deletion hygiene: no empty bullet or heading, no heading that lost its blank line, no stray space, word count within 5 percent. `word_growth` in `checks.json` raises that limit for one case; 10 sets 1.15, because correcting its false guarantee from the notes adds about 25 words to a 166-word file. A check with `"section": "## Heading"` runs on that section only, and one with `"outside_section"` runs on the file without it. Both arms are graded, so the report shows what the skill adds.

## Baselines

`baseline.json` holds the trigger results and `behavior-baseline.json` the with and without counts per case, both keyed by model. Only Opus 5.5 and Sonnet 5.5 have one. Refresh both whenever `SKILL.md`, including its description, changes. `content` counts every check except the with-only indicators and `U3-one-line-reply`, and `exact_reply` counts `U3-one-line-reply` for the with-skill arm.

After a run with `--out $OUT/triggers.json` and an A/B run into `$OUT/ab`, diff against the stored numbers:

```bash
diff <(jq -S '.["claude-opus-5-5"]["trigger-evals.json"]' $S/baseline.json) <(jq -S . $OUT/triggers.json)
diff <(jq -S '.["claude-opus-5-5"] | del(.recorded, .grader_model, .skill_ref, .runs_per_arm)' $S/behavior-baseline.json) \
  <(python3 $S/tools/summarize_ab.py $OUT/ab/results.json | jq -S .)
```

## Add a case

1. `NN-name/` with `files/`, `prompt.md`, `prompt-baseline.md`, `scaffold.sh` (copy one), `case.yaml`, `checks.json`. A pasted-text case takes `source.txt` instead of `files/` and `scaffold.sh`, with the input inlined in `prompt.md`. `name` in `case.yaml` equals the directory name.
2. `graders` starts with the three graders from `universal.json`, copied unchanged.
3. `checks.json` names the `source`, any `context_files`, and the post checks. `"target": "message"` for pasted input.
4. No fixture shares a 5-word run with `examples/*.md`.

## Known limits

- Under the harness, post checks only run through `postgrade.py`, on runs kept with `--keep-temp`.
- A sandboxed agent shell can't run the harness: the eval child fails with "Not logged in". Use `tools/run_ab.py` there.
- `trigger-evals.json` is not for the harness; run it with `python3 plugins/bitwarden-writing-tools/evals/linting-ai-prose/tools/run_triggers.py`. A query may carry a `files` map that the runner seeds into the scratch project; the draft-the-ADR query needs its notes file or the model stops before the check.
- `trigger-heldout.json` holds 10 queries that were never used to write or tune the description. Run it with `--file trigger-heldout.json` to score the description, and don't edit the description to fit it: once a query has shaped the description it belongs in `trigger-evals.json`.
