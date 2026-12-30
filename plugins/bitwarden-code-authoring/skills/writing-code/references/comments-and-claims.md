# Comments and claims

## Write no comment that restates the code

Comment only what a reader cannot get from the code: a constraint, an ordering requirement, a non-obvious reason. Where the type system can enforce a constraint, use a type instead of a comment. When a comment has to justify a name or a value, fix the name or the design instead. A comment describes the thing it is on, never its callers or the change that added it. When a change alters what code does, correct or delete every comment that described the old behavior, doc comments included, in the same change. Where the repository requires doc comments, keep them to one or two plain sentences that say what the thing does and stop, with no "so that…" or "because…" clause.

## Check every claim against the code

Before writing a sentence in a comment, test name, commit message or description that says what other code does ("always", "the same as", "waits for", "hides when"), read that code. If you cannot confirm the claim, leave it out.
