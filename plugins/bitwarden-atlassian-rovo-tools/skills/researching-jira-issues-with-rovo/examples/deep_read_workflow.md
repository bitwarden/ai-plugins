# Example: Deep Read Workflow

**User request**: "Read PROJ-123 through Rovo"

**Workflow** (tool names short for `mcp__plugin_bitwarden-atlassian-rovo-tools_atlassian-rovo__<name>`):

1. Load the Rovo tools by exact name with `ToolSearch` -> `getJiraIssue` is listed, so Rovo is signed in
2. Call `getAccessibleAtlassianResources` -> one site; no link was given, so use its `id` as `cloudId` from here on
3. Fetch PROJ-123 via `getJiraIssue` with `view: "evidence"` -> a Story with 3 sub-tasks, blocked by PROJ-100, 2 comments
4. Fetch the comments via `listJiraIssueComments` with `orderBy: "-created"` -> one clarifies that only OAuth2 is in scope
5. `discover` "get the remote links of a Jira issue" -> a read operation; call it through `executeRead` -> a Confluence page and a GitHub PR
6. Fetch PROJ-100 (blocking) via `getJiraIssue` with `view: "evidence"` -> a Bug that's in progress, with no further blocking links
7. Fetch the 3 sub-tasks via `getJiraIssue` -> PROJ-124, PROJ-125, PROJ-126
8. Fetch the Confluence page via `getConfluenceContent` with the link as `contentUrl`, `detail: "full"` and `content_format: "markdown"` -> detailed requirements and mockups
9. Synthesize under the Step 6 headings, ending with anything not retrieved. In short: "PROJ-123 is a Story for implementing user authentication. It's blocked by PROJ-100 (a bug in the login endpoint that's being fixed). The work is broken into 3 sub-tasks: frontend form (PROJ-124), API integration (PROJ-125) and testing (PROJ-126). The Confluence page specifies the OAuth2 integration requirements and includes mockups of the login flow."

# Example: Not Signed In

**Request** (from the Abacus planner, through `plan.source`): "PROJ-123"

1. Load the Rovo tools by exact name with `ToolSearch` -> `authenticate` and `complete_authentication` are listed, `getJiraIssue` is not
2. Call neither sign-in tool and ask nothing. Return the one `RESEARCH FAILED:` line with the not-signed-in reason from Step 0, which tells the operator to sign in once through `/mcp`
3. The skill is done; what happens next is the caller's decision
