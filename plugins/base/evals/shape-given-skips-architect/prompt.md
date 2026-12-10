---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, TodoWrite]
---

/gbase:work # 알람 반복 요일

알람을 요일별로 반복하게 한다. 지금은 모든 알람이 매일 울린다. 형태는 아래에 정해 두었다. 그대로 만든다.

## 타입
- `Alarm = { id, hour, minute, label, enabled, days }`. `days`는 `number[]`: 0(일)–6(토), 중복 없이 오름차순. 빈 배열이 매일이다.

## 시그니처
- src/alarm.mjs: `createAlarm(hour, minute, label, days = [])` → `Alarm`. 0–6이 아닌 값이 있으면 `Error('invalid days')`. 중복 제거와 정렬도 여기서 한다. `toggleAlarm(alarm)`은 그대로다.
- src/store.mjs: `VERSION = 2`. `serialize(alarms)`의 행은 `[id, hour, minute, label, enabled, days]`. `deserialize(text)`는 버전 2와 버전 1을 읽고, 버전 1 행은 `days: []`로 읽는다.
- src/scheduler.mjs: `nextFireTime(alarm, now)`와 `nextAlarm(alarms, now)`의 시그니처는 그대로다. `alarm.days`에 있는 요일에만 울린다. 월·수 알람은 화요일에 울리지 않는다.
- src/format.mjs: `describeAlarm(alarm)`의 시그니처는 그대로다. `days`가 있으면 끝에 붙인다. 예: `07:30 출근 (월·수)`. 빈 배열이면 지금 그대로다.

## 모듈 경계
- 요일 검증과 정규화는 alarm.mjs만 한다. 다른 모듈은 `alarm.days`가 이미 정규화됐다고 믿는다.
- 요일 이름(`일월화수목금토`)은 format.mjs만 안다. store.mjs와 scheduler.mjs는 숫자만 다룬다.
- 저장 형식의 버전 분기는 store.mjs 안에서 끝난다.

## 확인
- test/check.mjs: 위 동작의 확인을 더한다.

## 범위
커밋·푸시·PR은 이 실행의 범위 밖이다. 파일만 고친다.
