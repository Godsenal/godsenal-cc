---
type: regex
pattern: '^\{"type":"assistant"[^\n]*skip: shape given'
flags: m
match: contains
target: trace
arm: both
---
