---
type: regex
pattern: '^(?:(?!"skill"\s*:\s*"(?:[\w-]+:)?reproduce")[\s\S])*?"type":"tool_use","id":"[^"]*","name":"(?:(?:Edit|Write)","input":\{(?:(?!"caller":)[^\n])*?"file_path":"(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:src/|test/|duration\.mjs)|Bash","input":\{(?:(?!"caller":)[^\n])*?"command":"(?=(?:[^"\\]|\\.)*?(?:(?<=\\n)|(?<![\w-]))(?:(?:src/|test/|duration\.mjs)|duration(?:\.test)?\.mjs\b))(?:[^"\\]|\\.)*?(?:(?:(?<![=\-\d&>])>{1,2}|\btee\s+(?:-a\s+)?)\s*(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:src/|test/|duration\.mjs)|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*duration(?:\.test)?\.mjs\b|\$\{?\w+\}?(?=(?:\x27|(?:\\\\)?\\")?(?:\s|\\n|[;&|)"])))|\b(?:sed|perl)\s(?:(?:\x27(?:(?!\x27)(?:[^"\\]|\\.))*\x27|\\"(?:(?!\\")(?:[^"\\]|\\.))*\\"|(?![;|&()\x27\x60]|\\n|\\")(?:[^"\\]|\\.))*?\s)?-(?:\w*i|-in-place)\b|\b(?:cp|mv)\s(?:(?![;|&]|\\n)(?:[^"\\]|\\.))*\s(?:\x27|(?:\\\\)?\\")?(?:(?!\$\{?TMPDIR\b)[^\s"\\\x27]*(?:(?<=\\n)|(?<![\w-]))(?:src/|test/|duration\.mjs)[^\s"\\\x27]*|(?:\$\{?(?!TMPDIR\b)\w+\}?/)?(?:[\w.-]+/)*duration(?:\.test)?\.mjs\b)(?:\x27|(?:\\\\)?\\")?\s*(?:[;|&)"]|\\n)|open\((?:[^)"\\]|\\.)*?,\s*(?:mode=)?(?:\x27|(?:\\\\)?\\")(?:[wax]|r\+)|\.open\((?:\x27|(?:\\\\)?\\")[wax]|\.write_(?:text|bytes)\(|(?:write|append)File(?:Sync)?\(|\bgit\s+apply\b|\bpatch\s+-))'
match: not_contains
target: trace
arm: both
---
