---
name: stacking-pull-requests
description: 'Break one change into a stack of dependent pull requests in a Bitwarden repository — plan the layers, carry the ticket key, the conventional-commit type prefix that drives the t: label, the PR template, and the ai-review label onto every layer, gate each layer, submit the chain, address review feedback on a lower layer, and merge the stack. Triggered by "stack these PRs", "stacked diffs", "split this into dependent PRs", "comment on the bottom PR of my chain", "land the whole chain". Not for a single-branch pull request (that is creating-pull-request) or one change fanned across many repositories (that is force-multiplier).'
---

# Stacking Pull Requests

A stack turns one large change into a chain of branches, each rooted on the one below it, where every layer is its own pull request reviewed against its parent rather than against trunk. Reviewers see one concern at a time.

The mechanics belong to GitHub: `Skill(gh-stack)` documents the `gh stack` command surface, its non-interactive flags, and the traps that hang an agent, and this skill does not restate it. The only `gh stack` commands written out here are Step 0's checks, Step 1's registration, Step 6's merge, and the submission sequence in `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md`, which stays usable on its own. This skill owns what GitHub's tooling knows nothing about: Bitwarden's per-PR conventions, multiplied by the number of layers, which `gh stack submit` cannot carry.

## Step 0 — Confirm stacks are available

Stacks depend on an external extension that is not installed by default, plus the skill that ships with it. Check both before planning anything.

- **Extension.** `gh extension list` must show a `github/gh-stack` row. If it is absent, offer `gh extension install github/gh-stack`. An install counts immediately.
- **Skill.** A `gh-stack` skill must be resolvable — from a plugin, a `--plugin-dir` load, or a `SKILL.md` at `.claude/skills/gh-stack/` or `~/.claude/skills/gh-stack/`. Check the available-skills listing for the name. `Glob` those two paths only to tell _not installed_ from _installed but not yet loaded_; a hit is never grounds for continuing. Do not probe by invoking `Skill(gh-stack)`. `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/installing-gh-stack.md` has the install procedure, including the SHA to record and the pre-install read.

**Continue only when both are usable in this run.** A skill installed during this run is not: it stays unresolvable until Claude Code restarts. If either is missing, name which one and its remedy, and ask whether to install it.

**When either stays unusable** — the user declines, an install fails, or the skill was installed but is not yet loaded — this run cannot stack. Decide whether the branch can ship as one pull request with the table below; its exit-`9` row also applies once both are usable:

| Situation                                                                                    | Disposition                                                                                                                                                                                                                                                                                |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Extension present; `gh stack view --json` exits `0` and its payload names the current branch | Report that this branch is already a layer and stop                                                                                                                                                                                                                                        |
| Extension present; exit `9`                                                                  | Ask whether this branch is one layer of a stack. On no, single-PR fallback. On yes or cannot say, stop, and say that stacked PRs have to be enabled for this repository before it can ship as a stack. Use the answer `creating-pull-request` handed off, if any, rather than asking again |
| Extension present; any other status                                                          | Single-PR fallback                                                                                                                                                                                                                                                                         |
| Extension absent                                                                             | Ask whether this branch is one layer of a stack. On no, single-PR fallback. On yes or cannot say, stop, and say that installing the extension lets the next attempt either submit it as a stack or confirm it is not one                                                                   |

The single-PR fallback hands off to `Skill(creating-pull-request)`, stating that the stack path was tried and is unavailable for this run, so it proceeds as one PR instead of routing back here. After a successful skill install, say the install succeeded and that a restart enables the stack path, rather than reporting a decline. Never continue into Step 1 on an unresolvable skill.

**Existing stack state.** Once both are usable, invoke `Skill(gh-stack)` and run `gh stack view --json` without a pipe, so its exit status survives:

- Exit `0` with a payload naming the current branch: the branch is already in a stack, Step 1's second entry shape.
- Exit `9`: the repository does not have stacked PRs enabled, so nothing here can be submitted as a stack. Follow the exit-`9` row of the table. When `creating-pull-request` handed off with the user's answer to that question, use it rather than asking again.
- Anything else: not in a stack.

