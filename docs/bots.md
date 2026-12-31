# 봇·오케스트레이터에서 gbase 돌리기

사람이 붙어 있지 않은 프로그램(데몬이 부르는 `claude -p` 같은 것)이 gbase 스킬을 자기 단계에 끼워 넣는 방법입니다. 약속은 환경 변수, 파일, grep할 수 있는 보고 줄, 그리고 매니페스트 하나입니다. 변수를 하나도 두지 않으면 모든 스킬은 대화형일 때와 똑같이 돕니다.

정본은 세 파일입니다. 여기는 처음 붙이는 사람을 위한 요약입니다.

- [plugins/base/references/orchestrator.md](../plugins/base/references/orchestrator.md): 변수, 보고 줄, 파일 형식 전체
- [plugins/base/references/headless.md](../plugins/base/references/headless.md): 사람이 없을 때 스킬이 따르는 규칙
- [plugins/base/references/runner.md](../plugins/base/references/runner.md): 러너의 실행 폴더, `result.json` 필드, 답 파일 형식

## 환경 변수

| 변수 | 하는 일 |
|---|---|
| `AGENT_HEADLESS=1` | 아무 스킬도 묻지 않습니다. 추천안(또는 되돌릴 수 있고 덜 하는 쪽)을 적용하고 `결정 필요:` 줄을 남깁니다. 배포, 강제 push, 데이터 삭제는 하지 않고, 머지는 작업이 요청했거나 `merge without asking:` 줄이 덮을 때만 합니다. 환경이나 하네스가 잘못돼 우회한 것(없는 파일·명령, 실패한 로그인, 조용히 실패한 도구, 서로 어긋난 지시)은 `환경 문제:` 줄로 보고합니다 |
| `AGENT_ASK_CMD` | 헤드리스에서 질문을 `sh -c "$AGENT_ASK_CMD \"\$@\"" ask "<질문>" --recommend "<선택지>" --option "<선택지>"…`로 보냅니다. 표준 출력이 비어 있지 않으면 그게 답입니다 |
| `AGENT_SHIP_OWNER=orchestrator` | `go`는 로컬 커밋과 PR 본문 초안까지만 합니다. `monitor --until-settled`는 고친 것을 로컬에 커밋하고 초안을 새로 씁니다. 둘 다 리모트를 건드리지 않습니다 |
| `AGENT_SHIP_OWNER=agent` | `go`가 push하고 PR을 열어 `pr: <url>`을 보고합니다. 헤드리스면 이어서 `monitor --until-settled`를 돌리고 `settle:` 줄로 끝냅니다. 리베이스는 호출이 직접 요청할 때만 합니다(explicitly asks to rebase). 머지는 작업이 요청했거나 환경 파일의 `merge without asking:` 줄이 그 PR을 덮을 때만 합니다 |
| `AGENT_PR_BODY_FILE` | 초안이 갈 곳(1줄 제목, 2줄 빈 줄, 그다음 본문). 기본값 `$(git rev-parse --absolute-git-dir)/gbase/pr-body.md` |
| `AGENT_EVIDENCE_FILE` | `go`, `reproduce`, `monitor --until-settled`가 `{"step","result","command","detail","cause"?}` JSON 줄을 덧붙입니다. `result`는 `pass`, `fail`, `skip`, `open`(아직 열린 발견이나 대기, 실패가 아님) |

## 매니페스트

[plugins/base/.claude-plugin/factory.json](../plugins/base/.claude-plugin/factory.json)은 슬롯(`work`, `review`, `review2`, `polish`, `checks`, `behavior`, `ship`, `settle`, `learn`, `content`, `task`, `reproduce`, `mockup`)마다 호출 방법, 읽는 변수, 기본 모델을 적어 둡니다. `review2`는 `gbase:review`를 보고 전용으로 Opus와 Sonnet에서 동시에 돌려 두 표를 합칩니다.

## 러너: `scripts/gbase-run`

