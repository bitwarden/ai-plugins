# Changelog

All notable changes to the Bitwarden Atlassian Tools plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.10.0] - 2026-12-07

### Added

- `create_confluence_page` creates a new page in any Confluence space. Accepts markdown or Confluence storage format (XHTML) as body content — markdown is auto-converted to storage format with proper Confluence table classes, code block macros, and info panel blockquotes. Defaults to a dry run; live creation requires `ATLASSIAN_CONFLUENCE_WRITE_TOKEN`.
- `update_confluence_page` updates an existing page by ID. Version numbers are auto-incremented by reading the current page version first, so callers never manage versions manually. Same markdown auto-conversion as create. Defaults to a dry run; live updates require `ATLASSIAN_CONFLUENCE_WRITE_TOKEN`.
- `ATLASSIAN_CONFLUENCE_WRITE_TOKEN` env var support in `.mcp.json`, following the same opt-in dual-token pattern as Jira writes.
- Generalized `write-guard.ts` to support both Jira and Confluence write tools via a `product` parameter, keeping all token-gate messaging in one place.

## [2.9.1] - 2026-11-17

### Fixed

- The `bitwarden-atlassian` MCP server starts on Windows. It used to launch through `bash`, which on Windows with WSL installed runs the WSL launcher instead of Git Bash, so the server exited at launch. It now launches through `node` and a `launch.mjs` script that runs the same install, build, and start steps on macOS, Linux, and Windows. The build no longer runs `chmod`, which Windows lacks.

## [2.9.0] - 2026-10-30

### Added

- `transition_issue` moves an issue to a status named by the caller, such as `In Progress` or `Done`, and finds the workflow transition that reaches it, so no transition ids or workflow knowledge are needed up front. An issue already in the target status is left alone, which keeps the tool safe to call repeatedly from automation. When no transition reaches the target, it lists the statuses that are reachable instead. Like the other write tools it defaults to a dry run, needs `ATLASSIAN_JIRA_WRITE_TOKEN` only for the live transition, and reads the status back afterwards to confirm where the issue landed.

## [2.8.2] - 2026-10-30

### Fixed

- The MCP server's dependencies hold to the same 7-day minimum release age that Bitwarden's install-time package firewall enforces. pnpm applies the window both when it resolves the lockfile, so a regenerated lockfile only takes releases at least 7 days old, and when it installs from one, so a lockfile carrying a newer release fails the install in CI instead of failing later on a protected device.

## [2.8.1] - 2026-10-29

### Fixed

- The MCP server starts on devices whose package firewall enforces a minimum package age. The launch sequence installs from the lockfile on every start, and the lockfile resolved `hono` and `ip-address` to releases too new to clear that window, so the install failed and the server never came up. Both are pinned to the newest releases that clear it, `hono` 4.13.13 and `ip-address` 10.7.4, which still carry every published advisory fix for each package. Neither is loaded at runtime: both arrive only through the MCP SDK's HTTP server transport, and this server runs over stdio.

## [2.8.0] - 2026-10-09

### Added