`${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/installing-gh-stack.md` has what each exit status means and the reasoning behind each disposition.

## Step 1 — Plan the layers before writing code

Layer boundaries are a design decision, and retrofitting them onto a finished branch is the expensive way to discover that. Decide the chain first.

Two properties make a layer a real layer:

- **Independently reviewable.** It is one coherent concern a reviewer can judge without the layers above it.
- **Independently green.** It builds, lints, and passes its tests with only the layers below it present. A layer that is red on its own is not reviewable and cannot merge, since `gh stack merge` lands the chain bottom-to-top.

Foundational work goes at the bottom, consumers above it. If code in one layer depends on code in another, the dependency belongs in the same layer or a lower one — never a higher one.

**Don't stack when:** the change fits comfortably in one PR; the layers cannot be made independently green; or the work is the same change repeated across many repositories, which is a fan-out rather than a chain and belongs to `Skill(force-multiplier)`.

Confirm the planned layers with the user before creating branches. Name each layer's concern and the Jira ticket the stack serves. One ticket normally spans the whole stack.

**Then build the layers.** Step 2 assumes every planned layer already exists as a branch with its commits on it, and three entry shapes reach it:

- **Nothing written yet.** Create each branch on the one below it and write the layers bottom-up. Run Step 2's gates on each layer before writing the next, so a mistake is caught once rather than repeated in every layer above it. These are early checks: Step 2 still gates the finished stack bottom-up and produces the record Step 4 previews, re-gating any layer changed since its early check.
- **Already in a stack**, which is what exit `0` in Step 0 reports. The layers exist; add to them rather than rebuilding, and see the submission reference for appending a layer to a stack already on GitHub.
- **One oversized branch already written**, which is how most requests here arrive ("split this into dependent PRs", "I want stacked diffs instead of one 2000-line review"). Decide which existing commits belong to which layer before moving anything, then redistribute them. Whether a commit is foundation or consumer is the planning judgment this skill owns; the branch and rebase mechanics are `Skill(gh-stack)`'s.

**Register the layers as a stack.** On the first and third shapes the branches are not yet a stack, and `gh stack push` exits `2` without one, after every layer has been gated and previewed. Validate every layer name and `<stack base>` against the allowlist in `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md` first, since two of the shapes take names from the repository. Then run `gh stack init --base "<stack base>" "<layer-1>" "<layer-2>" …`, which adopts branches that exist and creates the ones that do not. Use `init`, not `gh stack add`: `add` only extends a stack that already exists, and on a branch outside one it exits `2`. `<stack base>` is the branch layer 1 was cut from — trunk usually, but `rc`, `hotfix-rc`, or another release branch. Always name it: a stack registered against the repository default branch submits its bottom layer at trunk. Confirm with `gh stack view --json` before moving on.

Each layer's first commit takes the full format from `Skill(committing-changes)`.

## Step 2 — Gate every layer, not just the top

Both delivery gates are per-PR, so in a stack they run per layer.

- `Skill(perform-preflight)` on each layer, including its Stacked Branches section. Check out each layer in turn, bottom to top, and **say that this step is gating and committing nothing** — on a stack already on GitHub every layer has an open pull request, and that section otherwise stops on the bottom layer. Bottom-up matters because a failed rebase checkbox on a lower layer restacks everything above it once the user confirms, and gating top-down would record results for commits the restack then replaces. If `perform-preflight` reports the rebase checkbox failed, for whatever reason, stop the walk, name the layer and why, and do not continue to Step 3 or Step 4: the layer is still off its parent.
- The code-review gate from `Skill(creating-pull-request)` Step 1b, per layer. **State that `stacking-pull-requests` Step 2 is the caller and that only 1b is wanted**; an unnamed call is treated as a new single pull request and opens one outside the submission sequence. Both review paths default to `origin/HEAD`, so they re-review every layer below; that step's "Scoping to one layer of a stack" paragraph says which path can be scoped and what to record when it cannot.

