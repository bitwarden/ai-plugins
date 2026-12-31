# bitwarden-abacus-tools

## Overview

The Abacus profile for Bitwarden. Abacus runs an orchestrated, multi-agent development process.
Features include one worker per repository, gates, an independent reviewer, and verified evidence before anything
lands. This plugin tells Abacus which Bitwarden skills to use at each step of that process, so work Abacus does
follows the same conventions as work a Bitwarden engineer does by hand.

## What it does today

| Abacus slot   | Bitwarden skill                                                                                                                                                                  | Effect                                                                                                                                                  |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plan.source` | `bitwarden-atlassian-rovo-tools:researching-jira-issues-with-rovo`                                                                                                               | "Plan PM-1234" works: the planner reads the issue, its links and Confluence pages into beads                                                            |
| `assess-risk` | `bitwarden-code-review:assessing-change-risk`                                                                                                                                    | Each finished change is rated by Bitwarden's risk skill, which sets how much human review its PR needs; each draft gets a predicted rating at plan time |
| `review`      | `bitwarden-abacus-tools:standard-review` (standard), `bitwarden-abacus-tools:substantial-review` (substantial), `bitwarden-code-review:addressing-code-review-comments` (assess) | Each bead's change passes Bitwarden's code review, at the depth its risk calls for, before Abacus lands it                                              |
| `land.commit` | `bitwarden-abacus-tools:commit-message` (over `bitwarden-delivery-tools:committing-changes`)                                                                                     | Each bead's commit follows Bitwarden's format: `[PM-1234]`, or no bracket without a ticket                                                              |
| `land.pr`     | `bitwarden-abacus-tools:composing-abacus-pull-requests` (over `bitwarden-delivery-tools:applying-pr-conventions`)                                                                | Each bead's draft PR gets Bitwarden's conventional title, PR template body, `t:` type label and `ai-review` label                                       |

**Planning from Jira.** The planner reads the issue through Atlassian's Rovo MCP server (v2), from
`bitwarden-atlassian-rovo-tools`, drafts beads with the issue key as their source, and turns the issue's acceptance
criteria into checkable ones. It needs no Node, no `ATLASSIAN_*` tokens and no token launcher, only a one-time Rovo
sign-in (see [Signing in to Atlassian Rovo](#signing-in-to-atlassian-rovo)). It only reads: Abacus refuses Rovo's
write tools (`executeWrite`, and every create, edit, transition, link and comment tool) and `executeDestructive` in
its sessions. `executeRead` isn't refused by name, so keeping writes out of it rests on the skill and on Atlassian's
server. When Rovo isn't signed in, the planner tells you through the concierge to sign in, and asks for the text in the meantime.

**Status comments on the Jira ticket.** The profile declares `"source_updates": { "comment": true }`, so Abacus can
post status comments on the ticket a bead came from, such as when the plan is made or a pull request opens. Sessions
still don't write to Jira: the planner and orchestrators queue each comment with `abacus-board source-event`, and
Abacus's Jira agent posts it. Abacus accepts only this exact value; remove the key to turn the comments off.

**Code review before landing.** Abacus reviews each finished change after assessing its risk. A low or medium risk change gets the [standard review](#standard-code-review), one pass of the `bitwarden-code-reviewer` agent; a high or critical one, or one with no recorded assessment, gets the [substantial review](#substantial-code-review). `addressing-code-review-comments` then judges each finding with the same rigor a Bitwarden engineer applies to reviewer feedback, so a finding that doesn't hold up against the code doesn't block the bead. A blocking finding sends the change through a fix round and the review again, a critical security finding stops the run for a ruling, and the remaining findings go in the draft PR's review guidance. `abacus-finalize` refuses to land a change without a review record that covers it.

**Work without a ticket.** When a bead's source isn't a Jira ticket, the commit drops the bracket rather than inventing a
key or writing a placeholder, the same rule `applying-pr-conventions` uses for pull request titles, so a bead's commit
and its PR title agree. The rule is settled in `skills/commit-message`, so Abacus never stops to ask.

**The reason for a change.** The commit body and the pull request's Objective state a reason only when one of the sources in `bitwarden-delivery-tools` gives it. In a bead, the user's words are in the recorded rulings, and the ticket is in the source and the planner's summary. Without a reason, the commit has no body and the Objective describes only the outcome. `references/bead-reason-sources.md` holds this mapping for both skills.

**The AI review label.** `applying-pr-conventions` asks a person whether to add an AI review label, and nobody attends an Abacus stage to answer. `skills/composing-abacus-pull-requests` settles it as `ai-review`, which belongs only on a pull request created as a draft, and Abacus opens every pull request as one, so every draft PR Abacus opens in a Bitwarden repository is queued for AI review, and the bead's recorded answers say the profile chose it. The body shape Abacus asks for (gherkin acceptance criteria with their test names, review guidance, the AI-assisted review section) wins over the PR template wherever the two differ.

Abacus still opens the pull request itself (through `abacus-finalize`), so stacking, cleanup on failure and the
evidence checks stay in place. The skill only supplies the content. Each result is recorded on the bead together
with the plugin versions that produced it.

The other slots (`plan.analyze`, `implement.guide`, `retro.analyze`) are listed but empty
until Abacus uses them.

## Standard code review

`standard-review` is the review Abacus runs on low and medium risk changes before it lands a pull request. It is a skill that forks as the `bitwarden-code-review:bitwarden-code-reviewer` agent, so the review is the same one `/bitwarden-code-review:code-review-local` runs, and the reviewer needs no Abacus-specific changes.

Abacus invokes it with two arguments: the commit the change is reviewed against, which is the worktree's own commit since the change is still uncommitted, and a fresh absolute folder under the git-ignored `.abacus-runs/` that holds this review alone. The skill hands both to the reviewer in local mode, so the reviewer reads the uncommitted change and writes its summary and inline comments into that folder rather than under `~/.claude`, where Abacus refuses worker writes. It reads every tracked edit, but of the new files only the code and markdown types its allow-list admits; a new configuration file, workflow or other type is named in the summary as unreviewed rather than read, since that is where credential material lives. Abacus then reads the summary's Overall Assessment and stops the run when the review wrote no summary or returned No Verdict, so a failed review never lands as a clean one.

## Substantial code review

`substantial-review` is the deep review Abacus runs on high-risk changes, and on changes with no recorded risk assessment, before it lands a pull request. It is a workflow rather than a skill because a workflow stage can't start subagents, so the multi-agent pipeline from `bitwarden-code-review:performing-multi-agent-code-review` is laid out as workflow stages instead: an architecture reviewer, quality, bug and security reviewers in parallel (plus Claude configuration and skill reviewers when the change touches those files), validation of every finding, and a severity audit. The skill's prompt rules are carried over word for word, so both reviews judge a change the same way.

Abacus calls it with `workflow("bitwarden-abacus-tools:substantial-review", args)`:

| Argument | Required | Meaning                                                                                                                                         |
| -------- | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `repo`   | yes      | Absolute path to the worktree holding the change                                                                                                |
| `base`   | yes      | Full SHA of the commit the change branched from. The change is the working tree against it, so a moving branch tip would pull in unrelated work |
| `bead`   | no       | Bead id, shown in progress labels                                                                                                               |

It returns one object for Abacus's assess stage to read:

- `status` is `complete`, `incomplete` when a reviewer or stage failed or every changed path was filtered out before review (Abacus treats that as no review), or `empty` when the change has no tracked or untracked paths at all.
- `reviewed` holds `repo`, `base`, the `head` SHA and whether uncommitted work was included (`dirty`), so the review record can be tied to the exact change.
- `findings` lists each surviving finding with `severity` (`CRITICAL`, `IMPORTANT` or `DEBT`, the `classifying-review-findings` names for the pipeline's Blocker, Important and Refactor tiers), `file`, `line`, `title`, `detail`, a `security` flag, the `reviewer` that raised it, its `confidence`, and whether validation and the audit ran on it.
- `dismissed` lists what validation or the audit dropped, and why.
- `summary` and `not_covered` say what the review concluded and what it couldn't look at.

The security reviewer runs as `bitwarden-security-engineer:bitwarden-security-engineer`, so that plugin must be enabled for the worker; without it every review comes back `incomplete`. `claude-config-validator` and `plugin-dev` add the configuration and skill reviewers when present, and a skipped skill review is named in `not_covered`. The profile lists both for workers, so `abacus doctor` names either one that a machine is missing. `plugin-dev` comes from Anthropic's `claude-plugins-official` marketplace rather than this one.

## Coordinating roles

The concierge and orchestrator launch with none of the Bitwarden plugins; the planner keeps
`bitwarden-atlassian-rovo-tools`, `bitwarden-atlassian-tools`, `bitwarden-product-analyst` and `bitwarden-code-review`, which it uses to rate each draft's risk. Workers keep every plugin you have installed, so a worker session loads the `atlassian-rovo` server too; Abacus's guards refuse Rovo's write tools there as in every session.

The planner keeps `bitwarden-atlassian-tools` as a fallback until a Rovo sign-in is confirmed to reach its sessions (see [Signing in to Atlassian Rovo](#signing-in-to-atlassian-rovo)). With that plugin's `ATLASSIAN_*` tokens set, its Jira tools stay available to the planner, and `bitwarden-product-analyst`'s `writing-release-notes` skill keeps using them.

## Signing in to Atlassian Rovo

The planner reads Jira with your own Atlassian sign-in. Sign in once, before the first `plan PM-1234`:

1. Start Claude Code in any folder with `bitwarden-atlassian-rovo-tools` enabled.
2. Run `/mcp`, choose `plugin:bitwarden-atlassian-rovo-tools:atlassian-rovo` and authenticate.
3. Complete Atlassian's sign-in in the browser.

This sign-in belongs to the plugin's server and is separate from the one `agent:jira` uses for its comments, so you may
need to sign in to each once. Whether a sign-in made in an interactive session reaches the planner's sessions hasn't
been verified yet; if the planner still reports that Rovo isn't signed in, the sign-in did not carry over. Until that
is confirmed, the planner also loads `bitwarden-atlassian-tools`, so a machine that has that plugin's `ATLASSIAN_*`
tokens set keeps its token-based Jira tools in planner sessions. Without the Rovo sign-in or those tokens, the planner
reads nothing from Jira and the concierge tells you to sign in.

## Requirements

- Abacus 0.15 or later to plan from Jira (`plan.source` arrived in 0.15); `land.commit` and `land.pr` work from 0.13.
- Abacus 0.21 or later for the code review (a `review` entry that names a skill arrived in 0.21). Earlier versions run only Abacus's own reviewer, and their `abacus doctor` reports the `review` slot as unreadable.
- `bitwarden-code-review` 3.1.0 or later, for `assessing-change-risk`. This plugin depends on it, so Claude Code installs or updates it along with this one.
- `bitwarden-atlassian-rovo-tools` 1.0.0 or later, for planning from Jira, with a one-time Rovo sign-in. This plugin depends on it, so Claude Code installs it along with this one.
- The plugins it names, installed from this marketplace (`plugin-dev` from `claude-plugins-official`). If they aren't installed on a machine, Abacus can't use them; `abacus doctor` reports what's missing.

## Installation

```bash
/plugin install bitwarden-abacus-tools@bitwarden-marketplace
```

## Usage

There's nothing to invoke. Abacus finds the profile among your installed plugins. To check that it's picked up:

```bash
abacus doctor
```

It shows the `bitwarden` profile, each slot resolving to its skill, and any plugin the profile names that isn't
installed. Then tell the concierge to plan a Jira issue, approve the plan, and build it, in a repository with
draft-PR landing:

```text
plan PM-1234
build PM-1234
```

Each bead's commit then follows Bitwarden's commit format, and its draft PR carries Bitwarden's title, template body,
`t:` type label and `ai-review` label. A repository can leave the
profile out with `"profile": "none"` in its `.abacus/config.json`.
