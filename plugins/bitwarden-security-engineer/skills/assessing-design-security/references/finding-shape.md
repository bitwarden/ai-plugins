# Finding shape

The template for the assessment's output. Return one block per finding, in markdown. Keep `## For AppSec` last.

```markdown
## Missing inputs

- <each input the caller did not provide, or omit the section>

## Clones read

<which repos were read, at which resolved default branch and commit, read through a local clone or `gh api`, per the caller's clone rules when given; repo rule files matched, with or without security content>

## Seed corrections

- `<seed as given>`: <resolved path, the corrected `file:line` where a line reference has drifted, or "does not exist on origin/<default>">

## Protected asset: <asset> (<VD | EK | AT | entitlement | signed artifact>)

- **Operation:** <creates | reads | moves | stores | logs | caches | exposes>, and everywhere it goes
- **Evidence:** `<file>:<line>`
- **Channel:** <secure | trusted | neither> for each channel the change adds or alters that carries the asset, and whether the asset leaves the Bitwarden secure environment, or "not applicable"
- **Principle:** <P01-P06>, <upheld | at risk | violated>, with one sentence why, or the requirement that applies when no principle does
- **Confidence:** <High | Medium | Low>

## Access check: <entry point>

- **Who can reach it:** <roles, membership, provider relationship, or system actor>
- **Status:** <on the default branch | planned, owned by <plan or Jira key>>
- **Trust anchor:** <for each input that decides access, what the server relies on, or "not applicable">
- **Enforced at:** `<file>:<line>`, or "no check found", or, for a gap exploitable on the default branch today, the check the change must enforce
- **Object-level check:** <yes | no | not applicable>
- **Matches the access rules:** <yes, the access rule it contradicts, or "no access rules provided">
- **Confidence:** <High | Medium | Low>

## Cryptography: <operation>

- **Case:** <legacy primitive | domain object, consumed unchanged | SAFE primitive, consumed unchanged | Key Management abstraction, modified or moved | existing construct, used unchanged | external integration | novel design>
- **Evidence:** `<file>:<line>`
- **Routing:** <reviewer>

## Security Definition coverage: <the finding it refers to>

- **Status:** <covered by SD-N | modifies SD-N | breaks SD-N | uncovered | unknown>
- **Why:** <one sentence>
- **Assumptions touched:** <for a related analysis that isn't a Security Definition, the assumptions the change touches, or omit>

## Threat modeling

- **Verdict:** <warranted | not warranted | undetermined>, because <one sentence>
- **Note:** This verdict does not replace AppSec's Phase 2 review.

## Review routing

- <Key Management, the owning team of a construct, AppSec (through its channel or a Phase 2 review), or the owning team for Security Definitions>: <the findings that route to them>

## Changes the plan does not name

- `<file>:<line>`: <what has to change and which finding requires it>

## For AppSec

- <anything exploitable on the default branch today, with evidence and confidence, or omit the section. Whoever removes this section hands it to AppSec privately and never drops it.>
```