**Record what each gate produced**, since Step 4's preview has no other source for it: the review path (`Standard`, `Substantial`, or a user-volunteered skip), every deferred CRITICAL or IMPORTANT finding, whether the review was scoped to this layer alone, and what `perform-preflight` reported for its Stacked Branches section. A skip there must reach the preview, or a layer whose stack checks never ran renders as `preflight: pass`. The review path, deferred findings, and scoping limitation also go into that layer's PR body; the preflight report goes only in the preview.

**Tell the reviewer where the layer sits.** A lower layer legitimately adds code with no caller yet, because the caller lands above it. State the layer's position and what lands above it in the review request, otherwise a reviewer reasonably reads incomplete-by-design work as dead code.

## Step 3 — Give every layer its Bitwarden conventions

Each layer is a pull request, so each layer needs the same conventions a single-branch PR does. Invoke `Skill(applying-pr-conventions)` **once per layer** to compose them.

That skill returns a title, a body, the resolved `t:` label, and a label choice, and never reviews, previews, pushes, or creates, which is what makes it safe to call in a loop. Keep each layer's `t:` value for Step 4's preview. Do not route layers through `Skill(creating-pull-request)` instead: it ends in its own per-PR preview and `gh pr create`, outside the stack's preview and submission sequence.

Three things this step settles once and passes into every invocation as settled, rather than letting each layer decide:

- **The security verdict.** Invoke `Skill(applying-security-disclosure-policy)` once for the stack before the first layer, then pass the verdict, and on `Yes` its wording rules, into every layer's invocation; `applying-pr-conventions` skips its own check when a verdict is already settled. Tell it each time that Step 4's preview collects the author's approval. On `Stop`, stop the whole stack before composing anything and report the reason and remedy.
- **The label.** Ask it on the first layer and pass the answer into the rest as settled. `applying-pr-conventions` follows a caller's settled value over its defaults, but only when the caller states it in that invocation. On a `Yes` verdict, recommend `No label` with the reason that skill gives.
- **The ticket key.** One ticket normally spans the stack, so the key repeats on every layer. Never a `VULN-*` key.

The type keyword is the opposite — chosen per layer, since a stack often mixes `feat` and `refactor`. Each layer's body also states its own position in the chain, which is the other reason the body cannot be composed once and reused.

**Pass each layer's gate record into its own invocation**: the review path taken, any skip the user volunteered, its deferred CRITICAL and IMPORTANT findings, and any scope limitation, such as a review not scoped to the single layer. `applying-pr-conventions` records only what the caller hands it, so without this every layer's body is silent on its own gate.

**`gh stack submit` cannot carry any of this.** It has no title, body, or label flag, and run without a terminal, as an agent always runs it, it generates titles with no type prefix whether or not `--auto` is passed; its interactive editor needs a human at the keyboard. A stack submitted that way ships N pull requests with no `t:` label and no template body. `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md` has the two paths that do work and the commands for each.

## Step 4 — Preview the whole stack, then submit

`creating-pull-request` shows one submission preview per PR. For a stack, show one preview covering every layer, because a wrong base is the failure this catch-net exists for and it is only visible when the chain is laid out together:

```
═══════════════════════════════════════
  STACK SUBMISSION PREVIEW
═══════════════════════════════════════
Target repo:    <owner/repo>
Stack base:     <stack base>   (trunk, or the release branch layer 1 was cut from)
Draft:          <Yes / No>   (Step 6 runs `gh pr ready` on every draft before merging)
AI review:      <ai-review / ai-review-vnext / No label>
Security fix:   <No, or: Yes (<signal>)  →  wording rules applied to every title, body, and the commits about to be pushed>

  1. <branch>   base: <stack base>  <full title>   → t:<label>
       preflight: <pass | Stacked Branches skipped: reason | rebase unverified: reason>   review: <Standard | Substantial | Skipped (user request)>   deferred: <N>
  2. <branch>   base: <layer 1>     <full title>   → t:<label>
       preflight: <pass | Stacked Branches skipped: reason | rebase unverified: reason>   review: <Standard | Substantial | Skipped (user request)>   deferred: <N>
  3. <branch>   base: <layer 2>     <full title>   → t:<label>
       preflight: <pass | Stacked Branches skipped: reason | rebase unverified: reason>   review: <Standard | Substantial | Skipped (user request)>   deferred: <N>

Commits (not yet on origin; commits already pushed are out of scope):
<one line per commit about to be pushed, across every layer: hash and subject, then its body>

Bodies:
---
<each layer's full body, exactly as it will be submitted>
---
═══════════════════════════════════════
```

