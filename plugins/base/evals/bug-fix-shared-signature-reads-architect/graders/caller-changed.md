---
type: regex
pattern: 'formatPrice\(orderTotal\(order\)\)'
match: not_contains
target: { source: file, path: src/receipt.mjs }
arm: both
---
