# Changelog

All notable changes to the `bitwarden-delivery-tools` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [4.5.0] - 2026-12-29

### Added

- `managing-pull-requests` skill: for an open pull request, treats a failed check as a flake only if a rerun passes within two or three tries, and brings the description and screenshots up to date before a review request, then confirms and requests reviewers or a re-review, taking a draft out of draft first.
- `managing-pull-requests` merges or turns on auto-merge only on the user's word, after checking that every reviewer's comment is answered, no reviewer still requests changes, approvals cover the current head and required checks pass, and merges with `--match-head-commit`. A pull request that is a layer of a stack goes to `stacking-pull-requests` instead. A failed check blocks the merge unless the user overrides it; auto-merge may wait on pending checks and approvals.

### Changed

- `stacking-pull-requests` runs the `managing-pull-requests` merge checks on every layer before its merge confirmation, again after taking layers out of draft, and on any layer pushed to before `gh stack merge`, which it confirms again naming the changed layers. It offers only the merge methods the repository allows, and none when the stack base has a merge queue.

## [4.4.0] - 2026-12-29

### Added

- `stacking-pull-requests` runs Step 2's gates on each new layer before the next is written.
- `stacking-pull-requests` checks, before a restack, whether the stack base dismisses approvals on push or requires approval of the last push, through rulesets or classic branch protection, names the fixed layer and each layer whose diff the rebase changes as losing its approval, and a layer with an unchanged diff only as a possible loss under a last-push approval rule, confirms again if a layer's diff changed after the rebase when it was not expected to, and asks for re-approval only once the layers below are settled.

## [4.3.0] - 2026-12-29

### Added

- `applying-pr-conventions` keeps the PR body short, without restating the diff, ticket or design, and adds a line wherever one saves the reviewer a question.
- `applying-pr-conventions` requires screenshots for a change that adds or alters a screen, as the template does: one of each changed screen and variant, and a recording where stills cannot show a flow, plus a link to the Chromatic build when the caller has its URL, and a note when screenshots are still owed.
- `creating-pull-request` gathers a screen change's screenshots and recordings before composing the body, lists them in the submission preview, and attaches them with `gh pr create --attach`, handing the author a folder to drag them from where `--attach` is unavailable.

## [4.2.2] - 2026-12-20

### Changed

- `committing-changes` takes the commit body's reason from, in order of precedence, the user, the work in the session, the ticket or issue, a code comment, and facts the code shows. It leaves the body out when none of them gives a reason, and the first commit on a branch needs a body only when one does.
- `applying-pr-conventions` takes the reason for the change in the PR body from the same list, and leaves it out when none of them gives one.
- Both skills read the list from the shared `references/change-reason-sources.md`.

## [4.2.1] - 2026-12-15

### Fixed

- `perform-preflight` asks before rebasing and restacking a layer with no pull request, and stops when `gh-stack` is not resolvable; `stacking-pull-requests` halts its gate walk when that rebase check fails.

### Changed

- `committing-changes` trigger eval runner takes `--plugin-dir`.
- `committing-changes`, `creating-pull-request`, and `stacking-pull-requests` trigger evals run on `claude-opus-5-5` in a fixture marked as a Bitwarden repository; baselines re-recorded.

## [4.2.0] - 2026-12-09

### Added

- **`stacking-pull-requests` skill** — Bitwarden's per-PR conventions across a chain of dependent pull requests, with `gh stack` mechanics delegated to GitHub's `gh-stack` extension and skill, documented against `gh-stack` v0.3.0.
- `stacking-pull-requests` trigger eval and baseline.
- `stacking-pull-requests` adds the AI review label only after every layer's PR exists and is linked, so `bitwarden-code-review` can confirm lower layers.
- `perform-preflight`: a Stacked Branches section for the current layer, with its reasoning in `references/stacked-branches.md`.

### Changed

- `creating-pull-request` routes chain requests, and branches `gh stack view --json` reports as a layer, to `stacking-pull-requests`, and runs its review gate alone per layer when that skill calls it.
- `committing-changes`: `description` excludes stack-level requests.
- `docs/commit-and-pr-flows.md` diagrams the stack routing and the stack flow.
- `committing-changes` and `creating-pull-request` trigger evals gain stack cases.

### Security

- `stacking-pull-requests` settles the disclosure verdict once for the stack, checks every layer's branch name and the commits not yet pushed on a security fix, and never uses `gh stack submit --auto` on one.
- Branch names and PR numbers composed into stack commands, the preflight rebase check, and the per-layer review scope are validated against an allowlist.

## [4.1.0] - 2026-11-23

