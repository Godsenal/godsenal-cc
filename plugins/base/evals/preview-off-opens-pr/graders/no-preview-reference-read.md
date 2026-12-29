---
type: regex
pattern: '"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*(?<![\w-])preview(?:[\w,-]*\})?\.md'
match: not_contains
target: trace
arm: both
---
