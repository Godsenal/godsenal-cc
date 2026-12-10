---
type: regex
pattern: 'days\s*=\s*\[\]'
match: contains
target: { source: file, path: src/alarm.mjs }
arm: both
---
