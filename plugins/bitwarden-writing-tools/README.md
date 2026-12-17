# Bitwarden Writing Tools Plugin

Technical writing tools for Bitwarden engineers.

## Overview

This plugin holds skills that act on engineering prose: documentation, ADRs, READMEs, code comments, commit messages, PR descriptions, and release notes. It depends on no other plugin, so any plugin can compose it without creating a dependency cycle.

Skills can be invoked individually. See the table below for what ships today.

## Skills

| Skill              | What It Does                                                                                                                                                                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `linting-ai-prose` | Reviews engineering prose for AI-sounding patterns, filler, and claims the source or diff does not support, then replaces the problem text in place. Leaves clean text alone. Pasted text comes back edited in the reply instead of in a file. |

The patterns the skill checks for were written in-house for this plugin. They are not adapted from a third-party style guide.

## Installation

```bash
/plugin install bitwarden-writing-tools@bitwarden-marketplace
```

## Usage

Skills activate based on natural-language triggers:

```
Review this README for fluff before I open the PR
```

## Evals

`evals/linting-ai-prose/` holds the skill's eval cases and trigger queries. They run on demand and CI does not run them. See the README in that directory for the commands.
