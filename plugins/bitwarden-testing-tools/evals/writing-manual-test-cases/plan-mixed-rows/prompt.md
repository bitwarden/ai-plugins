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

Write the Testmo cases for the designing-test-plans plan in test-plan.md.
Input files: test-plan.md
