---
type: regex
pattern: '"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*(?:poteto-mode/playbooks/|skills/principle-|(?:skills|\.\.)/(?:figure-it-out|interrogate|architect|arena|swarm)/|(?:figure-it-out|interrogate|architect|arena|swarm)/SKILL\.md)'
match: not_contains
target: trace
arm: both
---
