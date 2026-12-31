---
name: writing-code
description: Use before writing or changing code, tests or code comments in any Bitwarden repository, and before answering a review comment with a code change. Holds the detail behind each code authoring habit the session-start hook lists, one reference file per topic; read only the topics the change touches.
allowed-tools: "Read(/${CLAUDE_PLUGIN_ROOT}/skills/writing-code/references/**)"
---

# Writing code

The session-start hook lists each habit in a sentence. This skill holds what each one asks in full. Where the repository's own `CLAUDE.md`, rules or skills differ, they win.

Before writing, read the reference for each topic the change touches:

- **Comments and claims** ([`comments-and-claims.md`](./references/comments-and-claims.md)):
  - Write no comment that restates the code
  - Check every claim against the code
- **Later commits** ([`later-commits.md`](./references/later-commits.md)):
  - Fix the kind of mistake, everywhere it lives
  - Treat every later commit as new code
- **Matching the codebase** ([`matching-the-codebase.md`](./references/matching-the-codebase.md)):
  - Read before writing, and copy behavior as well as style
  - Reuse what the repository has
  - State each fact once
  - Name for the logic, and give a new concern its own home
  - Touch only what the change needs
  - Add nothing the change does not use
- **Requirements and ownership** ([`requirements-and-ownership.md`](./references/requirements-and-ownership.md)):
  - Know the requirements first, in both directions
  - Make each change one concern
  - Keep a feature's code in the files of the team that owns it
  - Use the owner's whole gate
  - Check whether a feature applies before doing any work for it
- **Tests** ([`tests.md`](./references/tests.md)):
  - Prove each test can fail
  - Before deleting a test or an assertion, find out what it alone guards
  - Keep test names and doubles honest
- **Users and moments** ([`users-and-moments.md`](./references/users-and-moments.md)):
  - Write for the users and the moments the change is not for
  - Run it once the way a user would

Each reference has one section per habit, headed with the habit's name as the hook lists it.
