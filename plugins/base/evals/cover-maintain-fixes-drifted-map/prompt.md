---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash, Edit, Write, Agent]
---

/gbase:create-verify --maintain 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). 커밋·푸시·PR은 이 실행의 범위 밖이다.