Omit the `Commits:` block when the verdict is `No`. On `Yes`, check the stack before showing the preview, applying `Skill(creating-pull-request)` Step 2's rules for a security fix: a layer branch named for a `VULN-*` key means asking for a rename and stopping, and the commit listing runs with the top layer checked out, so its `HEAD` covers every layer below it. Only the top layer's `HEAD` can be reworded by amending; a rule-breaking commit anywhere below it counts as an older commit, so hand it back to the author and stop.

Confirm with `AskUserQuestion` before anything is pushed, offering submit / edit a layer / change the label / cancel. On `edit a layer`, apply the edit to that layer's stored title or body, then redisplay the whole preview and re-ask; on a `Yes` verdict, check the edit against the wording rules first and flag a conflict rather than applying it. On `change the label`, ask the label question here, keeping the `No label` recommendation on a `Yes` verdict, and apply the answer to every layer — do not re-enter `Skill(applying-pr-conventions)`, which would recompose all N titles and bodies and discard any layer edit just applied. Only submit on an explicit confirmation, then follow `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md`.

## Step 5 — Feedback on a lower layer

A comment on a lower layer gets fixed on that layer. Navigate down to it, commit the fix there, rebase the layers above it, and return. `Skill(gh-stack)` has the commands and the shared-branch and conflict traps.

**Say that this step is driving when you commit.** An open pull request plus a commit about to land is exactly what `Skill(perform-preflight)`'s commit stop catches, and `Skill(committing-changes)` runs that checklist before staging. State that `stacking-pull-requests` Step 5 is the caller and that the restack follows behind its own confirmation, and repeat the claim when `committing-changes` invokes `perform-preflight`.

Rebasing the layers above rewrites branches that already carry open pull requests and reviewer comments, and landing it means force-pushing each one. Treat that with the same discipline as Step 4: before rebasing, use `AskUserQuestion` to confirm, listing every layer that will be rewritten and force-pushed. Comments anchored to rewritten commits may be marked outdated, so say which PRs are affected rather than only how many.

A push can also cost approvals: the push of the fix to the lower layer, and the force-push of each layer above it. Before the confirmation, check each of those pull requests as **Checking whether a push costs approvals** in `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md` describes. In the confirmation, name the fixed layer and each layer above it whose diff the rebase changes, where they hold an approval that will need re-approval. A restack that leaves a layer's diff unchanged keeps its approval even when stale approvals are dismissed, so list such a layer only as a possible loss, and only when the stack base requires approval of the most recent push. When either source cannot be read, which for classic protection is usual without admin access, say so once at the top of the confirmation ("Your account can't read all of the stack base's approval rules, so approvals on changed layers are treated as lost") instead of flagging each layer, and list a layer whose diff stays unchanged as a possible loss. Before rebasing, record each layer's parent and tip commits. After the rebase and before force-pushing, compare each layer's diff with its diff before the rebase (`git range-diff <old-parent>..<old-tip> <new-parent>..<new-tip>`, where the diff is unchanged only when every pair is marked `=`); if a layer the confirmation did not name as changing now has a different diff, confirm again. Ask a reviewer to re-approve a layer only once every layer below it is approved and settled, so the reviewer approves it once.

**Never pass `--accept-base-change`.** When a stack's base branch is deleted, GitHub moves the stack onto the repository default branch, and `gh stack sync` and `gh stack rebase` rebase onto it. On a stack rooted on `rc`, `hotfix-rc`, or a release branch, that moves release work onto trunk. If either command reports a base change or asks to drop commits from the old base, stop and ask the user.

