# Changelog

All notable changes to the `bitwarden-atlassian-rovo-tools` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-31

### Added

- The `atlassian-rovo` MCP server, Atlassian's Rovo MCP server at the v2 endpoint `https://mcp.atlassian.com/v2/mcp`, signed in with the user's own Atlassian account. It needs no Node and no Atlassian API tokens. The v2 endpoint is named explicitly because the skill depends on the v2 tool names.
- `researching-jira-issues-with-rovo`, a port of `bitwarden-atlassian-tools:researching-jira-issues` under its own name, so a bare `researching-jira-issues` (as `bitwarden-product-analyst` calls it) still reaches the original when both plugins are installed. It reads the issue, its comments, linked issues, child issues, remote links and the full body of linked Confluence pages through the Rovo tools (`getJiraIssue`, `listJiraIssueComments`, `searchJiraIssuesUsingJql`, `getConfluenceContent`, and remote links through `discover` and `executeRead`). It only reads, and when Rovo isn't signed in it returns a failure that says how to sign in, without starting the sign-in or waiting on a question, so the Abacus planner can relay it to the operator. A site lookup or main-issue fetch that fails for any other reason is retried once and then returns a `RESEARCH FAILED:` line too.
- The skill's description names Rovo and leaves plain Jira reads to `bitwarden-atlassian-tools:researching-jira-issues`, so the two skills don't compete when both plugins are installed.
- Reads stay on the signed-in site: a Jira link's hostname must exactly equal the hostname of a site the sign-in reaches, and only Confluence pages on the chosen site are fetched.
- The issue key must match a Jira key format and is taken from a link's `/browse/<KEY>` path or `selectedIssue=<KEY>` parameter; JQL uses the key Jira returned, not the request text.
- Issues with a Jira security level are reported by key, type and status only, and comments with a visibility restriction are left out, since the synthesis may reach a wider audience. An issue that is only listed shows its summary only when its security level is known to be empty.
- Reads are bounded: at most 100 comments (newest first), 50 child issues and 5 Confluence pages, with the synthesis saying when a list is partial. After a rate-limit error, the skill retries that call once at the end instead of straight away.
