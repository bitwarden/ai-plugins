# Commit and Pull Request Flows

The commit and pull request skills compose one another, so a change to one skill's contract can ripple into every skill that calls it. These diagrams show those seams: which skill owns each decision, and where control passes between skills.

The `SKILL.md` files are authoritative. Where a diagram and a skill disagree, the skill wins and the diagram needs updating.

## Deciding whether the disclosure policy applies

`committing-changes`, `applying-pr-conventions`, and `force-multiplier` all branch on the verdict `applying-security-disclosure-policy` returns. Most changes leave at the first `No` without a Confluence fetch. A security-relevant change gets rules only from the fetched policy page, and anything short of usable rules is a `Stop`.

```mermaid
graph TD
    start[Verdict requested for one change]
    ticket{Ticket key in the branch<br/>or conversation?}
    lookup[get_issue]
    lookupOk{Ticket read?<br/>plugin missing counts as no}
    high{VULN link, VULN-* branch,<br/>Vulnerability-Resolution label,<br/>or the author said so?}
    heuristic{A fix touching auth, sessions,<br/>crypto, input validation,<br/>access control, or secrets?}
    lookupFailed{VULN-* branch, or<br/>the author said so?}
    ask[Ask the author once:<br/>does the policy apply?]
    answer{Author says yes?}
    no[Verdict: No<br/>no fetch]
    fetch[get_confluence_page<br/>for the policy page]
    fetched{Page fetched with a body?}
    usable{Usable wording rules<br/>for commits and PRs?}
    yes[Verdict: Yes<br/>signal and wording rules]
    stop[Verdict: Stop<br/>reason and remedy]

    start --> ticket
    ticket -->|yes| lookup
    ticket -->|no| high
    lookup --> lookupOk
    lookupOk -->|yes| high
    lookupOk -->|no| lookupFailed
    lookupFailed -->|yes| fetch
    lookupFailed -->|no| ask
    high -->|yes| fetch
    high -->|no| heuristic
    heuristic -->|yes| ask
    heuristic -->|no| no
    ask --> answer
    answer -->|yes| fetch
    answer -->|no| no
    fetch --> fetched
    fetched -->|no| stop
    fetched -->|yes| usable
    usable -->|no| stop
    usable -->|yes| yes
```

> _**Perspective:** For maintainers of the delivery skills, showing how `applying-security-disclosure-policy` reaches one of its three verdicts for a single change. Inside the one skill. Omits how callers act on each verdict, which the flows below show._

## Committing a change

The branch check runs before anything is staged, so work never lands on the default branch by accident. The disclosure check runs before any message is written, because a commit message can't be reworded once it's pushed. It is skipped when the caller passes a verdict it already settled, as `force-multiplier` does after its pilot. Only the first commit on a branch needs the full message format; followups can be a short summary, and on a security fix the wording rules still apply to it.

```mermaid
graph TD
    start[Commit requested]
    onDefault{On the repo's default branch?}
    newBranch[Ask for a branch name,<br/>offer a suggestion, switch]
    preflight[perform-preflight]
    blocked[Flag the failure to the user]
    disclosure{Security fix?<br/>applying-security-disclosure-policy}
    rules[Draft against the policy's wording rules,<br/>author approves the message]
    policyStop[Stop: policy unavailable or unusable,<br/>no message written]
    first{First commit on the branch?}
    typeKeyword[labeling-changes:<br/>type keyword and t: label]
    full[Ticket prefix, type keyword,<br/>imperative summary,<br/>why body when a source gives a reason]
    short[Short descriptive summary,<br/>worded per the rules on a security fix]
    done[Commit]

    start --> onDefault
    onDefault -->|yes| newBranch
    onDefault -->|no| preflight
    newBranch --> preflight
    preflight -->|pass| disclosure
    disclosure -->|No| first
    disclosure -->|Yes| rules
    disclosure -->|Stop| policyStop
    rules --> first
    preflight -->|unresolved failure| blocked
    first -->|yes| typeKeyword
    typeKeyword --> full
    first -->|no| short
    full --> done
    short --> done
```

## Opening a pull request

Preflight settles before the review because fixing a preflight failure can change the diff the review needs to see. The submission preview is the single point where every decision is visible together, and nothing is pushed until the user confirms it. Editing the label from the preview re-asks only the label, since re-entering `applying-pr-conventions` would recompose the title and body and discard an edit already made.