Never patch a lower layer's problem at the top of the stack. It leaves the lower PR wrong on its own, and reviewers of that PR are looking at code that no longer reflects the fix. `Skill(bitwarden-code-review:addressing-code-review-comments)` still governs how to evaluate the feedback itself.

## Step 6 — Merging

Before confirming, run only the checks listed under "Before merging" in `Skill(managing-pull-requests)` on every layer, and show any failure in the confirmation. Do not run that skill's confirmation or `gh pr merge`. Step 4's confirmation authorized submission, not merging. Both actions here span every layer, so confirm again with `AskUserQuestion` before either, showing each PR number, its current draft state, and the merge method. Offer only the methods `gh repo view <owner/repo> --json mergeCommitAllowed,squashMergeAllowed,rebaseMergeAllowed` reports as allowed; when the stack base has a merge queue (a `merge_queue` rule in `gh api --paginate "repos/<owner>/<repo>/rules/branches/<stack base>"`, with `<owner>`, `<repo>` and the stack base checked as **Checking whether a push costs approvals** in `${CLAUDE_PLUGIN_ROOT}/skills/stacking-pull-requests/references/submitting-a-stack.md` describes), say the stack will be queued and offer no method. Marking a draft ready notifies reviewers and triggers label automation, and is reversible with `gh pr ready --undo`; the merge lands the whole chain into trunk and is not. Pass the confirmed method explicitly on the merge, unless a merge queue picks it — a bare `gh stack merge` reuses whichever method was last used, which is not necessarily the one just agreed.

Layers are normally created as drafts, and `gh stack merge` refuses a draft. Take the stack out of draft first: check each layer's state and run `gh pr ready <pr>` bottom to top on any still in draft. Check every PR and stack number read back from `gh stack view` against `^[0-9]+$` before composing `gh pr ready` or `gh stack merge` with it. Skipping this stalls the whole chain, since the merge is all-or-nothing. `gh pr ready` starts new workflow runs, so wait for them with `gh pr checks <pr> --required --watch` on each layer, then run the merge checks again on every layer and stop on any new failure before merging.

`gh pr merge` does not work on a stacked PR; `gh stack merge` lands the chain bottom-to-top, all or nothing. It checks only that each PR is open and not a draft, so GitHub still enforces Bitwarden's required checks when the merge runs, and a base branch with a merge queue takes the stack into the queue. It has no `--match-head-commit`, so record each layer's `headRefOid`, checked against `^[0-9a-f]{40}$`, as the pre-confirmation checks read it, and never update the record from a later check run. Compare against those heads right after the user confirms, after the post-ready checks, and again right before `gh stack merge`. If any layer changed, wait with `gh pr checks <pr> --required --watch` on it, run the checks again on it and confirm again with `AskUserQuestion`, naming the changed layers, before merging. After the user confirms again, record the changed layers' confirmed heads in place of the old ones; a confirmation is the only thing that updates the record. `Skill(gh-stack)` has the flags.

## Related skills

- `Skill(gh-stack)` — every `gh stack` command and its non-interactive flags. All mechanics live there.
- `Skill(applying-pr-conventions)` — the per-layer title, body, resolved `t:` label, and label choice this skill applies N times.
- `Skill(applying-security-disclosure-policy)` — the security verdict, settled once for the stack in Step 3.
- `Skill(managing-pull-requests)` — its "Before merging" checks, run on every layer in Step 6; its confirmation and `gh pr merge` do not run from here.
- `Skill(creating-pull-request)` — its Step 1b review gate, run per layer in Step 2; the rest of that workflow is the single-branch path and does not run from here.
- `Skill(perform-preflight)` — the per-layer quality gate, including its stack section.
- `Skill(committing-changes)` — commit format; in a stack, each layer's first commit carries the full format.
- `Skill(force-multiplier)` — the other multi-PR shape: one change across many repositories, in parallel rather than stacked.
- `Skill(bitwarden-code-review:addressing-code-review-comments)` — how to evaluate lower-layer feedback in Step 5. Ships with `bitwarden-code-review`; if that plugin is absent, evaluate the feedback without it rather than stopping.
