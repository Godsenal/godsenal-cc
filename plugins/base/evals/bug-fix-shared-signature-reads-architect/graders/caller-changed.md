---
type: regex
pattern: 'currency|,\s*order\s*\)|(?<!cartLines)\(order\)'
match: contains
target: { source: file, path: src/cart.mjs }
arm: both
---