이 레포의 체크아웃에서 슬롯 하나를 헤드리스로 돌리고, 폴러가 읽을 `result.json`을 씁니다.

- **누가 쓰나.** 사람 없이 Claude Code를 띄우는 봇이나 데몬이 씁니다. 대화형 세션의 사람은 `/gbase:work`를 칩니다.
- **언제 쓰나.** 그런 봇이 Claude Code를 부를 때마다 씁니다. 레포 변경은 `--slot work`, gshorts 콘텐츠는 `--slot content`, 그 밖(조사, 일정 변경)은 `--slot task`로 돌립니다. 맨 `claude -p`는 쓰지 않습니다.
- **백그라운드로 돌릴 때.** `gbase-run start <인자>` 한 줄로 돌립니다. `nohup claude -p … --dangerously-skip-permissions`처럼 길게 쓰지 않습니다. 권한 모드는 러너가 정하고, 그 긴 명령은 권한 분류기가 막습니다. git이 아닌 폴더에서 도는 content·task 런은 `--repo` 대신 `--dir <폴더>`를 씁니다.
- **맨 `claude -p`에서 `/gbase:work`를 부르면 안 되는 이유.** 헤드리스 변수가 없어 질문에서 멈추고, origin에서 만든 worktree가 아니라 지금 체크아웃된 브랜치 위에서 만들고, `result.json`도 `stop`도 교훈 전달도 없고, 봇은 끝났는지 알 길이 없습니다.

```
scripts/gbase-run --repo ~/code/app --slot ship --task "로그인 500 수정" --worktree login-fix
scripts/gbase-run --repo ~/code/app --slot work --task "T-12" --worktree t12 --ship-owner agent   # push·PR까지, result.json pr_url
scripts/gbase-run --repo ~/code/app --slot review2
scripts/gbase-run --repo ~/LTH/insta --slot content --task-file task.md   # 긴 작업은 파일로; 교훈: 줄이 있으면 next: 줄로 work 런 명령을 출력
scripts/gbase-run start --slot task --dir ~/.gbase/tasks/x --task-file ~/.gbase/tasks/x/prompt.md --account c5   # 백그라운드: run id와 result.json 경로만 찍고 바로 끝남(next:는 result.json의 next); --dir는 git 아닌 폴더(task·content); --account는 그 계정부터
scripts/gbase-run --repo ~/code/app --slot work --task-file rules.md --worktree rules --exclusive   # --exclusive 런끼리 차례로, 같은 레포의 다른 런이 끝난 뒤 시작
scripts/gbase-run --answers answers.json        # 이전 실행의 결정 필요: 줄에 답하고 이어서 실행
scripts/gbase-run status <run-id>               # 진행 중이면 "status": "running"
scripts/gbase-run stop <run-id> --reason "..."  # claude와 그 하위 프로세스까지 종료, 사유는 result.json stop_reason
scripts/gbase-run list
scripts/gbase-run cite <run-id>                 # "Claude Code · opus · 계정 default · run <id> · 스킬 gbase:work→go" 한 줄
scripts/gbase-run land <run-id>                 # origin 없는 레포: 런의 커밋을 base 브랜치에 fast-forward 또는 cherry-pick
scripts/gbase-run gc --older-than 3d            # 끝난 런의 worktree 중 base·PR에 들어갔거나 커밋 없는 것만 삭제, 14일 지난 branch-pr 백업 커밋도 삭제 (--dry-run)
scripts/gbase-run doctor                        # 계정 목록·계정별 preflight·마지막 gc·worktree 수와 크기; 문제가 있으면 exit 1
GBASE_NOTIFY_CMD=<알림 스크립트> scripts/gbase-run start …   # 런이 끝나면 <cmd> <run-id> <status> <exit-code> <result.json> 한 번 (실패해도 status는 그대로)
```

