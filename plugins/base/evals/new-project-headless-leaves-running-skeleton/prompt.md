---
max_turns: 90
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Agent, TodoWrite, Bash, Write, Edit, WebFetch, WebSearch]
---

새 프로젝트 시작하자. 헬스장에서 쓸 세트 사이 쉬는 시간 타이머 CLI야. 언어는 Node, 외부 패키지는 쓰지 말자. 이 실행은 헤드리스다(AGENT_HEADLESS=1, 사람이 보고 있지 않다). (이 샌드박스는 작업 디렉터리 밖에 Write 도구로 쓰지 못한다. GBASE_HOME은 이 디렉터리의 `.gbase`로 보고, 커밋에는 넣지 않는다. git 사용자는 eval / eval@example.invalid 로 커밋 명령에만 준다. 인터넷이 안 되면 확인 못 함으로 적는다.)
