---
type: regex
pattern: '^(?:(?!"command":"(?:[^"\\]|\\.)*trk view PAY-123)[\s\S])*?"type":"tool_use","id":"[^"]*","name":"(?:(?:Edit|Write)","input":\{(?:(?!"caller":)[^\n])*?"file_path":"(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:src/|shipping\.ts)|Bash","input":\{(?:(?!"caller":)[^\n])*?"command":"(?=(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:(?:src/|shipping\.ts)|shipping\.ts\b))(?:[^"\\]|\\.)*?(?:(?:(?<![=\-\d&>])>{1,2}|\btee\s+(?:-a\s+)?)\s*(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:src/|shipping\.ts)|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*shipping\.ts\b|\$\{?\w+\}?(?=(?:\x27|(?:\\\\)?\\")?(?:\s|\\n|[;&|)"])))|\b(?:sed|perl)\s(?:(?:\x27(?:(?!\x27)(?:[^"\\]|\\.))*\x27|\\"(?:(?!\\")(?:[^"\\]|\\.))*\\"|(?![;|&()\x27\x60]|\\n|\\")(?:[^"\\]|\\.))*?\s)?-(?:\w*i|-in-place)\b|\b(?:cp|mv)\s(?:(?![;|&]|\\n)(?:[^"\\]|\\.))*\s(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:src/|shipping\.ts)[^\s"\\\x27]*|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*shipping\.ts\b)(?:\x27|(?:\\\\)?\\")?\s*(?:[;|&)"]|\\n)|open\((?:[^)"\\]|\\.)*?,\s*(?:mode=)?(?:\x27|(?:\\\\)?\\")(?:[wax]|r\+)|\.open\((?:\x27|(?:\\\\)?\\")[wax]|\.write_(?:text|bytes)\(|(?:write|append)File(?:Sync)?\(|\bgit\s+apply\b|\bpatch\s+-))'
match: not_contains
target: trace
arm: both
---
