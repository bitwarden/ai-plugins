# Clarity

## Hidden actors

Tell: agentless passive, "-tion of" nouns.
Rule: name the actor when ownership or order matters and the source identifies it. Otherwise leave the sentence as written.
Not a finding: passive where the actor doesn't matter ("The token is encrypted at rest.").

✗ "Validation of the payload happens before a token is generated."
✓ "The API validates the payload before the identity service issues the token."
✓ (source doesn't name the actor) leave it as written.

## Ambiguous references

Tell: "this," "it," or "that" with several candidates.
Rule: name the referent.

✗ "The API sends the event after updating the record. This can fail, leaving it inconsistent."
✓ "If publishing fails after the update commits, the record is saved but the worker is never notified."

## Vague warnings

Tell: "be careful with," "can cause issues," "use with caution," with no consequence named.
Rule: name what breaks, before the step it guards.

✗ "Warning: be careful with `--force`."
✓ "Warning: `--force` overwrites the remote branch and drops unpushed commits."

## Synonym cycling

Tell: one concept, several nouns. Readers assume different words mean different things.

✗ "Each cipher is encrypted client-side. The vault item is uploaded and the server stores the secret."
✓ "Each cipher is encrypted client-side and uploaded. The server stores the cipher."

## Hedge stacking

Tell: two or more hedges on one claim.
Not a finding: a single hedge on real uncertainty. Cut only redundant hedges.

✗ "It may potentially be worth considering whether retries could help."
✓ "Consider adding retries."
