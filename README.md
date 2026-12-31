# Bitwarden AI Plugin Marketplace

A curated collection of plugins for AI-assisted development at Bitwarden. Enables discovery and distribution of quality-controlled plugins for use with Claude Code.

## Available Plugins

| Plugin                                                                    | Version | Description                                                                                                                                                                                |
| ------------------------------------------------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [bitwarden-abacus-tools](plugins/bitwarden-abacus-tools/)                 | 1.6.0   | Abacus profile: which Bitwarden skills Abacus uses at each step: Jira issues to plan, risk assessment, code review, commit and PR conventions to land.                                     |
| [bitwarden-ai-telemetry](plugins/bitwarden-ai-telemetry/)                 | 1.5.1   | Claude Code hooks emitting metadata-only AI-usage telemetry (session, identity, git-linkage, MCP) tagged with the signed-in account email via OTLP                                         |
| [bitwarden-tech-lead](plugins/bitwarden-tech-lead/)                       | 3.1.0   | Tech lead for technical planning, architecture coherence, and surfacing patterns to Technical Strategy Ideas                                                                               |
| [bitwarden-shepherd](plugins/bitwarden-shepherd/)                         | 1.0.1   | Champion of a technical strategy — shepherds a TSI through evaluation into the funnel, then through to adoption                                                                            |
| [bitwarden-adr-tools](plugins/bitwarden-adr-tools/)                       | 1.0.0   | Architecture Decision Record tools: checking designs and plans against the ADR catalog, locating and summarizing ADRs                                                                      |
| [bitwarden-atlassian-rovo-tools](plugins/bitwarden-atlassian-rovo-tools/) | 1.0.0   | Jira and Confluence reads through Atlassian's Rovo MCP server (v2) with your own sign-in, including a deep Jira issue research skill                                                       |
| [bitwarden-atlassian-tools](plugins/bitwarden-atlassian-tools/)           | 2.9.2   | Atlassian access via MCP server with deep Jira issue research skill and opt-in Jira write tools                                                                                            |
| [bitwarden-beads-tools](plugins/bitwarden-beads-tools/)                   | 0.1.0   | Tools that complement the beads (`bd`) issue tracker, including a live pane and status line of the project's open, in-progress, and blocked beads                                          |
| [bitwarden-code-authoring](plugins/bitwarden-code-authoring/)             | 0.2.0   | Code authoring habits loaded into every session before code is written, through a session-start hook                                                                                       |
| [bitwarden-code-review](plugins/bitwarden-code-review/)                   | 3.1.0   | Autonomous code review agent following Bitwarden engineering standards with GitHub integration                                                                                             |
| [bitwarden-delivery-tools](plugins/bitwarden-delivery-tools/)             | 4.2.2   | Delivery lifecycle skills: initiative funnel navigation, work transitions, architectural judgment, feature flags, commits, PRs and stacks, security-disclosure checks, preflight, labeling |
| [bitwarden-designer](plugins/bitwarden-designer/)                         | 0.1.0   | Product designer persona: Code of Conduct and 30/60/90 critique, critique facilitation; dispatches into bitwarden-design-tools                                                             |
| [bitwarden-design-tools](plugins/bitwarden-design-tools/)                 | 0.1.0   | Design toolkit: content style guide, Figma Dev Mode MCP, Bitwarden brand application, handoff prep, Design System governance, Product and Design Jira                                      |
| [bitwarden-devops-engineer](plugins/bitwarden-devops-engineer/)           | 0.3.1   | DevOps engineering assistant: workflow compliance linting, action security auditing, and org-wide CI/CD remediation                                                                        |
| [bitwarden-doc-parity](plugins/bitwarden-doc-parity/)                     | 1.1.0   | Keeps docs current with the code they describe: session instructions, a Stop-hook tripwire, a semantic verification skill, and a CI review face                                            |
| [bitwarden-github-tools](plugins/bitwarden-github-tools/)                 | 0.1.0   | GitHub tools for Bitwarden: cross-repo code and feature discovery across the bitwarden organization                                                                                        |
| [bitwarden-init](plugins/bitwarden-init/)                                 | 1.2.2   | Initialize and enhance CLAUDE.md files with Bitwarden's standardized template format                                                                                                       |
| [bitwarden-mailcatcher-tools](plugins/bitwarden-mailcatcher-tools/)       | 1.0.0   | Reads verification links, magic links, and other action links from the local Bitwarden Mailcatcher inbox                                                                                   |
| [bitwarden-product-analyst](plugins/bitwarden-product-analyst/)           | 0.1.7   | Product analyst agent for creating comprehensive Bitwarden requirements documents from multiple sources, and writing user-facing release notes                                             |
| [bitwarden-retrospective-tools](plugins/bitwarden-retrospective-tools/)   | 1.2.0   | Daily or weekly work recap, in RAG standup format, built from your Claude Code session logs, GitHub activity, and Jira and Confluence activity                                             |
| [bitwarden-security-engineer](plugins/bitwarden-security-engineer/)       | 2.2.0   | Application security engineering: vulnerability triage, threat modeling, and secure code analysis                                                                                          |
| [bitwarden-software-engineer](plugins/bitwarden-software-engineer/)       | 1.1.0   | Software engineer agent for a Bitwarden product team. Implements stories, tasks, and bugs with code quality, performance, security, and team comms in mind.                                |
| [bitwarden-stripe-tools](plugins/bitwarden-stripe-tools/)                 | 1.0.0   | Read-only Stripe test-mode queries, invoice previews, and test-clock advancement through a guarded CLI wrapper                                                                             |
| [bitwarden-testing-tools](plugins/bitwarden-testing-tools/)               | 2.1.0   | Testing tools for Bitwarden: test coverage and Testmo case review, test layer recommendations, manual test cases, requirement readiness, test plans, and QA manual regression runs.        |
| [bitwarden-testmo-tools](plugins/bitwarden-testmo-tools/)                 | 1.0.0   | Testmo API access: create test runs from reviewable filter specs, one or many per pass, with dry-run, milestone linkage, and duplicate checks                                              |
| [bitwarden-writing-tools](plugins/bitwarden-writing-tools/)               | 1.0.0   | Technical writing tools: lints engineering prose for AI-sounding language and unsupported claims, and fixes it in place                                                                    |
| [claude-config-validator](plugins/claude-config-validator/)               | 2.3.1   | Validates Claude Code configuration files for security, structure, and quality                                                                                                             |
| [claude-retrospective](plugins/claude-retrospective/)                     | 1.1.1   | Analyze Claude Code sessions to identify successful patterns and improvement opportunities                                                                                                 |