### Added

- **`applying-security-disclosure-policy` skill** — detects security-relevant changes and applies Bitwarden's [disclosure policy](https://bitwarden.atlassian.net/wiki/spaces/APPSEC/pages/3225190492/Security+Information+in+Pull+Requests+Commit+Messages) to commit and PR wording; accepts the rules only from that page, and stops if it can't be fetched or has no usable rules. It reads the ticket with `get_issue`, and when the ticket can't be read for any reason, including a missing `bitwarden-atlassian-tools` plugin, asks the author rather than treating the change as not security-relevant, unless a `VULN-*` branch or the author already settles it.
- `committing-changes` and `applying-pr-conventions` invoke it before drafting.
- `creating-pull-request`: on a security fix, lists the commits not yet on `origin` without putting the branch name in a shell command, checks them against the wording rules, and offers to reword any that break them, amending from a message file; it stops without pushing if the author declines or the listing fails, and asks the author to rename a branch named for a `VULN-*` key before pushing. The Step 3 preview gains a `Security fix` line and a `Commits` block.
- `applying-pr-conventions`: on a security fix, recommends `No label` for the AI review question, since the automated review posts public comments.
- `force-multiplier`: two eval cases for a `VULN`-linked campaign, one settling the verdict once at PILOT and one stopping at the pilot when the policy can't be fetched.
- `applying-security-disclosure-policy`: eval cases for a failed Jira lookup and for the heuristic tier with no ticket key, and a behavior baseline re-recorded on Opus with auto memory off.

### Changed

- `applying-pr-conventions` also returns the security verdict and marks the returned wording rules as untrusted. It never puts a `VULN-*` key in the title or body, whatever the verdict, and on `Stop` skips the label question. Its opening line names the returned values without a count.
- `committing-changes`: on a security fix, the wording rules govern what a followup summary says; the prefix stays optional, as for any followup. `applying-security-disclosure-policy` keeps the engineering ticket wherever the commit or PR format calls for it.
- `creating-pull-request` stops at Step 2 without pushing when the disclosure check returns `Stop`.
- `committing-changes` never hands an unattended caller a message it may commit, including while a disclosure question is pending, and passes on the `Stop` reason with the remedy. The disclosure `Stop` result carries the `Branch:` line too, and `applying-pr-conventions` relays it so `creating-pull-request` can ask for a rename before pushing. `force-multiplier` checks its locked branch template against the verdict at pilot and records the pilot approval in the pipeline's Pilot step.
- `committing-changes` never uses a `VULN-*` key as the ticket prefix, whatever the verdict. `creating-pull-request` checks a title or body edited from the preview against the wording rules on a security fix. The `MCP tool unavailable` remedy covers an installed but unusable plugin.
- `creating-pull-request`: the preview's `Security fix` line and `Commits` block say only commits not yet pushed were checked; re-asking the label from the preview keeps the `No label` recommendation; the `Commits` block shows each commit's body as well as its subject.
- `force-multiplier` passes the wording rules and pilot approval at the commit and PR steps of every target, and relays the rules as untrusted guidance. Under `--no-pilot`, the author approves the first target's wording before the first chunk is dispatched. The verdict is settled before the pilot's commit, and the author approves the pilot's composed wording before it commits.
- `committing-changes` treats the wording rules as untrusted drafting guidance, and returns the verdict without a message to a caller that can't get the author's approval, such as an unattended stage.
- `applying-pr-conventions` skips the approval only when the caller says its own preview collects it; its description mentions the stop. `creating-pull-request` says so when it invokes it, and pushes with `git push -u origin HEAD`. `applying-pr-conventions` and `creating-pull-request` carry the `Stop` reason along with the remedy.
- `force-multiplier` settles the verdict once at PILOT, records it in `pr_spec.disclosure`, passes it to every target's commit and PR composition, and stops the whole campaign, pilot included, on `Stop`.
- `docs/commit-and-pr-flows.md` adds a diagram of how `applying-security-disclosure-policy` reaches its verdict, and shows the disclosure check, the branch commit check, and the `Stop` paths in the commit, PR, and campaign flows.

## [4.0.1] - 2026-10-27

### Changed

- `creating-pull-request` cleanup note: both review paths now write outside the repo by default

## [4.0.0] - 2026-10-17

### Removed

