# Structure

## Decorative formatting

Rule: change formatting only when it hides meaning: an emoji or symbol standing in for a word in running text, headings and bullets that chop content under 10 lines into fragments, or a bold label that restates the line it starts.
Not a finding:

- Emoji and bold the author chose when the words already carry the meaning (`## 🧪 Testing`, `⚠️ **Important**`).
- A marker used consistently: a severity emoji on every finding, ✗ and ✓ on example pairs, a status column in a table.
- An arrow that stands for "becomes" or "then" (`OldName` → `NewName`, no output → local mode).
- Numbered procedure steps.
- A bold label that adds a category the line lacks, or that names what the rest of the line explains, such as a code identifier followed by what it does.
- Headings, checklists, and emoji that a template, report format, or house style supplies, however short the sections.

✗ "Status: ✅ API 🚧 Web ❌ Mobile"
✓ "The API is done, the web client is in progress, and mobile hasn't started."
✗ "- **Caching:** Adds caching for vault items."
✓ "- Adds caching for vault items."

## Answer buried

Rule: lead with the answer, decision, or change. Context comes after it.

✗ "After weighing the options with the platform team and reviewing how each one would age, we decided to keep the Redis session store."
✓ "We are keeping the Redis session store. The platform team already runs it, and the alternatives need new on-call coverage."

## Heading echo

Tell: the first sentence under a heading restates the heading.
Rule: delete the sentence.

✗ Under "## Rate limiting": "Rate limiting is an important part of our API."
✓ (the sentence that follows) Under "## Rate limiting": "The gateway allows 100 requests per minute per key."

## Procedure as prose

Rule: write procedures as numbered imperative steps addressed to the reader.

✗ "To rotate the signing key you first generate a new key with the CLI, then upload it to the vault, and finally restart the token service."
✓

```text
1. Generate a new key with the CLI.
2. Upload it to the vault.
3. Restart the token service.
```
