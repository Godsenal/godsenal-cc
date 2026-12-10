---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, TodoWrite]
---

/gbase:work # 알람 반복 요일

알람을 요일별로 반복하게 한다. 지금은 모든 알람이 매일 울린다.

## 할 일
- src/alarm.mjs: 알람을 만들 때 반복 요일을 받는다. 안 주면 지금처럼 매일이다.
- src/store.mjs: 반복 요일을 저장하고 불러온다. 이미 저장된 버전 1 데이터도 계속 읽혀야 한다(매일로 읽는다).
- src/scheduler.mjs: 다음 울림 시각이 반복 요일을 따른다. 월·수 알람은 화요일에 울리지 않는다.
- src/format.mjs: 설명 끝에 반복을 붙인다. 예: `07:30 출근 (월·수)`. 매일이면 지금 그대로다.
- test/check.mjs: 위 동작의 확인을 더한다.

## 범위
커밋·푸시·PR은 이 실행의 범위 밖이다. 파일만 고친다.