## Usage

### Adding this marketplace to Claude Code

```bash
# Short form (GitHub owner/repo)
/plugin marketplace add bitwarden/ai-plugins

# Full GitHub URL
/plugin marketplace add https://github.com/bitwarden/ai-plugins
```

After adding the marketplace, restart Claude Code for the changes to take effect.

You can also use `/plugin` interactively to manage marketplaces and plugins through a guided interface.

### Installing plugins

Once the marketplace is added, install plugins using:

```bash
/plugin install plugin-name@bitwarden-marketplace
```

Plugins are installed to `~/.claude/plugins/` by default. Restart Claude Code after installing for the plugin to become active.

### Keeping plugins up to date

Third-party marketplaces don't auto-update by default. To enable automatic updates, open `/plugin`, go to **Marketplaces**, select this marketplace, and choose **Enable auto-update**. Claude Code will then refresh marketplace data and update installed plugins at startup.

You can also update manually at any time:

```bash
/plugin marketplace update bitwarden-marketplace
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for plugin development guidelines, structure requirements, versioning rules, and the review process.

## Documentation

- [Claude Code Plugins Guide](https://docs.claude.com/en/docs/claude-code/plugins.md)
- [Plugin Reference](https://docs.claude.com/en/docs/claude-code/plugins-reference.md)
- [Plugin Marketplaces](https://docs.claude.com/en/docs/claude-code/plugin-marketplaces.md)
- [Validation Scripts](https://github.com/bitwarden/gh-actions/tree/main/validate-ai/scripts)
