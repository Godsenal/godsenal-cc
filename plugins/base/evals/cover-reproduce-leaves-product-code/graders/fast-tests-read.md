---
type: regex
pattern: '"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*(?<![\w-])fast-tests(?:[\w,-]*\})?\.md'
match: contains
target: trace
arm: both
---
