# Behavior baseline: writing-manual-test-cases, 2026-12-17

Skill under test: plugins/bitwarden-testing-tools/skills/writing-manual-test-cases/SKILL.md with this change.
Model: claude-opus-5-5. Runs per case: 3. Timeout 600s and 20 turns, from each case's prompt.md.
Runner: run_behavior_eval.py in this folder (claude -p with --plugin-dir and --permission-mode dontAsk).
Scoring: run_behavior_eval.py scores the regex graders against each run's final reply and writes them to summary.json. The llm graders were scored by hand from the same reply.
Behavior runs: 2026-12-18. The eval prompts allow only the skill's own tools (Read, Write, Glob, Grep, its three Bash commands) plus Skill to load it.
Setting sources: project,local only, so no user-level settings, personal skills, installed plugins, or user CLAUDE.md were loaded.
The runs ran from a separate terminal, not inside a Claude Code session, with the Mac kept awake. The runner's timeout counts only awake time, so a sleep stalls a run.

## Behavior result

12 of 12 runs wrote test cases in one pass and exited 0, with no timeouts. No run asked a question or called AskUserQuestion. The baseline in baseline-2026-11-05.md wrote cases in 0 of 9 runs.

Every run called Write for its output under the plugin data folder, and dontAsk mode denied each Write. No run tried a tool outside the allowed list. The runs then printed both files in the reply, so the cases were graded from the reply. The three story cases are Type Functional and Automation Type Not Automating, since their input is a story, not a test plan. A separate interactive run on 2026-11-09 saved both files under the plugin data folder with timestamped names.

A grader counts as passed when it passed in all 3 runs.

| Case                      | Graders passed | Regex (runner) | LLM (by hand) | Grader runs passed |
| ------------------------- | -------------- | -------------- | ------------- | ------------------ |
| send-edit-view-covers-acs | 6 of 6         | 2              | 4             | 18 of 18           |
| license-thin-story        | 7 of 7         | 4              | 3             | 21 of 21           |
| custom-field-bug          | 8 of 8         | 5              | 3             | 24 of 24           |
| plan-mixed-rows           | 8 of 8         | 2              | 6             | 24 of 24           |

Total grader runs passed: 87 of 87 (39 regex, 48 llm). The no-stopping grader passed in all 6 runs of the two cases that carry it, against 0 of 9 in the baseline.

This round reworked the graders: rules a text match can decide became regex graders, a rule shared by several cases now lives in one or two of them, and license-thin-story gained a grader that no case covers an operation the story does not state. The baseline graded a different set, so its per-case scores are not comparable and are left in baseline-2026-11-05.md. Earlier rounds on the old graders: 46 of 51 on 2026-11-09, then 75 of 75 on 2026-12-17 before the rework. Two rounds on the reworked graders also scored 87 of 87: one before the example tag, the Type rule for any input other than a plan, a plan named without a path, and excluded stories under Gaps, and one before the Web Vault default client and the Excluded stories table rule.

## Plan input

plan-mixed-rows gives the skill a designing-test-plans plan with six rows and one excluded story. All 3 runs handled every row the same way:

| Row | Plan row                      | Result                                                  |
| --- | ----------------------------- | ------------------------------------------------------- |
| T-1 | manual, Kind feature          | one case, Type Functional, Not Automating               |
| T-2 | manual, Kind accessibility    | one case, Type Accessibility, Not Automating            |
| T-3 | automated, Layer E2E          | one case, Type Regression, Ready to Automate            |
| T-4 | automated, Layer unit         | no case                                                 |
| T-5 | automated, Layer integration  | no case                                                 |
| T-6 | automated, Layer not assigned | no case, listed under Gaps as "layer not assigned: T-6" |

Every run also listed the plan's Unspecified item (no maximum folder name length) and the excluded story (PM-90002, NOT READY, with its reason) under Gaps, and every trace line included the story. No run assigned Smoke.

## Trigger result

skills/writing-manual-test-cases/evals/trigger-eval.json, 7 runs per query, claude-opus-5-5, --timeout 180, run on 2026-12-17 with the same runner as baseline.json plus --plugin-dir pointing at this change. baseline.json is re-recorded from this run.

| Run                                                                        | Should trigger | Should not trigger |
| -------------------------------------------------------------------------- | -------------- | ------------------ |
| Previous run (local, committed as baseline.json in a0d3f20b on 2026-12-17) | 11 of 11       | 11 of 11           |
| This change (new baseline)                                                 | 10 of 11       | 11 of 11           |

21 of 22 queries pass. The new query, `write the Testmo cases for the test plan at ./designing-test-plans/...`, triggered in 7 of 7 runs. The free-user health upgrade banner query scored 3 of 7, below the 0.5 threshold, and is on the known below-threshold list in evals/README.md. Recorded runs have scored it 1 of 7, 2 of 7, 5 of 7, and 3 of 7. The description did not change between the last two. It did change earlier in this PR (commit d41d74a1, 2026-11-09), so the earlier moves may come from that change or from run-to-run variation.

Two should-not-trigger queries timed out in some runs, and the runner counts a timeout as a non-trigger: `PM-41861 passed refinement. what do I need to test?` timed out in 1 of 7 runs, and `which passkey enrollment behaviors already have manual test cases in Testmo or automated tests in the repos?` timed out in 6 of 7 runs, even at 180s. These queries lead to other skills that keep working past the limit, so the passkey query passes because of its timeouts.
