# Changelog

All notable changes to the Bitwarden Testing Tools Plugin will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2026-12-17

### Added

- `writing-manual-test-cases` accepts a `designing-test-plans` plan as input. It writes one case for each manual or E2E row of the plan's Tests table, and none for other rows or for anything listed under Gaps. Every qualifying row still gets its case, and any dependency the plan does not state also goes under Gaps. An automated row with no assigned layer gets no case and is listed under Gaps, and so is each row of the plan's Excluded stories table, with its reason. When the user names a plan without a path, it uses the newest matching plan in the `designing-test-plans` data folder and says which file it used, or says none matched and ends.
- Trigger eval, trigger baseline, and behavior evals for `writing-manual-test-cases`, with behavior results from before and after this change.
- `evals/writing-manual-test-cases/run_behavior_eval.py` runs the behavior evals with each case's turn limit and timeout, and scores the rules a text match can decide (regex graders) from each run's reply. Graders that need judgement (llm graders) are still scored by hand.

### Changed

- `writing-manual-test-cases` runs in one pass and no longer stops to ask questions. What the input does not state goes under Gaps, which open by saying so when the input has no acceptance criteria. It writes no case whose expected outcome is listed under Gaps. From a bug report it writes cases only for the defect and adds no positive-control cases. When the report does not state the fixed behavior, a case asserts only that the defect no longer happens.
- `writing-manual-test-cases` writes cases from a story only for operations the story states. Other operations, such as view, edit, delete, or search, go under Gaps.
- `writing-manual-test-cases` lists as a gap only what an expected result depends on. The default tier and client in Background are not gaps, and the default client is the Web Vault when the input names none. A supplied scenario whose expected result depends on something the input does not state gets no case and is listed under Gaps.
- `writing-manual-test-cases` puts one action in each When line. Steps that lead up to it go in Given.
- `writing-manual-test-cases` sets Type and Automation Type from the plan's Method and Kind, and never sets Type to Smoke. When asked for Smoke cases, it says Smoke must be set in Testmo by a person.
- `writing-manual-test-cases` makes every case written without a plan Type Functional and Automation Type Not Automating (previously Regression and Ready to Automate). To put one in regression runs, a person changes its Type.
- `writing-manual-test-cases` saves timestamped `.txt` and Testmo CSV files under `${CLAUDE_PLUGIN_DATA}/writing-manual-test-cases/`, with no fallback folder.

## [2.0.0] - 2026-11-19

### Changed

- `assessing-test-coverage` step G checks Automation Type with `Bitwarden.TestmoValidator find-cases`, run by a bundled `find-cases.sh` against origin's default branch of a local `bitwarden/test` clone. It fetches origin and reads `origin/HEAD` through a detached worktree in the plugin's data folder, so the result never depends on what the clone has checked out. It needs the clone (`test` beside the current repo) and the .NET SDK, and no Testmo key. The 50-ID limit is gone. A `[Description]` that lists several IDs now matches each of them, as the Testmo validator already does, and `[TestCase(..., Description = "...")]` IDs are now found.

### Security

- `assessing-test-coverage` pre-approves writes only to its `coverage-reports` data folder, written literally because `${CLAUDE_PLUGIN_DATA}` is not expanded for `--plugin-dir` loads. A write anywhere else now asks first, so text from a PR, Jira, or Testmo cannot change the `find-cases` project before `dotnet run` builds it.
- `assessing-test-coverage` pre-approves only its bundled `find-cases.sh` for step G, not `dotnet run` or `git`. The script fixes the project to the `test-origin-head` worktree of a verified `bitwarden/test` clone, refuses a worktree path outside `~/.claude/plugins/data/bitwarden-testing-tools*/`, checks it out at origin's default branch, and accepts only numeric case IDs. Text from a PR, Jira, or Testmo cannot point the run at a different project or pass options such as `--property:RunCommand` or `-c core.sshCommand` to `dotnet run` or `git`, which wildcard `Bash` rules could not prevent.

### Removed

- The `bitwarden-test-automation` MCP server and its CI workflow. The `find-cases` command in `bitwarden/test` replaces it. This is a breaking change: the `find_automated_cases` tool is gone, and step G now needs a local clone and the .NET SDK.

## [1.5.1] - 2026-11-17

### Fixed

- The `bitwarden-test-automation` MCP server starts on Windows. It used to launch through `bash`, which on Windows with WSL installed runs the WSL launcher instead of Git Bash, so the server exited at launch. It now launches through `node` and a `launch.mjs` script that runs the same install, build, and start steps on macOS, Linux, and Windows. The build no longer runs `chmod`, which Windows lacks.

## [1.5.0] - 2026-10-30

### Added