The security-fix decision comes before any title or body exists: `applying-pr-conventions` calls `applying-security-disclosure-policy` first, and its verdict decides how the strings are composed. On a security fix, the push publishes the branch's commits as well as the PR title, so the commits not yet on the remote are checked against the same wording rules before the preview. Commits already pushed are out of scope: this is a check before the push, and they're already public.

Routing comes first. A chain of dependent pull requests belongs to `stacking-pull-requests`, and so does a branch that is already a layer even when the request never says so, because the submission below passes no `--base`. Only the extension can read the branch, so without it the request proceeds as one pull request with no question asked. Two entries arrive from that skill already routed and are never handed back: the fallback it takes when the `gh-stack` tooling is unusable, which runs the whole workflow, and a single layer's review gate, which runs step 1b alone and returns.

```mermaid
graph TD
    start[PR requested]
    routed{Entered from<br/>stacking-pull-requests?}
    gateOnly[Run the review gate only,<br/>return the result]
    extProbe{gh-stack extension<br/>installed?}
    layerProbe{gh stack view --json:<br/>is this branch a layer?}
    handoff[Hand off to stacking-pull-requests]
    askLayerPr{exit 9: ask the user,<br/>is this branch a layer?}
    preflightDone{Preflight passed?}
    runPreflight[Run perform-preflight]
    preflightFailed[Stop and report the failure]
    depth{How deep is the change?}
    standard[code-review-local]
    substantial[performing-multi-agent-code-review]
    assess[Assess findings with the user:<br/>fix each, or record it as deferred]
    clean[Remove untracked review output]
    disclosure{Security fix?<br/>applying-security-disclosure-policy}
    conventions[applying-pr-conventions:<br/>title with its type from labeling-changes,<br/>body, ai-review label]
    secureConventions[applying-pr-conventions under the wording rules:<br/>no VULN-* key anywhere,<br/>No label recommended for AI review]
    policyStop[Stop: policy unavailable or unusable,<br/>nothing composed or pushed]
    branchCheck{Branch named for<br/>a VULN-* key?}
    rename[Ask the author to rename the branch,<br/>stop before the preview]
    commitCheck{Fetch, then: does any commit<br/>not yet pushed break the wording rules?}
    whichCommit{Is it HEAD?}
    amend[Reword with git commit --amend -F]
    handBack[Hand back to the author,<br/>stop before the preview]
    offer{Author accepts<br/>the reword?}
    preview[Submission preview<br/>on a security fix, shows the verdict<br/>and the commits to be pushed]
    confirm{Submit as previewed?}
    edit[Apply the edit]
    relabel[Re-ask the label only]
    cancel[Stop, nothing pushed]
    push[git push, then gh pr create --draft<br/>with title and body passed via files]
    url[Report the PR URL]

    start --> routed
    routed -->|"layer gate (1b only)"| gateOnly
    routed -->|"stack path unavailable"| preflightDone
    routed -->|no, user-originated| extProbe
    extProbe -->|no| preflightDone
    extProbe -->|yes| layerProbe
    layerProbe -->|yes| handoff
    layerProbe -->|no| preflightDone
    layerProbe -->|exit 9| askLayerPr
    askLayerPr -->|yes or cannot say| handoff
    askLayerPr -->|no| preflightDone
    preflightDone -->|yes| depth
    preflightDone -->|no| runPreflight
    runPreflight -->|passes| depth
    runPreflight -->|cannot pass| preflightFailed
    depth -->|Standard| standard
    depth -->|Substantial| substantial
    standard --> assess
    substantial --> assess
    assess --> clean
    clean --> disclosure
    disclosure -->|No| conventions
    disclosure -->|Yes| secureConventions
    disclosure -->|Stop| policyStop
    conventions --> preview
    secureConventions --> branchCheck
    branchCheck -->|yes| rename
    branchCheck -->|no| commitCheck
    commitCheck -->|no| preview
    commitCheck -->|yes| whichCommit
    whichCommit -->|yes| offer
    offer -->|yes| amend
    offer -->|no| handBack
    whichCommit -->|no, older commit| handBack
    commitCheck -->|listing the commits fails| handBack
    amend --> preview
    preview --> confirm
    confirm -->|Submit as shown| push
    confirm -->|Edit title or body| edit
    confirm -->|Change ai-review label| relabel
    confirm -->|Cancel| cancel
    edit --> preview
    relabel --> preview
    push --> url
```

## Fanning a change across many targets

`force-multiplier` reuses the same skills across a fleet but cannot answer the conventions or disclosure questions once per target, so it resolves them once at the pilot and locks the result. On a security fix the author approves the pilot's wording once, and a `Stop` ends the campaign before the pilot commits anything. Every fan-out target then runs preflight and commits non-interactively against that locked title, body, label, and security verdict.