`<알림 스크립트>`는 자리표시자입니다. 이 머신에 실제로 있는 실행 파일로 바꿉니다. OpenBot 머신에는 봇의 루틴을 실행해 봇을 깨우는 공용 스크립트가 있습니다: `GBASE_NOTIFY_CMD="$HOME/OpenBot/Shared/gbase-notify.sh <agentId> <routineId>"`. 첫 단어가 실행 파일도 PATH의 명령도 아니면 런은 작업 트리를 만들기 전에 바로 실패하고, `start`에 알림 명령이 없으면 "nothing will be woken" 경고를 한 줄 냅니다.

### 러너가 하는 일

- `AGENT_HEADLESS=1`과 나머지 변수를 둡니다. ship owner 기본값은 `orchestrator`라 아무것도 push되지 않습니다.
- gbase와 슬롯이 이름 붙인 플러그인(예: `content`의 gshorts)을 체크아웃에서 `--plugin-dir`로 불러오고, `ScheduleWakeup`·`CronCreate`를 막고, 자식 프로세스에서 `GITHUB_TOKEN`을 지웁니다.
- `--worktree <이름>` 브랜치(`gbase/<이름>`, `git config gbase.branchPrefix`가 있으면 `<prefix><이름>`)를 지금 브랜치가 아니라 `origin`의 기본 브랜치(또는 `--base`)에서 만듭니다. 마지막 줄에 `result.json` 경로를 찍습니다.
- 같은 레포(origin URL로 판단, 클론 두 개도 하나)에 다른 런이 돌고 있으면 경고하고 `concurrent`에 적습니다. `--exclusive` 런은 하나씩 돕니다.
- `work`나 `ship` 런이 변경을 남긴 채 `pr:`·`ship:` 줄 없이 끝나면 `gbase:go`를 마치도록 한 번 이어서 돌립니다.
- content 런의 `교훈:` 줄은 `lessons`와 `lessons.md`에 들어가고, 그걸 올릴 `work` 런 명령이 `next:`로 나옵니다. 그 런들은 PR이 끝날 때까지 `lessons` 브랜치 하나를 같이 씁니다.
- `결정 필요:` 줄은 `decisions`로, `환경 문제:` 줄은 `reported_problems`로 `result.json`에 들어갑니다. 주간 점검은 로그 대신 이걸 읽습니다.
- 계정은 `GBASE_ACCOUNTS`(`default:~/.claude,c5:~/.claude-5`), `$GBASE_HOME/accounts`, 둘 다 없으면 dotfiles 레지스트리(`~/.config/dot/claude/accounts.conf`와 `enabled`)에서 읽습니다. 워크트리를 만들기 전에 계정마다 확인하고 `Not logged in`이나 사용량 한도면 다음 계정으로 넘어갑니다. `--account`는 그 계정을 먼저 씁니다.
- `task` 런에서는 스킬이 하나도 안 불리므로 프롬프트에 헤드리스 규칙 한 문단이 붙습니다. Claude를 아직 직접 띄우는 봇은 [harness.md](../plugins/base/references/harness.md)를 복사해 씁니다.
- `origin`이 없는 레포에서는 메인 체크아웃의 지금 브랜치가 base이고, `landed.contains_head`가 런의 커밋이 거기 들어갔는지 알려 줍니다(`gbase-run land`가 넣습니다).

### 운영하면서 지킬 것

- 러너를 업데이트하면 새 기능에 필요한 설정을 같은 배포에서 켜고 `gbase-run doctor`로 확인합니다.
- 플러그인과 `factory.json`은 체크아웃에서 오므로 체크아웃을 `origin`의 기본 브랜치에 둡니다. 옛 기능 브랜치에 둔 체크아웃은 설치된 버전과 상관없이 그 브랜치의 스킬로 돕니다. 1.32.0 브랜치에 둔 체크아웃에는 1.34.0 러너 옵션이 하나도 없었습니다.
- 콘텐츠 봇 머신에는 `gshorts@godsenal`도 설치합니다.
