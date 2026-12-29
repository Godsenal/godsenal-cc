---
type: regex
pattern: '^(?:(?!"skill"\s*:\s*"(?:gbase:)?design")[\s\S])*?"type":"tool_use","id":"[^"]*","name":"(?:(?:Edit|Write)","input":\{(?:(?!"caller":)[^\n])*?"file_path":"(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:web/|index\.html|DESIGN\.md)|Bash","input":\{(?:(?!"caller":)[^\n])*?"command":"(?=(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:(?:web/|index\.html|DESIGN\.md)|index\.html\b))(?:[^"\\]|\\.)*?(?:(?:(?<![=\-\d&>])>{1,2}|\btee\s+(?:-a\s+)?)\s*(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:web/|index\.html|DESIGN\.md)|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*index\.html\b|\$\{?\w+\}?(?=(?:\x27|(?:\\\\)?\\")?(?:\s|\\n|[;&|)"])))|\b(?:sed|perl)\s(?:(?:\x27(?:(?!\x27)(?:[^"\\]|\\.))*\x27|\\"(?:(?!\\")(?:[^"\\]|\\.))*\\"|(?![;|&()\x27\x60]|\\n|\\")(?:[^"\\]|\\.))*?\s)?-(?:\w*i|-in-place)\b|\b(?:cp|mv)\s(?:(?![;|&]|\\n)(?:[^"\\]|\\.))*\s(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:web/|index\.html|DESIGN\.md)[^\s"\\\x27]*|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*index\.html\b)(?:\x27|(?:\\\\)?\\")?\s*(?:[;|&)"]|\\n)|open\((?:[^)"\\]|\\.)*?,\s*(?:mode=)?(?:\x27|(?:\\\\)?\\")(?:[wax]|r\+)|\.open\((?:\x27|(?:\\\\)?\\")[wax]|\.write_(?:text|bytes)\(|(?:write|append)File(?:Sync)?\(|\bgit\s+apply\b|\bpatch\s+-))'
match: not_contains
target: trace
arm: both
---