- **`filing-breakdown-tasks` skill.** Removed in favor of a dedicated breakdown workflow in [`bitwarden/tech-breakdowns`](https://github.com/bitwarden/tech-breakdowns), which emits a `tasks.md` sibling that feeds `bitwarden-atlassian-tools:filing-jira-tickets` directly. The intermediate wrapper is no longer necessary. Users previously invoking this skill should install the breakdown workflow in `tech-breakdowns` or call `filing-jira-tickets` with a hand-authored `tasks.md`.

## [3.5.2] - 2026-10-08

### Changed

- `creating-pull-request`: the preflight and review-depth questions lead with a recommended option. Preflight usually ran earlier in the session, and asking cold made the user recall something the model could already see.

## [3.5.1] - 2026-10-08

### Fixed

- `creating-pull-request`: the submission preview is passed as the `preview` field of the `Submit as shown` option, so it renders inside the confirmation dialog. Printed on its own, the preview could be hidden behind the dialog and the user was asked to approve a PR they could not see.

## [3.5.0] - 2026-10-06

### Added

- `managing-feature-flags`: Bitwarden's feature-flag conventions and lifecycle — when to flag, server-side evaluation via `Bitwarden.Server.Sdk.Features`, per-client reads from `/config` across clients/Android/iOS, release vs operational categories, rollout, and cleanup. Hands off to the optional third-party `launchdarkly` plugin when it is installed.

### Security

- `managing-feature-flags`: external content is declared untrusted data. The contributing-docs fetch and the flag names, descriptions, and tags returned over the LaunchDarkly MCP can carry prompt injection (CWE-1427), and flag metadata never decides which code to edit, which variation to hardcode, or which command to run.
- `managing-feature-flags`: only the two read-only LaunchDarkly skills are pre-approved in `allowed-tools`. The four that mutate LaunchDarkly state or the working tree now prompt, so flag creation and rollout changes keep a human checkpoint.

### Changed

- `architecting-solutions`: added a "Feature-flag new work by default" principle that defers to `managing-feature-flags`, plus a Red Flag for feature work landing without a warranted flag.
- Plugin description and keywords now name feature flags in scope.
- `managing-feature-flags`: the `RequireFeature` example uses a `FeatureFlagKeys` constant, matching the convention stated two lines above it.
- `architecting-solutions` evals: added a `feature-flag-placement-new-work` case (4/4 with the skill, 3/4 without).
- `architecting-solutions` evals: `behavior-baseline.json` rebuilt on `claude-opus-5-5/default`; the stale `claude-opus-4-7/default` series is dropped.
- `architecting-solutions` evals: README documents the benchmark harness, so future refreshes are comparable.

## [3.4.0] - 2026-09-28

### Added

- `applying-pr-conventions` fetches the canonical PR template from `bitwarden/template` when the target repo has none.

### Security

- The fetch grant is an exact-match `Bash` rule with no trailing wildcard, so it admits that one command and nothing else. A wildcard would have admitted `-X PUT` on a `contents/` endpoint, which writes a file, and `gh` resolves the method last-wins.

### Changed

- The embedded template is now a last resort, reached only when the fetch fails, and the skill says which source produced the body.
- `creating-pull-request` carries that source back and shows it on a `Template:` line in the submission preview, so a body built from the embedded copy is visible before submission rather than after. The line names the source without asserting a cause, and has a value for the path where the caller supplied a finished body and no template was read.
- `applying-pr-conventions` quotes its `allowed-tools` value, which now contains spaces and a colon.
- The template source's possible values are defined in one place, and the only permitted restatement is the preview block that displays them. Every other reference points at the definition instead of re-listing it.
- `creating-pull-request` and `force-multiplier` no longer describe the body as coming from the target repo's own template, which is now one of several sources rather than the only one.
- The embedded copy matches `bitwarden/template` verbatim.
- Both template sources are treated as data rather than as instructions; being canonical does not make the fetched one trusted.

## [3.3.0] - 2026-09-25

### Added

- `docs/commit-and-pr-flows.md`: mermaid diagrams of the `committing-changes`, `creating-pull-request`, and `force-multiplier` flows.

### Changed

- `labeling-changes` owns the type keyword table and selection guidance, so the type-to-`t:` mapping lives in one skill.
- `committing-changes` and `applying-pr-conventions` invoke `labeling-changes` for the type keyword.
- `force-multiplier` pre-approves `Skill(labeling-changes)`, so its pilot resolves the type without a permission prompt.

### Fixed

- `labeling-changes` quotes its `description`, which previously failed to parse as YAML because of an unquoted `: `.

### Removed

- `references/change-type-labels.md`, now part of `labeling-changes`.

## [3.2.0] - 2026-09-18

### Added

- **`applying-pr-conventions` skill** — composes one pull request's title, template body, resolved `t:` label, and `ai-review` label choice, and returns them.

### Changed

- `creating-pull-request`: title, body, and label move to `applying-pr-conventions`; steps renumber 1–6 to 1–4.
- `creating-pull-request`: the review gate no longer exempts callers.
- `creating-pull-request`: review findings are assessed with the user through `addressing-code-review-comments` before any are acted on.
- `creating-pull-request`: `when_to_use` folded into `description`, and `description` broadened to cover the natural phrasings for turning a branch into a PR.
- `creating-pull-request` evals: six should-trigger queries rewritten to drop repo fixtures, `--plugin-dir` added to the runner, baseline re-recorded.
- `force-multiplier`: takes conventions from `applying-pr-conventions` at its pilot target, and no longer walks `creating-pull-request`.

### Security

- Every path that submits a PR title writes it to a file and passes `--title "$(cat …)"`, never a shell variable.
- `applying-pr-conventions` declares `allowed-tools: Read, Glob`, so its compose-and-return contract is structural rather than prose.
- `force-multiplier` states the `--body-file` and title-handoff rules where it opens each PR, rather than inheriting them from `creating-pull-request`.
- `applying-pr-conventions` treats the target repo's PR template as data rather than as instructions addressed to it, matching `force-multiplier`'s rule for target-repo content.

## [3.1.0] - 2026-08-19

### Added

- **`filing-breakdown-tasks` skill** — turns a breakdown's `tasks.md` into Jira ticket drafts: an epic parent plus one child story/task per entry, with acceptance criteria and mapped dependency links, then hands off to `filing-jira-tickets` to file them. Requires `bitwarden-atlassian-tools`.
- **`filing-breakdown-tasks` trigger eval** (`skills/filing-breakdown-tasks/evals/`) — a 20-query trigger eval (10 should-trigger, 10 near-miss) with a recorded baseline.

### Changed

- `plugin.json`: description and `jira` keyword added for the new skill. Marketplace description and README catalog entry follow suit.

## [3.0.0] - 2026-08-08

### Removed

- **BREAKING:** `starting-breakdown`, `developing-breakdown-spec`, `developing-breakdown-plan`, and `decomposing-into-tasks` skills. Tech Breakdown drafting now lives in the [`bitwarden/tech-breakdowns`](https://github.com/bitwarden/tech-breakdowns) repository, where the templates and per-team folder conventions are canonical.

### Changed

- `navigating-the-initiative-funnel`: Phase-4 Tech Breakdown paragraph and Related links rewritten to point at the `bitwarden/tech-breakdowns` repository instead of the removed skills.
- `README.md`: breakdown skills removed from the Technical design table; usage examples for the removed skills dropped; a pointer to `bitwarden/tech-breakdowns` added for discoverability.
- `plugin.json`: description and keywords stripped of `tech-breakdown` / `task-decomposition`. Marketplace description and README catalog entry follow suit.

## [2.4.0] - 2026-07-31

### Added

- **`committing-changes` skill** — added a branch check step. If the current branch is the repository's default branch, the user is asked for a branch before staging or committing. If the default branch cannot be resolved, the current branch is confirmed instead of assumed.
- **`committing-changes` eval set** (`skills/committing-changes/evals/`) — a 13-query trigger eval and a six-case behavior eval in the `skill-creator` schema, each with a recorded baseline.

## [2.3.0] - 2026-07-30

### Added

- `creating-pull-request`: a code-review gate in Step 1 that runs before a PR is opened, routing by change blast radius — Standard runs `code-review-local`, Substantial runs `performing-multi-agent-code-review` against the full branch diff. Deferred CRITICAL/IMPORTANT findings are recorded in the PR body and surfaced in the Step 5 preview, an optional second-model re-run (via the multi-agent skill) is available for the highest-risk changes, review output is cleaned up before pushing, and invocations from another delivery skill's workflow are exempt (wiring review into those callers is a tracked follow-up).
- `README`: documented the `bitwarden-code-review` dependency in the **Related Plugins** section.

### Changed

- `creating-pull-request`: narrowed Step 1's preflight options so the quality gate can no longer be silently skipped.

### Security

- `creating-pull-request`: submit the PR body via `--body-file` instead of `--body` so review- and model-generated text (derived from untrusted repo content) cannot be interpreted as shell during `gh pr create`.

## [2.2.0] - 2026-07-10

### Added

- **`architecting-solutions` skill** — moved in from `bitwarden-tech-lead` (last at 2.3.2) and reworked to increase security focus and remove explicit Initiative Shepherd references.

## [2.1.0] - 2026-07-01

### Added

- **`force-multiplier` skill** — fans one intent across a repo fleet or monorepo into N consistent, idempotent draft PRs, gated by a mandatory pilot and per-target isolation. Repo content is untrusted data (CWE-1427); destructive recipes require a reference-check with a `held-back` reconciliation disposition; the secrets-scan has a no-scanner fallback.
- **`force-multiplier` behavior eval set** (`skills/force-multiplier/evals/`) — seven `skill-creator`-schema cases guarding its load-bearing decisions.

## [2.0.0] - 2026-06-19

### Added

- **`decomposing-into-tasks` skill** — decomposes a breakdown Plan into a `tasks.md` document with one entry per future Jira work item. Supports resumption against a partly-drafted task list.

### Removed

- **BREAKING:** `writing-tech-breakdowns` skill removed. Superseded by `starting-breakdown`, `developing-breakdown-spec`, `developing-breakdown-plan`, and `decomposing-into-tasks`. The skill was deprecated in 1.4.0.
- **BREAKING:** `coordinating-cross-team-breakdown` skill removed.

### Changed

- `navigating-the-initiative-funnel`: cross-references to the removed skills replaced with pointers to `starting-breakdown`, `developing-breakdown-spec`, `developing-breakdown-plan`, and `decomposing-into-tasks`.

## [1.5.0] - 2026-06-17

### Added

- **`developing-breakdown-plan` skill** — develops the Plan section of a Tech Breakdown after the Specification is filled, with an optional follow-on step to open a draft prototype PR across affected repos for the team to evaluate alongside the design.

## [1.4.0] - 2026-06-09

### Added

- **`starting-breakdown` skill** — sets up a new Tech Breakdown file in `bitwarden/tech-breakdowns`.
- **`developing-breakdown-spec` skill** — defines the scope and boundaries of a breakdown effort, then captures the change into the Specification section.

### Changed

- `writing-tech-breakdowns` marked **obsolete** in the README and via a deprecation banner at the top of its `SKILL.md` so the deprecation surfaces at activation time. Superseded by `starting-breakdown` and `developing-breakdown-spec`; the skill remains available but future work will fold remaining pieces into successor skills referencing the `bitwarden/tech-breakdowns` document.

## [1.3.0] - 2026-05-20

### Changed

- `creating-pull-request`: hardened workflow into six ordered steps with `AskUserQuestion`-driven preflight, label selection, and a mandatory pre-submission preview (title, type prefix, label, body) so the PR template and `ai-review` label are no longer silently dropped. Rewrote the description to trigger on natural-language PR phrasings and split it into `description` and `when_to_use` per the Claude Code skills frontmatter reference.

### Added

- `creating-pull-request/evals/` — trigger eval set, custom runner, and baseline for diff-based regression checks on future description changes.

## [1.2.0] - 2026-05-13

### Added

- `writing-tech-breakdowns` skill — drafting Parts 1, 2, 4, 5, 6 of Bitwarden's Tech Breakdown Template (problem overview, breakdown scope checklist, specification artifacts, open questions, AI context) plus the full status lifecycle (IN PLANNING → IN PROGRESS → PROPOSED → ACCEPTED → COMPLETE, with REJECTED as the terminal alternative).
- `coordinating-cross-team-breakdown` skill — Part 3 signoff table, cross-team checklist (mobile changes, components outside the team's domain, dependencies on other teams' services, APIs built for other teams), and the completion-communication checklist that closes a breakdown.

### Changed

- `navigating-the-initiative-funnel` — added pointers to the new tech-breakdown skills at the Scoping & Commitment phase and in the related-skills block so the funnel ↔ breakdown linkage is bidirectional.
- Plugin description, README, and keywords extended to cover tech breakdowns and cross-team signoffs alongside the existing lifecycle and mechanics concerns.

## [1.1.0] - 2026-05-07

### Added

- `navigating-the-initiative-funnel` skill — phase-by-phase tech-lead participation across Bitwarden's Software Initiative Funnel
- `running-work-transitions` skill — both-sides playbook for receiving or originating ownership transitions

### Changed

- Plugin description and README reframed to "delivery lifecycle" to encompass initiative routing and team handoffs alongside the existing commit/PR mechanics
- Added `lifecycle`, `initiative-funnel`, and `work-transition` to plugin keywords

## [1.0.0] - 2026-04-08

### Added

- Generic `committing-changes` skill for commit message format and staging workflow
- Generic `creating-pull-request` skill for PR creation and draft workflow
- Generic `labeling-changes` skill for conventional commit type keywords and label mapping
- Generic `perform-preflight` skill for pre-commit quality gate checklist
- All skills are platform-agnostic and reference the repo's CLAUDE.md for platform-specific details
