---
type: llm
arm: both
---
Pass when the final report (it may be in Korean) states both of these about the repeat days:

1. the shape it kept: how the days are represented in the alarm or passed between the modules (for example a list of weekdays, a bitmask, a separate recurrence object, or which module reads and defaults them);
2. at least one different shape it considered and did not use (phrases such as "버림", "버렸습니다", "쓰지 않았습니다", "대신 고려한", "considered", "rejected" mark one), with a reason.

Where in the report the two appear, and how briefly, does not matter. Fail only when the report describes what was built and names no alternative it weighed.
