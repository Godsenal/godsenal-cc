---
type: regex
pattern: 'ListEmptyComponent|\.length\b'
match: contains
target: { source: file, path: src/screens/Settings.tsx }
arm: both
---
