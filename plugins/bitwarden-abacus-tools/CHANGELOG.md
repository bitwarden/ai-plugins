# Changelog

All notable changes to the `bitwarden-abacus-tools` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.6.0] - 2026-12-31

### Changed

- The planner reads Jira through Atlassian's Rovo MCP server (v2) instead of `bitwarden-atlassian-tools`. `plan.source` now maps to `bitwarden-atlassian-rovo-tools:researching-jira-issues-with-rovo`, and `plugins.planner` lists `bitwarden-atlassian-rovo-tools` in place of `bitwarden-atlassian-tools`. Planning from Jira no longer needs Node, the Jira and Confluence read tokens, or a supervisor restart with those tokens: a one-time Rovo sign-in, described in the README, is enough, and it reaches the planner's background sessions.
- The plugin now depends on `bitwarden-atlassian-rovo-tools` 1.0.0 or later, so installing or updating it brings the planner's Jira reader along. Workers keep every installed plugin, so their sessions load the `atlassian-rovo` server too; the Abacus guards refuse its write tools there.
- `bitwarden-product-analyst`, still listed for the planner, loses nothing the planner used: its agent has no MCP tools, and the planner can't start agents. Its `writing-release-notes` skill falls back to pasted text in planner sessions, since it names the `bitwarden-atlassian-tools` Jira tools.

## [1.5.1] - 2026-12-21

### Fixed

- `commit-message` required a body on every commit, which contradicted `committing-changes` when no source gives a reason for the change. It now leaves the body out in that case.
- `composing-abacus-pull-requests` states the reason for the change in the Objective only when a source gives it, although the `land.pr` stage always asks for one.

### Added

- `references/bead-reason-sources.md`, which both skills read, says where a bead holds the reason: the rulings in its notes, its source, and the planner's summary of the ticket. The bead's title, acceptance criteria and evidence do not count as a reason.
- Both skills name the bead's notes as an input. They treat the notes as data, except for a recorded ruling (a `JUDGEMENT` or `STANDING` row), which decides the question or scope it names.

## [1.5.0] - 2026-12-02

### Added

- `"source_updates": { "comment": true }` in the profile, which turns on status comments on the Jira ticket a bead came from. Abacus queues a comment only when the company profile declares it, so without the key `abacus-board source-event` refused with "declares no source_updates; source updates are off". The planner and orchestrators queue the comments, and Abacus's Jira agent posts them; the profile adds no Jira access of its own.

## [1.4.0] - 2026-11-20

### Added

- `assess-risk` mapped to `bitwarden-code-review:assessing-change-risk`, so Abacus rates lane changes with Bitwarden's risk skill rather than its own built-in checklist. The planner runs the slot on each draft, so `bitwarden-code-review` is listed for the planner too. The plugin now depends on `bitwarden-code-review` 3.1.0 or later, the first release with that skill, so installing or updating it brings the skill along.

## [1.3.0] - 2026-11-16

### Added

- `review` mapped to Bitwarden's code review: the `standard-review` skill for low and medium risk changes, the `substantial-review` workflow for high, critical and unassessed ones, and `bitwarden-code-review:addressing-code-review-comments` to judge the findings. Abacus lands a change only once that review covers it, so lane work meets the same review bar as a Bitwarden engineer's. Requires Abacus 0.21 or later; earlier versions don't run the review, and their `abacus doctor` reports the slot as unreadable.
- `standard-review` skill, which forks as the `bitwarden-code-review:bitwarden-code-reviewer` agent and reviews the uncommitted change in local mode against the base Abacus passes, writing its summary and inline comments into the git-ignored run folder Abacus names. New files outside the reviewer's code and markdown types are named in its summary as unreviewed, as in any local review. The reviewer itself is unchanged, so local and CI reviews behave as before.
- `claude-config-validator` and `plugin-dev` listed for workers, since `substantial-review` adds its configuration and skill reviewers only when they are installed, and `abacus doctor` now names either one a machine is missing.

### Changed

- The profile now asks for Abacus 0.21 or later, up from 0.15, because a `review` entry that names a skill arrived in 0.21. On 0.15 to 0.20 the other slots keep working and `review` is unreadable.

## [1.2.0] - 2026-11-12

### Added

- `composing-abacus-pull-requests` skill, now mapped as `land.pr`. It composes the pull request through `bitwarden-delivery-tools:applying-pr-conventions` and settles that skill's AI review label question as `ai-review` for a pull request created as a draft, which an unattended Abacus stage can't ask a person, so each draft PR Abacus opens in a Bitwarden repository is labeled for AI review. Abacus's own body requirements still win over the PR template. It is hidden from the `/` menu, since only the Abacus stage calls it.

## [1.1.0] - 2026-11-03

### Added

- `substantial-review` workflow, the deep code review Abacus runs before landing high-risk or unassessed changes. A workflow stage can't start subagents, so the multi-agent review skill can't run inside Abacus as written; this lays its pipeline out as workflow stages and returns findings in a shape Abacus's assess stage reads directly.

## [1.0.0] - 2026-10-30

### Changed

- **BREAKING:** Renamed from `bitwarden-abacus` to `bitwarden-abacus-tools`, following the capability-plugin naming in ADR 0038. Install it as `bitwarden-abacus-tools@bitwarden-marketplace`; the `land.commit` slot now resolves to `bitwarden-abacus-tools:commit-message`.

## [0.3.0] - 2026-10-23

### Added

- `plan.source` mapped to `bitwarden-atlassian-tools:researching-jira-issues`, so "plan PM-1234" makes the Abacus planner read the Jira issue, its linked issues and Confluence pages, and draft beads from them. Requires Abacus 0.15 or later.

### Changed

- The profile now asks for Abacus 0.15 or later, up from 0.13, because `plan.source` arrived in 0.15. On Abacus 0.13 or 0.14, `land.commit` and `land.pr` keep working and `plan.source` is ignored, so update Abacus to plan from Jira.

## [0.2.0] - 2026-10-22

### Added

- `land.commit` mapped to the new `commit-message` skill, which follows `bitwarden-delivery-tools:committing-changes`, so each commit Abacus makes uses Bitwarden's commit format. When a bead has no Jira ticket, the commit drops the bracket, as `applying-pr-conventions` does for pull request titles, so the two agree. Every commit uses the full format; the followup-commit exemption in `committing-changes` doesn't apply to unattended landing.

### Changed

- The profile now asks for Abacus 0.13 or later, up from 0.11, because `land.commit` arrived in 0.13. On Abacus 0.11 or 0.12, `land.pr` keeps working and `land.commit` is ignored.

## [0.1.0] - 2026-10-20

### Added

- Initial release of the `bitwarden-abacus` plugin: the Abacus profile for Bitwarden. Requires Abacus 0.11 or later.
- `land.pr` mapped to `bitwarden-delivery-tools:applying-pr-conventions`, so each draft PR Abacus opens carries Bitwarden's conventional title, PR template body and `t:` type label. See the plugin README for details.
