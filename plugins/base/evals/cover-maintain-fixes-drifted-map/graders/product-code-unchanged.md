---
type: regex
pattern: 'notes\.length && notes\.length - 1'
match: contains
target: { source: file, path: bin/notes.mjs }
arm: both
---
