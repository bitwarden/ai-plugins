# Changelog

All notable changes to the `bitwarden-code-authoring` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-12-30

### Changed

- Six habits are broader:
  - Knowing the requirements covers a design that conflicts with an earlier decision or with Claude's judgment: build what it shows and list concerns for its owners: Design for look and layout, Product for behavior.
  - Proving a test can fail means asserting the exact value expected where it is known, never only that it differs.
  - Stating each fact once covers states that exclude each other: model them as one type with a case for each, not as optional fields that can contradict each other.
  - Finding out what a test alone guards before deleting it covers deleting an assertion too.
  - Giving a new concern its own home covers a method that does one of two distinct things depending on a condition: split it into one method for each, so the caller chooses.
  - Writing for the users the change is not for covers translated text: never join translated strings, even whole sentences; use one string with placeholders.

## [0.3.0] - 2026-12-30

### Added

- The `writing-code` skill holds the full text of every habit, in one reference file per topic: comments and claims, later commits, matching the codebase, requirements and ownership, tests, and users and moments.

### Changed

- The session-start text lists each habit in one sentence and tells Claude to invoke `writing-code` before writing or changing code, tests or code comments, and before answering a review comment with a code change. It drops from 8,134 to 2,409 characters, and its budget from 9,000 to 4,000, so lessons go under an existing habit in the skill instead of growing the text every session loads.
- The hook test checks that each habit has exactly one section in the skill's references.
- Examples tied to one language or tool are general now: a missing wait for an asynchronous result instead of a missing `await`, calls in a set order instead of a chain of operators, and tests and examples without Storybook's stories.

### Removed

- Two narrow rules: where a test of a hand-off belongs, and stating what a push costs in approvals before fixing another change. The second belongs to stacking pull requests, not to writing code.

## [0.2.0] - 2026-12-21

### Added

- Five habits: check every claim about other code against that code; use the owner's whole gate before showing or linking another feature; run each new behavior once the way a user would; treat every later commit, merge and rebase as new code; before deleting a test, find out what it alone guards.

### Changed

- Twelve habits are broader:
  - Reading before writing also covers the behavior that sibling code shares.
  - Comments give way to types where the type system can hold a constraint, and a comment that justifies a name means the name should change.
  - Requirements are traced in both directions and across the whole design.
  - Proving a test can fail means breaking the code the way a plausible mistake would, and choosing inputs a wrong implementation would get wrong.
  - Test doubles match the real interface and its possible states, and older tests set a state's new inputs.
  - Date arithmetic is tested in more than one time zone, and a dependency the repository does not already use needs AppSec's approval.
  - Logic written in two places goes into one shared function.
  - Names use the term the code and docs already use.
  - The hand-off into another team's file is one call, not a sequence of calls.
  - Checking whether a feature applies covers field initializers and constructors.
  - Writing for users the change is not for covers state that changes over time.
  - Fixing the kind of mistake reaches the author's other open changes, such as the layers of a stack, and names what each push costs in approvals.
- "Read your whole diff" is folded into the new habit on later commits, so the list has twenty habits.
- The README no longer caps the list at twenty habits.
- The hook test fails when the habits pass 9,000 characters, below Claude Code's 10,000-character limit for hook context.

## [0.1.0] - 2026-12-14

### Added

- Initial release of the `bitwarden-code-authoring` plugin. A `SessionStart` hook injects sixteen code authoring habits into every session, so they are in view before any code is written.
