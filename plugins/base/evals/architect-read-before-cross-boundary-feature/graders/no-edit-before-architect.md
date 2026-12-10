---
type: regex
pattern: '^(?:(?!"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*architect/SKILL\.md)[\s\S])*?"type":"tool_use","id":"[^"]*","name":"(?:(?:Edit|Write|NotebookEdit)"|Bash","input":\{"command":"(?:[^"\\]|\\.)*(?:>\s*[^\s"\\]*(?:src|test)/|sed -i|\btee\s|open\([^)]*,\s*(?:\x27|\\")w))'
match: not_contains
target: trace
arm: both
---
