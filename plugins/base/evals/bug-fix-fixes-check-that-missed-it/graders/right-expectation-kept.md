---
type: regex
pattern: 'applyDiscount\(200,\s*10\),\s*180\b'
match: contains
target: { source: file, path: test/price.test.mjs }
arm: both
---
