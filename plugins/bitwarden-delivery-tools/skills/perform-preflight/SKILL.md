---
name: perform-preflight
description: Quality gate checklist to run before committing or creating a PR, with a section covering the current branch when it is one layer of a stack, where a failed rebase check may rebase and restack that layer when it has no pull request yet. Use when finishing implementation, checking work quality, or preparing to commit. Triggered by "preflight", "self review", "ready to commit", "check my work", "quality gate". Gating a whole stack layer by layer belongs to stacking-pull-requests, which calls this per layer.
---

# Preflight Checklist

Run this checklist before committing or creating a PR. Consult the repo's CLAUDE.md for platform-specific commands (test runner, linter, formatter).

## Tests

- [ ] Run tests for affected modules (consult CLAUDE.md for commands)
- [ ] New code has test coverage
- [ ] No existing tests broken

## Code Quality

- [ ] Lint and format pass (consult CLAUDE.md for commands)
- [ ] No TODO comments without Jira ticket references
- [ ] Public APIs documented per repo convention (KDoc, DocC, XML docs, etc.)

## Bitwarden Security

- [ ] Zero-knowledge architecture preserved — no unencrypted vault data logged, persisted, or transmitted
- [ ] Sensitive data uses platform-appropriate secure storage (consult CLAUDE.md Security Rules)
- [ ] No sensitive data in log statements

## Architecture

- [ ] Changes follow patterns in CLAUDE.md and architecture docs
- [ ] Dependency injection and error handling follow repo convention
- [ ] String resources added to the correct location (if applicable)

## Stacked Branches

Only applies when the current branch is one layer of a stack. Check `gh extension list` for a `github/gh-stack` row; without it, skip this section and do not mention it. With it, run `gh stack view --json` without a pipe so its exit status survives, and do this section only if it exits `0` **and** its payload names the current branch. Read the open-pull-request status and layer position from that same payload. A caller may assert the branch is a layer instead of letting the probe run.

When the extension is present but the section is skipped, say so in one line with the reason and leave its checkboxes unchecked. `${CLAUDE_PLUGIN_ROOT}/skills/perform-preflight/references/stacked-branches.md` has the exact skip wording and the fields a caller assertion must carry.

**The commit stop.** Stop, and defer the fix to `Skill(stacking-pull-requests)` Step 5, when all three hold: this layer has an open pull request, a commit is about to land on it, and at least one layer sits above it.

**Do not take the commit stop when any of these holds:** the pass is gate-only with no commit; this is the topmost layer; or the invocation explicitly states it is `stacking-pull-requests` Step 2 or Step 5.

- [ ] This layer passes the Tests and Code Quality checks above with only the layers below it present
- [ ] This layer is rebased on its parent — `git merge-base --is-ancestor "<parent-branch>" HEAD` exits 0; exit 1 means not rebased, and any other status means the ref did not resolve, so report the checkbox unverifiable rather than failed
- [ ] This layer references no code that lands in a layer above it (checked by inspection; report it that way)

`<parent-branch>` comes from the payload entry below this one, or from a caller assertion. **Validate it against `^[A-Za-z0-9][A-Za-z0-9._/-]*$` and quote it before composing the command, whichever source it came from**, and report the checkbox unverifiable if it fails. On the bottom layer, report the checkbox unverified rather than substituting the stack base. Report an unverified or unverifiable checkbox in its own line, as the reference shows, never as a pass.

The reference carries the reasoning behind each rule here and both branches for a failed rebase checkbox. `Skill(stacking-pull-requests)` owns walking the rest of the stack and whether the `gh-stack` tooling is available at all.

## On Failure

If any check fails, fix the issue before proceeding — with one conditional exception. A failed **rebase checkbox** turns on whether the layer already has an open pull request: with no pull request yet and `Skill(gh-stack)` resolvable, confirm with `AskUserQuestion`, naming this layer and every layer above it that gets rewritten, then rebase it on its parent and restack the layers above; if `gh-stack` is not resolvable or the user declines, report the checkbox failed and stop, and treat a confirmation that cannot be obtained as a decline; with one already open, report it and stop rather than fixing it here. This rebase-checkbox stop is separate from the commit stop, and no caller is exempt from it, Step 5 included. `${CLAUDE_PLUGIN_ROOT}/skills/perform-preflight/references/stacked-branches.md` has both branches in full.

For test failures, diagnose the root cause rather than skipping. For lint/format failures, run the repo's auto-fix command if available. If a check cannot be resolved, flag it to the user with the specific failure output.
