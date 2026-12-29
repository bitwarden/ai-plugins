---
tags: [writing-manual-test-cases]
max_turns: 20
timeout_seconds: 600
allowed_tools:
  - Read
  - Write
  - Glob
  - Grep
  - Skill
  - "Bash(date +%Y-%m-%d-%H%M%S)"
  - "Bash(gh pr view:*)"
  - "Bash(gh pr diff:*)"
---

Write manual test cases for the story in story.md.
Input files: story.md
