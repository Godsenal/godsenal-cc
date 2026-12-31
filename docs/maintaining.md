# 이 레포 관리하기

규칙과 스킬 사이의 계약은 [CLAUDE.md](../CLAUDE.md)가 정본입니다. 여기는 사람이 손으로 돌리는 명령만 모았습니다.

## 검사

```bash
python3 -m unittest discover -s scripts   # 스크립트 테스트 (CI도 돌림)
python3 scripts/check.py --base main      # JSON, 버전, frontmatter, 읽기 예산, 트리거, 계약 토큰, README 크기
```

스킬을 고치면 `plugins/<p>/.claude-plugin/plugin.json`과 `.claude-plugin/marketplace.json`의 버전을 함께 올립니다. 그래야 설치된 플러그인이 업데이트됩니다.

## README에 넣는 것

README는 흐름 그림, 상황별 표, 사람이 정하는 곳, 스킬마다 한 줄, 설치만 둡니다. 스킬이 무엇을 어떻게 하는지는 `SKILL.md`에만 씁니다. README를 고치는 때는 스킬이 생기거나 없어지거나 이름이 바뀔 때, 한 줄 요약이나 부르는 말이 바뀔 때, 흐름 그림이나 사람이 정하는 곳이 스킬 본문과 어긋날 때입니다. `check.py`가 README 크기를 제한합니다.

## pstack 따라가기

gbase는 [pstack](https://github.com/cursor/plugins/tree/main/pstack)(MIT, Copyright (c) 2026 Lauren Tan)을 담고 그 변화를 따라갑니다.

- **그대로 따라가는 것.** 스킬 50개(`architect`, `tdd`, `statechart`, `poteto-mode`와 플레이북 21개, `principle-*` 24개 등), 에이전트 `gbase:poteto-agent`·`gbase:comment-sicko`, pstack 안내서(`plugins/base/docs/guide/`)입니다. 업스트림에서 생성하고 여기서 손으로 고치지 않습니다. 스킬 목록에 뜨지 않으며(`disable-model-invocation: true`), 필요한 스킬은 `SKILL.md`를 경로로 읽습니다.
- **gbase 쪽 버전을 쓰는 것.** `how`, `why`, `unslop`, `blast-radius`, `correct`, `create-verify`입니다. 업스트림 변경은 합칠 diff로 옵니다.
- **가져오지 않은 것.** `setup-pstack`, `make-bot-ui`, `no-prose`, worktree 정리 플레이북, benny 자동화입니다. 이유는 [pstack-adapter.md](../plugins/base/references/pstack-adapter.md)와 `scripts/pstack/lock.json`에 있습니다.

```bash
python3 scripts/pstack-sync.py --check   # JSON 한 줄: upstream_sha, locked_sha, changed, skills_changed, custom_changed, new_upstream, removed_upstream
python3 scripts/pstack-sync.py --apply   # 따라가는 항목 재생성, 합칠 diff는 scripts/pstack/pending/에, scripts/pstack/lock.json 갱신
```

매일 도는 루틴이 `--check`를 돌리고, `changed`가 true면 이 레포에서 [pstack-sync.md](../plugins/base/references/pstack-sync.md)를 따르는 `work` 런을 시작합니다. 그 런은 apply하고, 들어온 것을 점검하고, pending diff를 합치고, PR을 엽니다. `scripts/pstack/lock.json`에는 업스트림 커밋과 항목마다 `follow` / `merge` / `skip` / `unusable`과 그 이유가 있습니다.

## 다른 스킬 레포 지켜보기

`python3 scripts/refs-watch.py --check`는 다른 스킬 레포 네 곳(mattpocock/skills, addyosmani/agent-skills, obra/superpowers, anthropics/skills)을 `scripts/refs/lock.json`과 비교해 레포마다 `changed`와 추가·삭제·수정된 `SKILL.md`를 찍습니다. 아무것도 가져오지 않습니다. `--update`는 사람이 본 뒤에만 지금 head를 기록합니다. 같은 루틴에서 돌릴 생각이지만 아직 등록하지 않았습니다.
