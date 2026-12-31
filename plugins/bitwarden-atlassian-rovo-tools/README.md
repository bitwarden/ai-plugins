# bitwarden-atlassian-rovo-tools

## Overview

Reads Jira and Confluence through Atlassian's Rovo MCP server, signed in with your own Atlassian account. Unlike
`bitwarden-atlassian-tools`, it runs no local server: there is no Node requirement, no `ATLASSIAN_*` API tokens and no
token launcher. It is the plugin the Abacus planner reads Jira through (`plan.source` in `bitwarden-abacus-tools`).

## What it contains

| Component                           | What it does                                                                                                                                                                            |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `atlassian-rovo` server             | Atlassian's Rovo MCP server at `https://mcp.atlassian.com/v2/mcp`, over HTTP with your Atlassian sign-in                                                                                |
| `researching-jira-issues-with-rovo` | Reads a Jira issue with its comments, linked and child issues, remote links and linked Confluence pages, and synthesizes them. Read-only. Port of the `bitwarden-atlassian-tools` skill |

The server is pinned to the v2 endpoint because the skill, and the Abacus guards, depend on the v2 tool names
(`getJiraIssue`, `searchJiraIssuesUsingJql`, `getConfluenceContent`, `discover`, `executeRead` and so on).

## Installation

```bash
/plugin install bitwarden-atlassian-rovo-tools@bitwarden-marketplace
```

## Signing in

Sign in once, in any Claude Code session with the plugin enabled:

1. Run `/mcp`.
2. Choose `plugin:bitwarden-atlassian-rovo-tools:atlassian-rovo`.
3. Authenticate and complete Atlassian's sign-in in the browser with your Bitwarden Atlassian account.

Claude Code keeps the sign-in for this server. It is separate from the sign-in of any other Atlassian Rovo server you
use, such as the one Abacus's Jira agent (`agent:jira`) declares, so you may need to sign in to each once. Whether a
sign-in made in one Claude Code session reaches the Abacus planner's sessions hasn't been verified yet.
Until you sign in, the skill reads nothing: it says that Rovo isn't signed in and how to sign in, and it never starts
the sign-in itself or waits on a question.

## Usage

Ask about an issue and name Rovo, or invoke the skill by name. A plain "Read PM-1234" goes to
`bitwarden-atlassian-tools:researching-jira-issues` when both plugins are installed.

```text
Read PM-1234 through Rovo
/bitwarden-atlassian-rovo-tools:researching-jira-issues-with-rovo PM-1234
```

The skill reads only from a site your sign-in reaches: a link's hostname must be one of them, or the read fails.
It never creates, edits, transitions, links or comments on anything, never calls `executeWrite` or
`executeDestructive`, and passes `executeRead` only operations that `discover` marks as reads. The Abacus guards refuse Rovo's write tools by
name, but they let any `executeRead` call through; keeping a write operation out of `executeRead` rests on the skill
and on Atlassian's server, which runs `executeRead` operations as read-only.

The skill reads Jira issues. A request with only a Confluence link, or no Jira key, ends in a `RESEARCH FAILED:` line.

## Relationship to bitwarden-atlassian-tools

Its skill is a port of `bitwarden-atlassian-tools:researching-jira-issues` under its own name, so both plugins can be
installed together and a bare `researching-jira-issues` still reaches the original. Keep `bitwarden-atlassian-tools` for its other
skills and for its Jira write tools, which this plugin doesn't offer.