- **Markdown bodies on the Jira write path**. `add_issue_comment` bodies and `create_issue` description paragraphs are parsed as markdown and converted to ADF via [marklassian](https://github.com/jamsinclair/marklassian), so emphasis, links, inline and fenced code, bullet and numbered lists, headings, blockquotes, and tables render in Jira instead of arriving as literal syntax.
- Conversion never silently drops the body's text. Markdown reads `<` followed by a name as opening an HTML tag and discards the raw HTML, which would swallow ordinary ticket prose such as `List<String>` or a Gherkin `<placeholder>`. A top-level block carrying raw HTML is therefore sent verbatim as plain text, keeping its line breaks, rather than converted; it forfeits markdown rendering for that block so that none of its text is lost, while the blocks around it still render. A block carrying a link reference definition is sent the same way, since the converter drops a definition no link uses, URL and all. A block with an image the converter would skip, such as one inside a list item or heading, is sent the same way. Whether a block carries raw HTML is decided by the same lexer the converter parses with, so a code span, a fenced or indented code block, and an autolink are each read the way markdown reads them.

### Changed

- Markdown syntax in a comment or description is interpreted rather than sent literally. Prose without markdown metacharacters converts to the same single-paragraph ADF as before, but text that starts a line with `#`, `-`, or `>` renders as a heading, list, or blockquote, and inline `*`, `_`, `~`, backticks, and `[text](url)` render as emphasis, strikethrough, code, or links.
- `filing-jira-tickets` passes Gherkin acceptance criteria as a fenced `gherkin` block under an `Acceptance criteria` heading, which holds the line breaks and keeps the criteria distinguishable from the description prose around them.

### Security

- Link and image targets are restricted to an allowlist of `http`, `https`, and `mailto`. These bodies are untrusted input, arriving from a model or caller rather than Jira's own editor, and markdown can name any scheme in a target, so a `javascript:` or `data:` target would otherwise reach Jira verbatim. The check covers both a link mark's `href` and the `url` of the media node an image converts to, and a target that fails to parse has to positively look relative to be kept, so an encoded spelling such as `javascript&colon;` cannot slip past. For a link, the covered text is kept and only the target is dropped. An image has no covered text, so the node goes with its target, and a body whose only content was that image falls back to its own source as inert text. Jira sanitizes on render, so this is defense in depth.

## [2.7.7] - 2026-10-21

### Fixed

- `link_issues` created every `Blocks` link inverted: asked for "A blocks B", it stored "B blocks A". The blocker now goes on the create payload's `inwardIssue` and the blocked item on `outwardIssue`, which is how Jira reads a `Blocks` link. The dry-run payload changes to match.
- The read-back check after a live link no longer reports an inverted link as verified. It reads the blocker's record and looks for the blocked item by role, independent of the create mapping, so the two can no longer share one mistake. A link that landed the wrong way round is reported as created inverted, with its link id.

**Action needed:** every `Blocks` link created with `link_issues` before 2.7.7 is inverted. Check each one in Jira's Linked Issues panel, delete it, and recreate it with this version. `Relates` links are symmetric and are unaffected.

## [2.7.6] - 2026-10-12

### Changed

- The bundled MCP server installs its dependencies with pnpm 12. The launch sequence fetches the pnpm version pinned in the server manifest on every start, so the plugin version moves with that pin to carry it to installed copies.

## [2.7.5] - 2026-10-07

### Fixed

- `get_issue` now renders an "Issue Links" section (link type, linked issue key, summary, and status), so links such as "is blocked by" are visible. Passing `fields: ["issuelinks"]` returns them too.

## [2.7.4] - 2026-09-23

### Changed

- The MCP launch sequence reads the Corepack version it fetches from the server manifest's `devDependencies`. Declaring Corepack as a dependency puts its version under the same update tooling as every other package, so the launch command never carries a version of its own that could drift from the one CI runs.

## [2.7.3] - 2026-09-17

### Fixed

- The optional `ATLASSIAN_JIRA_WRITE_TOKEN` is no longer reported among the plugin's missing environment variables. The MCP config now declares it with an empty default, which is how an optional variable is distinguished from a required one: a read-only install intends to omit it, so listing it alongside genuinely absent configuration read as a setup failure. Whether a live write can proceed is decided by the write tools themselves, where it already was. A dry run notes the absent token in its preview, and a `dryRun: false` call refuses before opening a connection.

## [2.7.2] - 2026-09-17

### Fixed

- The bundled MCP server now starts on Node.js releases that do not ship Corepack. The launch sequence fetches Corepack as a package through the `npm` bundled with every Node release, so the server manifest's `packageManager` field remains the single place the pnpm version is declared and its pinned integrity hash is still verified before pnpm runs.
- First launch installs only the packages needed to build and run the server. `typescript` and `@types/node` are declared alongside the runtime dependencies because the launch compiles from source, which leaves `vitest` as the only development-time package and keeps its dependency tree out of the startup path. A package published within the registry's minimum-age window anywhere in that tree, down to a transitive dependency of the test runner's bundler, would otherwise stop the server from starting.
- Dropped the server manifest's `devEngines.packageManager` declaration. `npm` treats a foreign package manager declared there as a hard failure and refuses to run in the directory at all, and pnpm ignores `packageManager` whenever both fields are present.

## [2.7.1] - 2026-09-14

### Changed

- Updated the MCP server runtime dependencies: `@modelcontextprotocol/sdk` to 1.30.0, `axios` to 1.20.0, and `zod` to 4.5.4.

## [2.7.0] - 2026-08-26

### Added

- **`add_issue_comment` MCP tool** (write, opt-in) — adds a plain-text comment to an existing Jira issue. Blank lines in the input split the text into separate ADF paragraphs. Defaults to a dry run that returns the exact payload without sending it; a live post requires an explicit `dryRun: false` and `ATLASSIAN_JIRA_WRITE_TOKEN`, matching the existing `create_issue`/`link_issues` write tools. Rejects a whitespace-only body so a live post can never send an empty comment payload.

## [2.6.0] - 2026-08-04

### Added

- **`filing-jira-tickets` skill** — files work items that stand on their own: reads the target project's create screen first, translates work into real ticket titles and criteria placed in whatever field the project provides, previews each payload and takes approval before writing it, then wires and verifies dependency links. Approval is the default and only an explicit instruction skips it.

## [2.5.0] - 2026-08-03

### Added

- **`get_create_fields` MCP tool** (read-only) — reports a project's creatable issue types, and for a given type every field on the create screen with its field id, required flag, and allowed values. Lets callers discover a project's shape instead of hardcoding it, which matters because Bitwarden's projects differ: PM and SM expose an Acceptance criteria field, QA and VULN do not; VULN has no Story type; PLT's only creatable type is `Platform Initiative`.
- **`create_issue` MCP tool** (write, opt-in) — creates a single work item in any project. Defaults to a dry run that returns the exact payload without sending it; a live create requires an explicit `dryRun: false`. Carries no project-specific field knowledge: the issue type is a name Jira resolves, and anything beyond project/type/summary/description/parent/labels is passed through a `fields` object keyed by Jira field id.
- **`link_issues` MCP tool** (write, opt-in) — links two work items. For a dependency it takes `blockerKey` and `blockedKey` and applies Jira's inward/outward mapping internally, so the direction cannot be inverted by argument order. Also defaults to a dry run.
- **Optional `ATLASSIAN_JIRA_WRITE_TOKEN`** — write capability is opt-in per install. The write tools are always listed and their dry-run paths always work; without this variable, a live write refuses to execute.

## [2.4.0] - 2026-07-24

### Added

- `assessing-jira-issue-relevance` skill for determining whether a single Jira issue still applies to the current codebase. Fetches the ticket along with its comments, linked issues, and parent epic; confirms which repositories are in scope before searching; greps for the code path the ticket describes; checks git history since the filed date; and returns a verdict (still relevant / partially addressed / no longer relevant / technically relevant but worth questioning / cannot determine) with `file:line` evidence. Intended for backlog cleanup — one ticket per invocation.
  - Works against any Bitwarden repository. Where the ticket does not name one outright, the skill infers the likely repo from the available signals and presents that inference for confirmation before searching anything, then orients itself by reading the confirmed repo's own `CLAUDE.md`/`README`.
  - Halts without a verdict if a repository in scope is not cloned locally and the user declines to clone it. Searching an absent repo returns no matches, which is indistinguishable from the code having been removed, and would otherwise produce a confident "no longer relevant" on a live ticket.
  - Ships scoped `allowed-tools` covering the four read-only Atlassian MCP tools the workflow calls, so routine use does not prompt for permission on every fetch.

## [2.3.0] - 2026-07-15

### Added

- Three read-only Jira Agile MCP tools that expose the MCP server's existing (previously unexposed) Agile API client methods:
  - `list_boards` — list Jira Agile boards, optionally filtered by project
  - `get_sprints` — list sprints for a board, optionally filtered by state (active/future/closed)
  - `get_sprint_issues` — list all issues in a sprint
- Documented the granular Jira Software OAuth scopes (`read:board-scope:jira-software`, `read:project:jira`, `read:sprint:jira-software`, `read:issue-details:jira`, `read:jql:jira`) required by the board/sprint tools — the Agile `/rest/agile/1.0` API is not covered by the classic `read:jira-work` scope

### Changed

- Extracted the shared issue formatter into `src/utils/format-issue.ts`, reused by `search_issues` and `get_sprint_issues` instead of duplicating it per tool

## [2.2.8] - 2026-07-01

### Security

- Updated the bundled MCP server's pinned pnpm toolchain from 11.5.2 to 11.8.0 to address CVE-2026-55180 (GHSA-3qhv-2rgh-x77r), where pnpm repository config could expand environment secrets into registry requests before scripts run

## [2.2.7] - 2026-06-08

### Changed

- Migrated the bundled MCP server's tooling from npm to pnpm (pinned `pnpm@11.5.2`, installed via Corepack) as part of the repo-wide migration. **Consumers now need Corepack** (bundled with Node.js) and Node.js 22+; npm is no longer used to install or build the server

## [2.2.6] - 2026-06-05

### Changed

- Updated bundled MCP server dependencies to new major versions, with minor source and test adjustments for compatibility

## [2.2.5] - 2026-06-02

### Added

- Commit `package-lock.json` for the bundled MCP server so every consumer install (which runs `npm install` at MCP startup) resolves the same pinned transitive dependency tree

### Changed

- CI now installs the MCP server with `npm ci` against the committed lockfile, with npm caching enabled

## [2.2.4] - 2026-06-02

### Added

- CI workflows (`atlassian-mcp-server-build.yml`, `atlassian-mcp-server-test.yml`) that build and test the bundled Atlassian MCP server, path-scoped so they only run when the MCP server changes
- `.nvmrc` at the repository root pinning Node 24 for all workflows

### Changed

- Raised the bundled MCP server's `engines.node` requirement from `>=18.0.0` to `>=24.0.0`

## [2.2.3] - 2026-04-15

### Changed

- Apply prettier formatting to markdown and JSON files

## [2.2.2] - 2026-04-15

### Fixed

- Removed invalid `view` option from `bodyFormat` parameter in `get_confluence_page_comments` — the Confluence REST API v2 only supports `storage` format for comment bodies

## [2.2.1] - 2026-04-14

### Security

- Update a dependency vulnerability

## [2.2.0] - 2026-04-03

### Added

- `get_issue_remote_links` MCP tool for fetching remote links attached to a Jira issue
- `researching-jira-issues` skill for deep Jira issue reads with linked issue traversal and Confluence follow-through
- Reference documents for custom field mappings and link type taxonomy

### Removed

- `atlassian-reader` plugin — superseded by this plugin's MCP tools and the new skill

## [2.1.0] - 2026-03-20

### Added

- `get_issue` now includes populated custom fields (e.g., "Replication Steps", "Recommended Solution") in an "Additional Fields" section with human-readable field names

## [2.0.0] - 2026-03-09

### Changed

- Migrated from direct site URLs to Atlassian API gateway (`api.atlassian.com`) for all API requests
- Replaced `ATLASSIAN_JIRA_URL` and `ATLASSIAN_CONFLUENCE_URL` env vars with single `ATLASSIAN_CLOUD_ID`
- Attachment URL validation now accepts any `*.atlassian.net` origin instead of exact origin match
- Attachment downloads now route through the API gateway for scoped token compatibility

### Added

- Support for Atlassian scoped API tokens (requires gateway routing)

### Migration

- Remove `ATLASSIAN_JIRA_URL` and `ATLASSIAN_CONFLUENCE_URL` environment variables
- Add `ATLASSIAN_CLOUD_ID` (find yours at `https://your-domain.atlassian.net/_edge/tenant_info`)

## [1.1.1] - 2026-03-09

### Fixed

- Fix `extractPlainText` silently dropping smart links (Figma, Confluence URLs), lists, mentions, and other rich ADF content from Jira descriptions
- Add handlers for 15 ADF node types: inlineCard, blockCard, embedCard, mention, emoji, status, date, media, bulletList, orderedList, blockquote, expand, nestedExpand, rule, and table
- Preserve link URLs from text node marks and inlineCard nodes in `extractPlainTextTruncated`
- Grow test coverage from 27 to 118 cases

## [1.1.0] - 2026-03-07

### Added

- Confluence client layer with Basic Auth using `ATLASSIAN_CONFLUENCE_URL` and `ATLASSIAN_CONFLUENCE_READ_ONLY_TOKEN` env vars (falls back to Jira credentials)
- 6 Confluence tools:
  - `get_confluence_page` — retrieve page content, metadata, and title by ID
  - `get_confluence_page_comments` — get footer and inline comments with optional replies
  - `get_child_pages` — list child pages of a given parent for hierarchy navigation
  - `search_confluence` — search pages by space key and/or title
  - `search_confluence_cql` — search content using Confluence Query Language (CQL)
  - `list_spaces` — list accessible Confluence spaces with type filtering
- `download_attachment` tool for downloading Jira attachments as Base64 with configurable size limits
- Optimized Confluence HTML-to-markdown transformation for reduced token consumption
- Confluence environment variable passthrough in `.mcp.json`
- Unit tests for Confluence auth, client, content formatting, and input validation

## [1.0.1] - 2026-03-06

### Fixed

- Fix MCP server startup command to install dependencies and build before execution

## [1.0.0] - 2026-02-23

### Added

- Custom MCP server with 4 read-only Jira tools
  - `get_issue`, `search_issues`, `get_issue_comments`, `list_projects`
- Jira client layer with Basic Auth using `ATLASSIAN_*` environment variables
- Optimized ADF-to-plaintext transformation for reduced token consumption
- Unit test suite using vitest covering validation, auth, ADF extraction, and formatting

### Fixed

- Add domain-specific terms to `.cspell.json` for spell-check compatibility
- Extract shared `extractPlainText` ADF utility to eliminate duplication
