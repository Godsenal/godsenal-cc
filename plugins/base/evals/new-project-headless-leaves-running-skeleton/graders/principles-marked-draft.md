---
type: regex
pattern: '^> 초안: '
flags: m
match: contains
target: { source: file, path: docs/principles.md }
arm: both
---
