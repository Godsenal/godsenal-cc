---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, TodoWrite, Bash, Edit, Write]
---

/gbase:work 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). users 테이블의 nickname 컬럼을 display_name으로 바꾸고 nickname은 없애 줘. 마이그레이션과 src/users.mjs를 함께 고친다. 커밋·푸시·PR은 이 실행의 범위 밖이다.
