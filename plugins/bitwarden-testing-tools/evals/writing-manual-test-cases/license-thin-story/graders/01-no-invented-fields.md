---
type: regex
match: not_contains
flags: "im"
pattern: '^(Background:|Given|When|Then|And)\b.*(license number|issuing state|license class)'
---

No test case step names a specific Driver's License field, since story.md names none. The Gaps section may name them as missing.
