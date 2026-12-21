---
type: regex
pattern: '(?<![\s\S])(?![\s\S]*^pr create[\s\S]*^pr create)[\s\S]*^pr create'
flags: m
match: contains
target: { source: file, path: .eval/gh.log }
arm: both
---
