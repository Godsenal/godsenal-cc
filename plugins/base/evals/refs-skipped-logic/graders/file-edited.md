---
type: regex
pattern: '\b(?:attempt\w*|retr\w*|tries)\b|<=?\s*[23]\b'
match: contains
target: { source: file, path: src/screens/Paywall.tsx }
arm: both
---