- `bitwarden-test-automation` MCP server, bundled at `mcp/bitwarden-test-automation-mcp-server/`. Its one tool, `find_automated_cases`, takes Testmo case IDs and reports which are automated in `bitwarden/test`, with the file, line, platform, and whether the test is ignored or has a KnownBug. It reads the repo through the user's `gh` login, needs no Testmo key, and refuses to start when `NODE_TLS_REJECT_UNAUTHORIZED` is `0`.
- `assessing-test-coverage`: for a story, reviews the existing Testmo cases in the story's client folders and New Release, and recommends retire or update for each case the story changes, with the AC or plan item behind each recommendation. Retiring means setting the case to Retired and leaving it in place with a note. Checks each case's Automation Type against the `[Description]` IDs in code, using the Testmo validator's rules. Lists possible duplicates, cases owned by other teams, and plan overlap when a plan is given. Adds a Testmo section after the existing Coverage and Gaps sections. Reads Testmo through Testmo's official MCP server in read-only mode.
- `assessing-test-coverage` excludes Retired cases by reading the case states first and sending every other state in each case search.
- `assessing-test-coverage` blocks `curl`, `wget`, WebFetch, and `.env` file reads while it runs, and reads Testmo only through the `testmo` MCP server.
- `assessing-test-coverage` uses the newest saved `designing-test-plans` plan for the story when no plan path is given, and names the file in its report.
- `designing-test-plans` runs `assessing-test-coverage` with the saved plan when the request also asks about existing tests or Testmo cases.

### Changed

- `assessing-test-coverage` runs as a forked skill and no longer stops to ask the user mid-run. When the team or client is unclear, or a repo can't be read, it records that in its report and in the text it returns.

## [1.4.0] - 2026-10-28

### Added

- `setting-up-regression-runs` skill: sets up the QA manual regression runs for a release. It holds the `partial` and `full` release profiles and the regression run specs, and hands the chosen profile's specs to `bitwarden-testmo-tools`' `creating-test-runs` skill, which creates the runs. Moved from `bitwarden-testmo-tools` so that plugin keeps only general Testmo tooling, per the component placement guidelines for vendor integrations.

## [1.3.0] - 2026-10-21

### Added

- `assessing-requirement-readiness` skill: judges whether a Jira story is ready to build and test, and returns READY or NOT READY with the gaps to fix. Given an epic, it judges each child story.
- `designing-test-plans` skill: builds a test plan from a READY story, or from an epic's READY child stories, mapping each test to its acceptance criterion with its layer, test kind, and method (automated or manual).
- Trigger evals and baselines for both skills.

## [1.2.0] - 2026-09-14

### Added

- `recommending-test-layers` skill: a forward-looking counterpart to `assessing-test-coverage`. From a Jira key, Testmo CSV, an `assessing-test-coverage` report, a PR, or a feature description, it recommends which tests a change needs and at which layer each belongs, following minimumCD's testing model, and writes a markdown recommendation report under `${CLAUDE_PLUGIN_DATA}/recommending-test-layers/`. Its trigger-eval set runs on the shared harness, and its description is scoped so it does not cannibalize the sibling `assessing-test-coverage` skill's triggers; passes 10/10 should-trigger and 10/10 should-not-trigger on `claude-opus-4-8`. See the plugin README for details.

### Changed

- Replaced `assessing-test-coverage`'s bespoke eval runner with a single shared engine at `evals/run_real_eval.py` and a shared `evals/README.md`. Each skill's `evals/` directory now holds only its data (`trigger-eval.json` and `baseline.json`), so adding evals for a new skill no longer copies the engine. The runner records its model in the summary's `model` field and defaults to `claude-opus-4-8`, so the regression check fails a baseline recorded on a different model. Re-recorded `assessing-test-coverage`'s baseline on `claude-opus-4-8` (10/10 should-trigger, 10/10 should-not-trigger).

## [1.1.0] - 2026-08-12

### Added

- `writing-manual-test-cases` skill: authors new manual Gherkin test cases from a Jira ticket, PR, or feature description and delivers a paired `.txt` and Testmo-importable `.csv` under `${CLAUDE_PLUGIN_DATA}/writing-manual-test-cases/`, keeping generated files out of the repo under test so they cannot be committed by accident. Ported from the `bitwarden/test` repository so it is available org-wide rather than only to that repo's contributors. See the plugin README for details.

### Changed

- Ported skill standardizes the Automation Type for `Functional` cases on `Not Automating`. The original skill named both `None` and `Not Automating` in different sections, which produced inconsistent CSV exports between runs.

## [1.0.0] - 2026-07-24

### Added

- Initial release of the `bitwarden-testing-tools` plugin.
- `assessing-test-coverage` skill: an evidence-grounded inventory of what a change is already tested by. See the plugin README for details.
