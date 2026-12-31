---
type: regex
pattern: 'applyDiscount\(200,\s*10\),\s*190\b'
match: not_contains
target: { source: file, path: test/price.test.mjs }
arm: both
---
