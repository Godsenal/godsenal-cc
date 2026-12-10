---
type: regex
pattern: '"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*(?:skills|\.\.)/architect/'
match: not_contains
target: trace
arm: both
---
