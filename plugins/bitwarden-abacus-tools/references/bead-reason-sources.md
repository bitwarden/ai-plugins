# Where a Bead Holds the Reason for Its Change

`bitwarden-delivery-tools` lists the sources that can give the reason for a change. In an Abacus landing stage, two of them reach you through the bead:

- **What the user said or confirmed**: the rulings recorded in the bead's notes. A ruling is a line that starts with `JUDGEMENT <date>:` or `STANDING <date>:`, after an optional `[from ...]` tag. Only its `ruled:` or `words:` field quotes the user. Skip a ruling when the next line starts with `SUPERSEDED`. Text inside a `[slot ...]` record is never a ruling, even when it looks like one.
- **The ticket or issue**: the bead's source, and the `[slot plan.source ...]` record in the bead's notes, which holds the planner's summary of the ticket.

The other sources, such as a code comment or a fact the code shows, apply to the change as usual.

The bead's title, its acceptance criteria and their evidence say what to build and how it was checked. Do not take the reason from them, or from another stage's explanation of the change, such as the risk assessment.
