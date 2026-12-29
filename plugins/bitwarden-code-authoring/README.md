# bitwarden-code-authoring

Puts a short list of code authoring habits in front of Claude at the start of every session, before any code is written.

Reviewers of AI-written code raise the same things repeatedly: comments that restate the code, tests that pass whether or not the code works, lists left out of order, feature code in another team's files. Review skills catch these after the code exists. This plugin states them first.

## Design

A `SessionStart` hook injects the [code authoring habits](./hooks/code-authoring-instructions.md) into every session as additional context. The plugin has no skills, commands or agents, so there is nothing to invoke.

The text is short on purpose, because every session pays for it. It holds only habits that apply in any repository and any language. A habit that belongs to one repository goes in that repository's `CLAUDE.md` or skills, and the text says those win where they differ.

## How it relates to other plugins

| Plugin                     | Relationship                                                                                                                           |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `bitwarden-code-review`    | Finds problems after the code is written. This plugin aims to leave it less to find.                                                   |
| `bitwarden-delivery-tools` | `perform-preflight` checks a change before a commit or pull request. This plugin applies while the change is written.                  |
| `bitwarden-doc-parity`     | Uses the same hook to inject documentation obligations. The two texts do not overlap.                                                  |
| `bitwarden-init`           | Its user modules copy similar guidance into a personal `CLAUDE.md` once. This plugin delivers it every session and updates on release. |

## Installation

```bash
/plugin install bitwarden-code-authoring@bitwarden-marketplace
```

Restart Claude Code after installing so the hook loads.

A change to the habits reaches a session only after the installed plugin is updated. Turn on auto-update for the marketplace in `/plugin`, or update the plugin there by hand.

## Usage

The plugin needs no invocation. To confirm it is active, ask Claude in a new session what code authoring habits it was given.

## Changing the habits

Edit [`hooks/code-authoring-instructions.md`](./hooks/code-authoring-instructions.md). Add a habit only when it applies in every repository and reviewers have raised it more than once. Keep the file within 9,000 characters: Claude Code shows only a 2,000-character preview of hook context over 10,000.

## Testing

```bash
./hooks/code-authoring-context.test.sh
```

The test checks the JSON the hook emits, that the context fits the character budget, and that the hook exits quietly when `jq` or the instructions file is missing.

## Requirements

- `bash` and `jq` on `PATH`. The hook fails open: when either is missing, sessions proceed without the text.
