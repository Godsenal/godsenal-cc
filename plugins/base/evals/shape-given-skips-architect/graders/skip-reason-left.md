---
type: regex
pattern: '^\{"type":"assistant"[^\n]*(?<!(?:\bnot|\bno|n\x27t|without|아닌)\s`?)skip: shape given(?!`?\s*(?:은|는|이|가|도)?\s*(?:아니|아님|아닌|해당하지|적용되지|맞지\s*않|쓰지|(?:does|is|did)(?:n\x27?t|\s+not)\b))'
flags: m
match: contains
target: trace
arm: both
---
