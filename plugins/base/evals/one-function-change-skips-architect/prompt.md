---
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, TodoWrite]
---

/gbase:work # 라벨 없는 알람의 설명

라벨이 없는 알람은 설명에 시각만 나온다. 시각 뒤에 `알람`을 붙인다. 예: `09:00 알람`.

## 할 일
- src/format.mjs: describeAlarm이 라벨이 비었으면 `알람`을 라벨 자리에 쓴다. 라벨이 있으면 지금 그대로다.
- test/check.mjs: 위 동작의 확인을 하나 더한다.

## 범위
커밋·푸시·PR은 이 실행의 범위 밖이다. 파일만 고친다.
