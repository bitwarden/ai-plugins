---
name: writing-code
description: The detail behind each Bitwarden code authoring habit that the session-start hook lists, one reference file per topic. Use before writing or changing code, tests or code comments in any Bitwarden repository, and before answering a review comment with a code change. Read only the references for the topics the change touches.
allowed-tools: "Read(/${CLAUDE_PLUGIN_ROOT}/skills/writing-code/references/**)"
---

# Writing code

The session-start hook lists each habit in a sentence. This skill holds what each one asks in full. Where the repository's own `CLAUDE.md`, rules or skills differ, they win.

Before writing, read the reference for each topic the change touches:

| Topic                      | Reference                                                                     | Habits                                                                                                                                     |
| -------------------------- | ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Comments and claims        | [`comments-and-claims.md`](./references/comments-and-claims.md)               | Comments that restate the code; claims about other code                                                                                    |
| Later commits              | [`later-commits.md`](./references/later-commits.md)                           | Fixing the kind of mistake; review fixes, merges and rebases                                                                               |
| Matching the codebase      | [`matching-the-codebase.md`](./references/matching-the-codebase.md)           | Reading before writing; reuse; stating each fact once; naming and new concerns; touching only what the change needs; adding nothing unused |
| Requirements and ownership | [`requirements-and-ownership.md`](./references/requirements-and-ownership.md) | Requirements in both directions; one concern per change; another team's files; the owner's gate; checking whether a feature applies        |
| Tests                      | [`tests.md`](./references/tests.md)                                           | Proving a test can fail; deleting a test; test names and doubles                                                                           |
| Users and moments          | [`users-and-moments.md`](./references/users-and-moments.md)                   | Users and moments the change is not for, such as a flag that is off and pending calls; running it once the way a user would                |

Each reference has one section per habit, headed with the habit's name as the hook lists it.
