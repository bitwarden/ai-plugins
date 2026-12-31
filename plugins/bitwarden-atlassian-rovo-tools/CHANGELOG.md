# Changelog

All notable changes to the `bitwarden-atlassian-rovo-tools` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-31

### Added

- The `atlassian-rovo` MCP server, Atlassian's Rovo MCP server at the v2 endpoint `https://mcp.atlassian.com/v2/mcp`, signed in with the user's own Atlassian account. It needs no Node and no Atlassian API tokens. The v2 endpoint is named explicitly because the skill depends on the v2 tool names.
- `researching-jira-issues-with-rovo`, a port of `bitwarden-atlassian-tools:researching-jira-issues` under its own name, so a bare `researching-jira-issues` (as `bitwarden-product-analyst` calls it) still reaches the original when both plugins are installed. It reads the issue, its comments, linked issues, child issues, remote links and the full body of linked Confluence pages through the Rovo tools (`getJiraIssue`, `listJiraIssueComments`, `searchJiraIssuesUsingJql`, `getConfluenceContent`, and remote links through `discover` and `executeRead`). It only reads, and when Rovo isn't signed in it returns a failure that says how to sign in, without starting the sign-in or waiting on a question, so the Abacus planner can relay it to the operator.
