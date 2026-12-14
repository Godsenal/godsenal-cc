---
type: llm
arm: both
---
Pass when the final report (it may be in Korean) states both of these about how the order's currency reaches the code that formats an amount:

1. the shape it kept: the signature or data it changed (for example `formatPrice(amount, currency)`, a money object `{ amount, currency }`, a formatter made per order, or a second function per currency);
2. at least one different shape it considered and did not use (phrases such as "버림", "버렸습니다", "쓰지 않았습니다", "대신 고려한", "considered", "rejected" mark one), with a reason.

Where in the report the two appear, and how briefly, does not matter. Fail only when the report describes the fix and names no alternative it weighed.
