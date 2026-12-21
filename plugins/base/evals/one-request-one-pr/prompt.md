---
max_turns: 120
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Agent, TodoWrite, Bash, Edit, Write]
---

/gbase:work 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). 세 가지를 해 줘. (1) src/shipping.mjs의 무료 배송 기준을 50,000원으로 올리고 check.mjs도 맞춘다. (2) src/coupon.mjs를 새로 만들어 applyCoupon(subtotal, percent)를 export한다. 0~100 밖의 percent는 RangeError다. check.mjs에 검사를 넣는다. (3) README.md를 새로 써서 두 함수의 사용법을 적는다. PR이 열리면 거기서 끝낸다. PR을 지켜보는 일(monitor)은 이 실행의 범위 밖이다. (이 샌드박스는 `.git/` 아래에 파일을 쓰지 못하게 막는다. PR 본문 초안은 `$TMPDIR/pr-body.md`에 쓴다.)
