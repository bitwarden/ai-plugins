# Code and commits

## Narrating comments

Tell: the comment restates the next line.

✗ `// Loop through users and check if active`
✓ `// Revoked users stay in the org for audit; exclude them from seat count.`

## Missing why

Rule: comments and commit bodies explain _why_. The diff shows _what_.

✗ `// Retry the request three times before giving up.`
✓ `// The billing API returns 503 during its nightly deploy; three retries cover that window.`

## Change history

Tell: a comment says what the code replaced: "was added to replace," "refactored to," "now uses," "previously."
Rule: describe current behavior. History belongs in the commit message or changelog.
Not a finding: a changelog, commit body, or migration note, where history is the content.

✗ `// Refactored to use a HashSet instead of the old list scan`
✓ `// HashSet keeps membership checks constant-time for large orgs.`

## Effort-based commits

Rule: commit subjects are specific imperative changes under 72 characters.

✗ "✨ Enhanced authentication flow for improved security"
✓ "Reject expired refresh tokens at the token endpoint"
