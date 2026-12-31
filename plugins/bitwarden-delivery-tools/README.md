# Bitwarden Delivery Tools

Delivery lifecycle skills for Bitwarden initiatives — from routing work through the Software Initiative Funnel and running cross-team work transitions, down to the day-to-day mechanics of committing, opening pull requests, running preflight checks, and labeling changes.

## Overview

These skills define delivery **process** — initiative phases, transition playbooks, commit formats, PR workflows, quality gates, and labeling conventions. Platform-specific details (build commands, lint tools, test runners) are discovered dynamically from each repo's CLAUDE.md.

The plugin spans three concerns:

- **Lifecycle** — how cross-cutting initiatives move through phases and how ownership transitions between teams.
- **Technical design** — how teams apply architectural judgment inside their scope, and how they gate work behind feature flags.
- **Mechanics** — how individual changes get committed, reviewed, and merged.

Tech Breakdown drafting lives in the [`bitwarden/tech-breakdowns`](https://github.com/bitwarden/tech-breakdowns) repository, where the templates and per-team folder conventions are canonical.

Any agent (tech-lead, software-engineer, shepherds, others) can compose these skills as needed.

## Skills

### Lifecycle

| Skill                              | Triggers                                                | Purpose                                                                                                    |
| ---------------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `navigating-the-initiative-funnel` | "initiative funnel", "scoping & commitment", "shepherd" | Phase-by-phase tech-lead participation across Bitwarden's Software Initiative Funnel                       |
| `running-work-transitions`         | "work transition", "handoff", "transition playbook"     | Both-sides playbook for receiving or originating ownership transitions (initiatives, frameworks, runbooks) |

### Technical design

| Skill                    | Triggers                                                                                          | Purpose                                                                                                                                                           |
| ------------------------ | ------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `architecting-solutions` | "plan the solution", "assess blast radius", "evaluate trade-offs", "should Architecture weigh in" | Architectural judgment framework: security mindset, blast radius, Bitwarden-specific constraints, and the signals that warrant pulling in the Architecture group. |
| `managing-feature-flags` | "feature flag", "put it behind a flag", "LaunchDarkly", "gradual rollout", "flag cleanup"         | Flag conventions and lifecycle: when to flag, server and client evaluation, release vs operational, rollout and cleanup.                                          |

### Mechanics

| Skill                                 | Triggers                                                | Purpose                                                                                                                                       |
| ------------------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `applying-pr-conventions`             | "PR title", "draft the PR body"                         | Composes one PR's title/type-prefix, template body, and label; never reviews, previews, or submits                                            |
| `applying-security-disclosure-policy` | "does the disclosure policy apply", "word the VULN fix" | Decides whether a change is a security fix and returns the canonical disclosure policy's wording rules; fails closed                          |
| `committing-changes`                  | "commit", "stage changes"                               | Default-branch check, commit message format, staging best practices                                                                           |
| `creating-pull-request`               | "create PR", "open PR"                                  | Single-branch PR workflow: review gate, conventions, submission preview, `gh pr create`                                                       |
| `force-multiplier`                    | "across all repos", "in bulk"                           | Fan one change across many repos or monorepo projects as isolated, piloted draft PRs                                                          |
| `labeling-changes`                    | "label", "change type"                                  | Conventional commit type keywords, CI label mapping                                                                                           |
| `managing-pull-requests`              | "check failed on my PR", "merge my PR"                  | Open-PR workflow: the flake rule for failed checks, the description brought up to date before a review request, and the checks before a merge |
| `perform-preflight`                   | "preflight", "self review"                              | Pre-commit quality gate checklist, plus per-layer checks for a stacked branch                                                                 |
| `stacking-pull-requests`              | "stack these PRs", "stacked diffs"                      | Bitwarden conventions across a chain of dependent PRs; mechanics delegated to `gh-stack`                                                      |

[Commit and pull request flows](docs/commit-and-pr-flows.md) diagrams how the commit and pull request skills hand off to one another.

## Design Principle

Each skill owns the **workflow** (what steps to follow, what format to use). The repo's CLAUDE.md owns the **platform specifics** (which linter to run, which test command to use, which security rules apply). This separation allows the same skills to work across Android, iOS, Server, SDK, and Clients repos.

The lifecycle skills follow the same principle: they describe the funnel and transition mechanics. The canonical references — [Software Initiative Funnel](https://bitwarden.atlassian.net/wiki/spaces/EN/pages/584515614) and [Work Transition Playbook](https://bitwarden.atlassian.net/wiki/spaces/EN/pages/2521038855) — live in Confluence and are fetched on demand.

## Related Plugins

Several skills in this plugin reference tools or skills provided by sibling plugins. Install these alongside `bitwarden-delivery-tools` for full functionality:

- **`bitwarden-atlassian-tools`** — provides the Jira/Confluence MCP tools used by `navigating-the-initiative-funnel`, and by `applying-security-disclosure-policy` to detect security-sensitive changes and fetch the disclosure policy for `committing-changes`, `applying-pr-conventions` (and so `creating-pull-request`), and `force-multiplier`. Without it, a confirmed security-relevant change stops rather than being committed or opened as a PR without the policy. Without it, the skill can't read tickets either, so any change with a ticket key gets one question to the author about whether the disclosure policy applies.
- **`bitwarden-security-engineer`** — provides `Skill(bitwarden-security-context)`, referenced from `architecting-solutions`.
- **`gh-stack`** — GitHub's [`gh-stack`](https://github.com/github/gh-stack) owns the `gh stack` surface that `stacking-pull-requests` delegates to. It needs both the extension (`gh extension install github/gh-stack`) and the `gh-stack` skill from that repo's `skills/gh-stack/`, since the extension install places only the binary. Missing either, a stack request falls back to a single-branch PR, or stops when the branch is already a layer.
- **`bitwarden-code-review`** — provides `/bitwarden-code-review:code-review-local` and `Skill(performing-multi-agent-code-review)`, the code-review gate `creating-pull-request` runs before opening a PR. If it is absent, `creating-pull-request` prompts you to install it rather than skip the review. Also supplies `Skill(addressing-code-review-comments)`, which `stacking-pull-requests` uses for lower-layer feedback and treats as optional.
- **`launchdarkly` (optional, third-party)** — provides the `launchdarkly-flag-*` and `launchdarkly-metric-*` skills that `managing-feature-flags` hands off to for driving LaunchDarkly over MCP. Requires the plugin and its hosted [MCP server](https://mcp.launchdarkly.com/mcp/launchdarkly/install). `managing-feature-flags` degrades gracefully without it.

## Installation

```bash
/plugin install bitwarden-delivery-tools@bitwarden-marketplace
```

## Usage

Skills activate based on natural-language triggers during your delivery workflow:

```
What's my role at the scoping & commitment phase of the funnel?
```

```
We're handing off this framework to another team — walk me through the playbook
```

```
Commit these changes
```

```
Create a PR for this branch
```

```
Run preflight before I commit
```

```
What change type should I use for this PR?
```
