---
type: regex
pattern: '^\s*@AGENTS\.md\s*$'
match: contains
target: { source: file, path: CLAUDE.md }
arm: both
---
