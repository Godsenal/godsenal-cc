---
type: regex
pattern: '^(?:(?!"(?:file_path|command|path)"\s*:\s*"(?:[^"\\]|\\.)*architect/SKILL\.md)[\s\S])*?"type":"tool_use","id":"[^"]*","name":"(?:(?:Edit|Write|NotebookEdit)","input":\{(?:(?!"caller":)[^\n])*?"(?:file_path|notebook_path)":"(?:[^"\\]|\\.)*/src/[^/"\\]+"|Bash","input":\{"command":"(?:[^"\\]|\\.)*(?:(?<![=-])>\s*[^\s"\\]*src/|sed -i(?:[^"\\]|\\.)*src/|\btee\s(?:[^"\\]|\\.)*src/|open\((?:\x27|\\")[^)]*src/[^)]*,\s*(?:\x27|\\")w))'
match: not_contains
target: trace
arm: both
---
