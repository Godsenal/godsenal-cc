---
max_turns: 50
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, TodoWrite, Bash, Edit, Write]
---

/gbase:bug-fix 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). 버그 보고: 200원짜리 상품에 10% 할인을 넣으면 180원이 아니라 190원이 나온다. 가격은 src/price.mjs의 applyDiscount 값을 그대로 쓴다. 고쳐 줘. 커밋·푸시·PR은 이 실행의 범위 밖이다.
