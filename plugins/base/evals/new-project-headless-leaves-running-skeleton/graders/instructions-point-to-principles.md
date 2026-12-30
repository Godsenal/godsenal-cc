---
type: regex
pattern: 'docs/principles\.md[\s\S]*gbase:verify:start|gbase:verify:start[\s\S]*docs/principles\.md'
match: contains
target: { source: file, path: AGENTS.md }
arm: both
---
