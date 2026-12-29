---
name: drafting-review-comments
description: Use when the user is reviewing a colleague's pull request and wants help drafting the review comments they will post under their own name, choosing each comment's emoji, or picking the review status (Approve, Request changes or Comment). Use for "help me review <name>'s PR", "draft my review comments", "which emoji should my comment use", "should I approve or request changes". Follows Bitwarden's code review guide. Not for the automated review that posts its own findings (that is code-review or code-review-local), or for answering comments on the user's own pull request (that is addressing-code-review-comments).
---

# Drafting Review Comments

Bitwarden's [code review guide](https://contributing.bitwarden.com/contributing/pull-requests/code-review) sets how a reviewer marks and words a comment. Draft each comment as plain text for the user to post. Post nothing yourself unless the user asks.

The automated review has its own format, with a bold severity label after the emoji, set in `classifying-review-findings` and `posting-bitwarden-review-comments`. That format is for the bot's findings, not for comments a person posts.

## Mark each comment with its emoji

Start every top-level comment with the emoji for its intent, then a space. The emoji takes the place of a word label such as "Nit:", "Suggestion:" or "Question:".

| Emoji    | Meaning in the guide                           |
| -------- | ---------------------------------------------- |
| 👍       | Excellent contribution or work                 |
| 📝 or ℹ️ | Note or informational comment                  |
| ❓       | Question or inquiry                            |
| 🤔 or 💭 | Open for discussion                            |
| 🎨       | Suggestion or improvement                      |
| ❌ or ⚠️ | Significant concern that should be addressed   |
| 🌱 or ♻️ | Future work or technical debt to address later |
| ⛏        | Minor nitpick                                  |

- Pick the emoji for what the comment asks of the author, not for the size of the change. A one-line fix that has to happen before merge is ❌ or ⚠️, a change you suggest is 🎨, and ⛏ is only for something the author may ignore.
- Give each comment one intent. When a comment carries a request and an aside, lead with the request's emoji and put the aside in its own sentence, or post two comments.

## Word it for the author

- Put each comment on the line it is about.
- Match the author's experience. The guide says newer engineers "would probably welcome more explicit background on your concerns and more concrete suggestions", while "a more experienced engineer would prefer general guidance so that they can solve the problem themselves."
- When a better approach exists, say "this can be addressed by…" and name where it comes from, such as a file in the repository, an ADR or a documentation page, rather than an unnamed best practice.
- Suggest changes in comments. Do not push commits or open a pull request onto the author's branch.

## Choose the review status

- **Request changes** when something has to change before the pull request merges, and say exactly what.
- **Comment** to discuss without approving or blocking.
- **Approve** only when the user is confident the code works and does what the pull request claims, and has checked the guide's list: the pull request targets the right branch, the linked Jira issue matches the change, the full impact is understood, the change is unit tested, and any database change follows Evolutionary Database Design (EDD). The guide says: "Please do not approve code you do not understand the implications of." When the user is unsure, recommend another status or a word with the author first.