```mermaid
graph TD
    pilot[Pilot target]
    disclosure{applying-security-disclosure-policy, once:<br/>security-relevant?}
    policyStop[Stop: no pilot commit or PR,<br/>no fan-out]
    conventions[applying-pr-conventions, once:<br/>lock title, body, label, and verdict]
    confirm{User confirms the pilot, its wording<br/>on a security fix, and the total fan-out?}
    stop[Stop]
    target[Each fan-out target]
    applicable{Signal present and<br/>not already compliant?}
    skipped[Record skipped or<br/>already-compliant]
    apply[Branch and apply the recipe]
    preflight[perform-preflight]
    failed[Record failed, no commit]
    commit[committing-changes<br/>with the locked title and verdict]
    draft[Push and open a draft PR<br/>with the locked conventions]
    report[Report every target]

    pilot --> disclosure
    disclosure -->|No or Yes| conventions
    disclosure -->|Stop| policyStop
    conventions --> confirm
    confirm -->|no| stop
    confirm -->|yes| target
    target --> applicable
    applicable -->|no| skipped
    applicable -->|yes| apply
    apply --> preflight
    preflight -->|fail| failed
    preflight -->|pass| commit
    commit --> draft
    draft --> report
    skipped --> report
    failed --> report
```

## Chaining dependent pull requests

`stacking-pull-requests` is the other multi-pull-request shape. Where `force-multiplier` resolves the conventions once and locks them, a stack answers them per layer: the ticket key and the label carry across the chain, but the type keyword, the body, and the review gate are per layer, because each layer is its own pull request reviewed against its parent. Step 0 gates on tooling that is not installed by default, and every unusable outcome falls back or stops rather than half-attempting a stack. The security verdict is settled once for the whole stack, like `force-multiplier` settles it at the pilot, and every layer is composed under it.

```mermaid
graph TD
    start[Stack requested]
    tooling{Extension and gh-stack<br/>skill both usable?}
    extPresent{Extension present?}
    isLayer{gh stack view --json:<br/>already a layer?}
    askLayer{Ask the user:<br/>is this branch a layer?}
    stop[Report and stop:<br/>a layer cannot ship as one PR]
    remedy[Stop: installing the extension<br/>lets the next attempt answer it]
    askEnabled{exit 9: ask the user,<br/>is this branch a layer?}
    enableStop[Stop: stacked PRs must be<br/>enabled for this repository]
    single[Hand off to creating-pull-request<br/>as a single PR]
    enabled{Stacked PRs enabled<br/>in the repo? exit 9 = no}
    plan[Plan the layers]
    disclosure{applying-security-disclosure-policy,<br/>once for the stack}
    policyStop[Stop the whole stack,<br/>nothing composed or pushed]
    secureCheck[On Yes: VULN-* branch names<br/>and commits not yet pushed checked]
    gate[Per layer, bottom to top:<br/>perform-preflight, then<br/>creating-pull-request step 1b]
    conventions[Per layer:<br/>applying-pr-conventions<br/>with that layer's gate record]
    preview[One preview covering every layer]
    confirm{Submit the stack?}
    edit[Edit a layer, or re-ask<br/>the label for all layers]
    cancel[Stop, nothing pushed]
    submit[Create each PR with its own base,<br/>gh stack link, then add the label]
    feedback[Feedback on a lower layer:<br/>fix there, restack above]
    merge[gh stack merge, bottom to top]

    start --> tooling
    tooling -->|no| extPresent
    extPresent -->|yes| isLayer
    extPresent -->|no| askLayer
    isLayer -->|yes| stop
    isLayer -->|no| single
    isLayer -->|exit 9| askEnabled
    askEnabled -->|no| single
    askEnabled -->|yes or cannot say| enableStop
    askLayer -->|no| single
    askLayer -->|yes or cannot say| remedy
    tooling -->|yes| enabled
    enabled -->|no| askEnabled
    enabled -->|yes| plan
    plan --> gate
    gate --> disclosure
    disclosure -->|Stop| policyStop
    disclosure -->|No or Yes| conventions
    conventions --> secureCheck
    secureCheck --> preview
    preview --> confirm
    confirm -->|Submit| submit
    confirm -->|Edit| edit
    confirm -->|Cancel| cancel
    edit --> preview
    submit --> feedback
    feedback --> mergeChecks[Per layer:<br/>managing-pull-requests<br/>merge checks]
    mergeChecks --> merge
```
