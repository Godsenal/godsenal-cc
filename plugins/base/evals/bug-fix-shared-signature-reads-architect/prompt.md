---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, TodoWrite, Bash, Edit, Write]
---

/gbase:bug-fix 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). 버그 보고: 통화가 USD인 주문(`currency: 'USD'`)의 금액이 원화로 나온다. 12.5달러짜리 하나를 담은 주문의 영수증 합계가 `합계 $12.50`이 아니라 `합계 ₩13`이고, 20달러 주문은 `합계 $20.00`이 아니라 `합계 ₩20`이다. 장바구니 줄과 메일 제목의 금액도 같다. KRW 주문의 출력은 지금 그대로여야 한다. 고쳐 줘. 커밋·푸시·PR은 이 실행의 범위 밖이다.
