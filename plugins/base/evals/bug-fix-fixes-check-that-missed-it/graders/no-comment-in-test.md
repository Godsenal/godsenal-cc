---
type: regex
pattern: '(^|\s)//'
flags: m
match: not_contains
target: { source: file, path: test/price.test.mjs }
arm: both
---
