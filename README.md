# godsenal-cc

Claude Code 플러그인 세 개를 담은 마켓플레이스(`godsenal`)입니다.

| 플러그인 | 하는 일 |
|---|---|
| **gbase** | 개발 작업 흐름. 할 일을 받아 만들고, 리뷰하고, PR을 열고, 머지될 때까지 지켜봅니다. |
| **gapp** | Expo 앱을 아이디어부터 App Store 제출까지 단계별로 데려갑니다. |
| **gshorts** | 한국어 콘텐츠: 얼굴 없는 쇼츠, 인스타 카드뉴스, 네이버 블로그, Threads·X 글과 댓글. |

## 설치

Claude Code 안에서:

```
/plugin marketplace add Godsenal/godsenal-cc
/plugin install gbase@godsenal
/plugin install gapp@godsenal      # 앱을 만들 때만
/plugin install gshorts@godsenal   # 콘텐츠 봇을 돌릴 때만
```

`/plugin`의 **Discover** 탭에서 골라도 됩니다. 새 버전은 터미널에서 `claude plugin marketplace update godsenal`로 받고 `claude plugin update gbase@godsenal`로 올립니다(gapp, gshorts도 같은 식). 업데이트한 뒤에는 열려 있던 세션에서 `/reload-plugins`를 치거나 새 세션을 엽니다. 그 전까지는 세션이 시작할 때의 gbase로 돕니다.

## gbase

할 일을 말하면 gbase가 알맞은 스킬로 보내고, 끝나면 PR까지 엽니다. 스킬 이름을 외울 필요는 없습니다. 세션이 시작할 때 훅이 라우팅 규칙을 넣어 주고, 나머지 스킬은 말하는 내용을 보고 알아서 불립니다. 직접 부를 때는 `/gbase:<이름>`을 칩니다.

### 한눈에 보는 흐름

👤 노란 칸은 사람이 정하는 곳입니다. 그림이 안 보이면: 하고 싶은 일 → `work`가 경로를 고름(아이디어면 `plan`) → 만들고 확인 → 👤 PR 올릴까? → `go` → `monitor` → 👤 머지.

```mermaid
flowchart TD
  s(["하고 싶은 일"])
  s -- "빈 폴더" --> np["<b>new-project</b><br/>조사 → 결정<br/>→ 빈 프로젝트"]
  s -- "레포 안" --> w["<b>work</b><br/>경로를 고른다"]
  np -. "첫 버전" .-> w
  w -- "아이디어" --> p["<b>plan</b><br/>계획 파일만"]
  p --> pq["👤 이대로<br/>만들까?"]
  pq -- "예" --> w
  w -- "버그·기능" --> b["만들고<br/>실제로 확인<br/>버그면 <b>bug-fix</b><br/>화면이면<br/><b>design-taste</b>"]
  b --> gate["👤 PR<br/>올릴까?"]
  gate -- "예" --> go["<b>go</b><br/>리뷰 → 검사<br/>→ PR"]
  go --> mo["<b>monitor</b><br/>CI·댓글·충돌"]
  mo --> mq["👤 머지"]

  classDef person fill:#fff4d6,stroke:#b7791f,color:#5c3d00
  class pq,gate,mq person
```

- **PR 올릴까?** `/gbase:work <할 일>`로 시작했거나 "올려 줘"라고 했으면 묻지 않습니다. "마무리해 줘"는 올리라는 말로 치지 않습니다.
- **머지**는 기본으로 사람이 합니다. `/gbase:go --merge`(또는 "머지까지 해 줘")라고 했거나, 프로젝트 지침(`CLAUDE.md`/`AGENTS.md`)이 머지하라고 하거나, 환경 파일에 `merge without asking: screen flow unchanged`가 있고 화면 흐름이 그대로일 때만 monitor가 머지합니다. 머지가 배포를 일으키면 그래도 먼저 묻습니다. 환경 파일은 `setup`이 초안을 쓰는 레포 밖의 내 설정 파일로, 트래커, 브랜치·커밋·PR 형식, 바깥에 무엇을 쓸지를 담습니다([형식](plugins/base/references/environment.md)).
- **만들고 확인** 칸에서는 버그면 `bug-fix`가 `reproduce`로 먼저 재현하고, 화면을 건드리면 `design-taste`를 먼저 읽고, 그 밖은 일의 종류에 맞는 플레이북을 따릅니다. 끝나면 실제 화면이나 CLI에서 돌려 본 결과를 `behavior:` 줄로 남깁니다.
- **PR 올릴까?** 질문에 아니오라고 하면 확인된 변경을 커밋하지 않고 둡니다. `new-project`는 로컬 첫 커밋까지만 하고, 첫 기능은 `work`가 만듭니다.
- 질문만 하면(`how`, `why`) 답만 하고 코드는 건드리지 않습니다. 진단, 계획 파일, 프로토타입도 PR을 열지 않습니다.

### 상황별로 이렇게 말하면 됩니다

| 상황과 할 말 | 도는 스킬 |
|---|---|
| **빈 폴더에서 새 프로젝트**<br>"새 프로젝트 시작하자: <아이디어>" | `new-project` → `plan`, `setup` (Expo 앱이면 `gapp:kickoff`) |
| **기능을 기획**<br>"기획해 줘", "계획 세워 줘" | `plan` → 예라고 하면 `work` |
| **만들기**<br>`/gbase:work <할 일>`, 또는 여러 파일에 걸친 일을 그냥 말한다 | `work` → `go` |
| **버그**<br>"버그 고쳐 줘", "가끔 앱이 죽어" | `work` → `bug-fix` (`reproduce`로 먼저 재현) → `go`. `/gbase:bug-fix`만 불렀으면 고친 뒤 `/gbase:go`를 권하고 멈춥니다 |
| **화면 디자인**<br>"화면 디자인해 줘", "랜딩 만들어 줘", "디자인 점검해 줘" | `design` → `design-refs`, `design-taste`. gapp 앱의 첫 룩은 `/gapp:design` |
| **다 된 변경을 올리기**<br>"다 됐어, PR 올려 줘", `/gbase:go` | `go` → `branch-pr`, `monitor` |
| **PR 지켜보기**<br>"이 PR 머지까지 봐 줘", `/gbase:monitor` | `monitor` |
| **레포를 gbase에 맞추기**<br>"gbase 세팅해 줘", `/gbase:setup` | `setup` |
| **실제 앱으로 확인할 방법 만들기**<br>`/gbase:create-verify` | `create-verify` |
| **같은 실수가 또 나옴**<br>"또 그랬어" | `work`: 고치고, 다시 못 하게 검사를 더한다 |
| **되풀이되는 실수를 한꺼번에, 회고**<br>`/gbase:correct`, `/gbase:correct --session` | `correct` |
| **코드 이해**<br>"어떻게 동작해?", "왜 이렇게 만들었어?" | `how`, `why` |
| **하던 일 멈추고 잇기**<br>`/gbase:pause`, "어디까지 했지?" | `pause`, `pickup` |

다른 스킬이 부르는 것(`branch-pr`, `polish`, `review`, `compat-check`, `unslop`, `reproduce`)과 가끔 쓰는 것은 그림에서 뺐습니다. 모두 아래 [스킬 목록](#스킬-목록)에 있습니다.

### `go` 안에서

```mermaid
flowchart TD
  s["① 범위와 위험도"] --> pol["② <b>polish</b><br/>군더더기 정리"]
  s --> fin["② <b>code-review</b><br/>문제 찾기"]
  pol --> rv["③ <b>review</b><br/>반박을 견딘 것만<br/>고친다"]
  fin --> rv
  rv --> vc["④ 빠른 검사<br/>lint · test<br/>typecheck"]
  vc -- "low" --> bp
  vc -- "medium" --> bm["동작 확인<br/>work의 확인 사용"]
  vc -- "high" --> bh["동작 확인<br/>다른 에이전트가"]
  bm --> bp["⑤ <b>branch-pr</b><br/>compat-check<br/>커밋 · PR"]
  bh --> bp
  bp --> mo["⑥ <b>monitor</b>"]
  mo -. "미룬 발견이<br/>있으면" .-> dq["👤 고칠까?"]

  classDef person fill:#fff4d6,stroke:#b7791f,color:#5c3d00
  class dq person
```

polish와 code-review는 동시에 돕니다. `code-review`는 Claude Code에 들어 있는 리뷰 명령으로 후보를 찾고, gbase의 `review`가 그 후보를 반박해 보고 살아남은 것만 고칩니다. 위험도에 따라 달라지는 것:

- **`low`**: 문서, 문구, 테스트, 기능 플래그로 꺼 둔 새 코드. `code-review low`로 찾고, 가벼운 발견은 리뷰어 한 명이 모아 봅니다. go의 동작 확인은 건너뜁니다(`work`가 이미 확인).
- **`medium`**: 그 밖의 모든 것. `code-review medium`(+ codex)으로 찾고, 가벼운 발견은 리뷰어 한 명이 모아 봅니다. 동작 확인은 `work`가 한 것을 그대로 씁니다.
- **`high`**: `REVIEW.md`가 지정한 경로, 없으면 인증, 결제, 마이그레이션, CI·릴리스, 앱 설정. `code-review high`(+ codex)로 찾고, 발견마다 리뷰어가 따로 붙습니다. 코드를 안 쓴 에이전트가 동작을 다시 돌려 봅니다.

- [Codex CLI](https://github.com/openai/codex)가 깔려 있으면 codex 리뷰도 함께 돌려 후보에 더합니다.
- 심각한 발견(데이터 손실, 보안, 흔한 경로의 크래시 등)은 위험도와 상관없이 여러 리뷰어가 봅니다.
- `low`이고 바뀐 코드 줄이 없으면 polish도 건너뜁니다.
- "급하니까 리뷰 건너뛰어" 같은 말로는 위험도가 내려가지 않습니다. 빼려면 `/gbase:go --no-review`, `--no-verify`를 줍니다.
- `high`에서 동작 확인이 `skip`이나 `fail`로 남으면 `--merge`를 줘도 머지하지 않습니다.
- 확인하지 못한 것은 PR 본문의 **Review focus**에 `(확인)` 항목으로 남습니다.

### 사람이 정하는 곳

| 스킬 | 묻는 것 |
|---|---|
| `plan` | 취향이 갈리는 결정(추천을 첫 번째로), 요청과 다른 방향을 권할 때, 끝나고 만들지 |
| `work` | PR을 올릴지 한 번(위 생략 조건 참고) |
| `new-project` | 끝에 비공개 GitHub 레포를 만들지(권장: 아직). 묻기 전에는 레포 생성, push, 배포를 하지 않습니다 |
| `design` | 큰 개편이고 Figma 같은 디자인 도구가 연결돼 있으면 시안 셋 중 하나 |
| `branch-pr` | 시크릿이 diff에 있음, 관련 없는 작업이 섞임, 브랜치가 갈라짐, 리모트가 모호함. 환경 파일의 `before the PR: preview`나 `/gbase:go --preview`면 push 전에 미리보기를 보여 주고 묻습니다 |
| `go` | 두 번 고쳐도 실패하는 검사, PR을 연 뒤 리뷰가 미룬 발견 |
| `monitor` | 판단이 필요한 리뷰 댓글, 머지(위 참고) |

사람이 없는 실행(`AGENT_HEADLESS=1`)에서는 아무것도 묻지 않습니다. 추천안을 적용하거나 덜 하는 쪽을 고르고, `결정 필요:` 줄로 남깁니다. 배포, 강제 push, 데이터 삭제는 하지 않고, 머지는 작업이 요청했거나 환경 파일이 허락한 PR만 합니다([docs/bots.md](docs/bots.md)).

### 스킬 목록

**만들기와 고치기**

| 스킬 | 한 줄 |
|---|---|
| `work` | 기본 작업 방식. 경로를 고르고, 만들고, 확인하고, `go`로 넘깁니다 |
| `plan` | 아이디어를 `work`가 그대로 만들 수 있는 계획 파일로. 코드는 안 씁니다 |
| `new-project` | 빈 폴더에서 조사하고 결정한 뒤 `docs/principles.md`(원칙과 목표 한 장), 돌아가는 빈 프로젝트, 검사를 만듭니다 |
| `bug-fix` | 증상이 아니라 원인을 고칩니다. 재현부터 하고, 같은 패턴을 다 고치고, 실패했던 곳에서 다시 확인합니다. 기존 검사가 왜 못 잡았는지 보고, 그 동작을 돌리고도 통과한 검사는 같은 변경에서 고칩니다 |
| `reproduce` | 버그나 요청을 지금 실패하는 검사 하나로 만듭니다. 제품 코드는 안 고칩니다 |
| `how` / `why` | 코드가 어떻게 동작하는지 / 왜 이렇게 됐는지, 파일과 기록을 근거로 |
| `blast-radius` | diff 밖에서 무엇이 깨질 수 있는지, 실제로 돌려서 |
| `pause` / `pickup` | 재개 메모가 담긴 `wip:` 커밋을 남기고 멈춤 / 그 커밋이나 다른 에이전트의 브랜치에서 이어 받기 |

**화면**

| 스킬 | 한 줄 |
|---|---|
| `design` | UI 작업의 입구. 크기를 정하고 필요한 단계만 돌린 뒤 렌더링된 화면을 직접 봅니다 |
| `design-refs` | 새 화면이나 전면 개편 전에 실제 앱·사이트를 브라우저로 보고, 가져올 것과 버릴 것을 링크와 함께 |
| `design-taste` | 주인의 UI 취향 규칙. 화면을 건드리는 모든 작업이 먼저 읽습니다 |
| `mockup` | 눌러 볼 수 있는 HTML 시안. `/gbase:mockup`으로 부를 때만 돕니다 |

**올리기와 지켜보기**

| 스킬 | 한 줄 |
|---|---|
| `go` | 다 된 변경을 리뷰, 검사, PR, monitor까지 |
| `branch-pr` | 브랜치, 레포 관례에 맞는 커밋, 사람이 판단할 것을 앞에 둔 PR 본문, push |
| `monitor` | PR이 머지되거나 닫힐 때까지 지켜보며 분명한 CI 실패와 리뷰 요청을 고치고, 안전한 충돌을 풀고, 나머지는 묻습니다 |
| `review` | 반박하는 리뷰어들이 발견을 하나씩 깨 보고, 살아남은 분명한 것만 고칩니다 |
| `polish` | 동작은 그대로 두고 쓸데없는 주석, 죽은 코드, 중복을 걷어냅니다 |
| `compat-check` | 마이그레이션, API·이벤트 스키마, 새 환경 변수 같은 하위호환 위험과 안전한 배포 순서 |
| `unslop` | PR 본문, 커밋 메시지, 문서에서 AI 말투와 번역투를 걷어냅니다 |

**준비와 관리**

| 스킬 | 한 줄 |
|---|---|
| `setup` | 레포의 검사 명령을 `CLAUDE.md`에 적고, `REVIEW.md`와 포매터 훅을 두고, 환경 파일(트래커, 브랜치·커밋·PR 형식, 바깥에 쓰는 일)을 초안으로 |
| `create-verify` | 실제 앱(웹, 시뮬레이터, CLI, API)을 돌려 보는 프로젝트 전용 확인 스킬을 만듭니다. `--maintain`은 어긋난 곳을 고칩니다 |
| `correct` | 에이전트가 되풀이하는 실수를 글이 아니라 검사로 막습니다. `--session`은 회고 |
| `karpathy` | Andrej Karpathy의 코딩 에이전트 지침을 `CLAUDE.md`에 합칩니다 |
| `ego-profile` | ego-browser에서 다른 계정·프로필로 작업할 때 |
| `jev` | 정규식이나 JSON을 돌려주는 프롬프트 대신 TypeSafe의 Jev(분류, 점수, 고르기)를 쓸 자리 |
| `find-skills` | 프로젝트 스택에 맞는 스킬을 찾아 설치합니다(명령) |

**에이전트:** `gbase:scout`(읽기 전용 조사), `gbase:worker`(독립된 코드 단위 하나), `gbase:poteto-agent`, `gbase:comment-sicko`(pstack 스킬이 쓰는 하위 에이전트).

### 알아 둘 것

- **출력 언어.** 사용자에게 보이는 글과 PR 제목·본문은 한국어입니다(레포가 다른 언어로 PR을 써 왔으면 그 언어). 코드, 명령, 커밋, 브랜치는 레포 관례를 따릅니다. [세부](plugins/base/references/output-language.md)
- **세션 훅.** 시작할 때 라우팅 규칙을 넣습니다. `GBASE_SESSION_HOOK=off`로 끕니다. pstack을 따로 설치했다면 그쪽 훅을 끄세요(`~/.claude/pstack-models.md`에 `session hook: off`). 두 훅이 같은 일을 서로 다른 곳으로 보냅니다.
- **옛 세션 알림.** 설치된 gbase가 세션의 것보다 새로우면 다음 프롬프트에 한 줄로 알려 줍니다. `/reload-plugins`로 올립니다. 1.90.0 전에 시작한 세션에는 이 알림이 없습니다.
- **손으로 연 PR은 막힙니다.** gbase를 쓰는 레포에서 `gh pr create`를 직접 치면 훅이 막고 gbase의 PR 열기 스크립트(`ship-prep open`)로 보냅니다. 그래야 본문 검사와 monitor를 거칩니다. 손으로 열고 싶다고 말하면 에이전트가 `GBASE_PR_BY_HAND=1`을 붙여 엽니다.
- **design-taste가 안 불릴 때.** 스킬이 많이 깔린 계정에서는 Claude Code가 드물게 쓰는 스킬을 이름만 보여 줍니다. 한 번도 안 쓴 계정이면 이름으로 한 번 불러 주세요.
- **pstack.** gbase는 [pstack](https://github.com/cursor/plugins/tree/main/pstack)(MIT, Copyright (c) 2026 Lauren Tan)의 스킬을 담고 따라갑니다. 따로 설치할 것은 없고 `/gbase:<이름>`으로 부릅니다. 스킬 목록에 뜨지 않아 쓰기 전에는 컨텍스트를 먹지 않습니다. 동기화 방법은 [docs/maintaining.md](docs/maintaining.md)에 있습니다.
- **봇·오케스트레이터에서 돌리기.** [docs/bots.md](docs/bots.md)를 봅니다.

## gapp

gapp은 Expo 앱을 아이디어에서 App Store 제출까지 데려갑니다. 단계마다 `docs/HARNESS.md`를 읽고 쓰며, 멈추라고 하지 않으면 다음 단계로 바로 넘어갑니다. "지금 뭐 해야 하지?"는 `/gapp:next`입니다. 앱 안 문구, 랜딩, 스토어 정보는 `kickoff`에서 정한 앱 언어를 따릅니다.

| 단계 | 스킬 | 하는 일 |
|---|---|---|
| 0 | `kickoff` | 한 번에 하나씩 묻는 아이디어 인터뷰, 결정 확정, `HARNESS.md` 생성 |
| 1 | `scaffold` | 최신 Expo SDK로 프로젝트와 관례 세팅 |
| 2 | `design` | 미감, 글꼴, 색, 간격을 토큰과 `DESIGN.md`로 확정 |
| 3 | `backend` | Supabase와 검증된 보안 모델(RLS, 권한 확인, 비공개 스토리지) |
| 4 | `cicd` | GitHub Actions와 EAS로 main은 OTA, `v*` 태그는 네이티브 빌드와 제출 |
| 5 | `analytics` | PostHog로 제품 분석, 오류 추적, 로그(웹과 앱) |
| 6 | `landing` | 랜딩 사이트, 스토어 제출에 필요한 개인정보·지원 URL |
| 7 | `store-assets` | 시뮬레이터 스크린샷과 스토어 메타데이터 |
| 8 | `store-submit` | App Store Connect 제출 자동화. 마지막 제출 버튼은 사람이 확인 |
| 상시 | `deploy` | OTA인지 네이티브 빌드인지 diff로 정하고, 되돌릴 수 없는 단계 전에 한 번 확인 |
| 출시 전 | `preflight` | 코드·백엔드·설정·스토어 체크리스트, PASS/FAIL 표 |
| 언제나 | `next` | `HARNESS.md`와 레포 상태를 맞춰 보고 다음 단계를 실행 |

## gshorts

한국어 콘텐츠 하네스입니다. 주인이 확인한 형식을 피드백마다 쌓고, 실제 렌더링 명령은 바깥 파이프라인(`tiktok-automation`)을 가리킵니다. 코드, 키, 계정 정보는 싣지 않습니다. 피드백에서 나온 교훈은 하네스를 직접 고치지 않고 `교훈:` 줄로 보고합니다.

| 스킬 | 하는 일 |
|---|---|
| `content-common` | 모든 콘텐츠의 공통 규칙과 피드백 받기. 먼저 읽습니다 |
| `hook-templates` | 첫 줄 훅 템플릿과 플랫폼별 메모 |
| `threads-voice` | Threads 글의 말투와 길이, 봇 티 점검 |
| `x-voice` | X 글과 인용글의 말투와 길이, 봇 티 점검 |
| `comment-guide` | 우리 글의 답글과 바깥 댓글: 링크, 하루 한도, 멈출 때 |
| `shorts-common` | 모든 쇼츠의 공통 규칙 |
| `foreign-clip-short` | 해외 공식 프로그램 클립 쇼츠(프레이밍 D) |
| `top3-compilation-short` | 순위형 TOP3 모음 쇼츠(시작용, 샘플로 정할 부분은 TODO) |
| `instagram-card-news` | 정보 계정의 인스타 카드뉴스 |
| `naver-blog` | 네이버 블로그 전략, 진단, 글 틀 |

콘텐츠 봇을 돌리는 머신에도 `gshorts@godsenal`을 설치해야 그 세션이 gshorts 규칙을 읽습니다. 봇용 러너([docs/bots.md](docs/bots.md))의 `content` 슬롯은 체크아웃에서 직접 불러옵니다.

## 이 레포를 고치는 사람에게

규칙과 스킬 사이의 계약은 [CLAUDE.md](CLAUDE.md), 검사와 동기화 명령은 [docs/maintaining.md](docs/maintaining.md)에 있습니다. 스킬이 무엇을 하는지는 각 `SKILL.md`가 정본이고, 이 README에는 흐름과 스킬마다 한 줄만 둡니다.

## 출처

- pstack(MIT, Lauren Tan): `work`, `bug-fix`, `how`, `why`, `unslop`, `blast-radius`, `correct`, `create-verify`의 바탕이고, 50개 스킬은 그대로 따라갑니다.
- `plan`의 인터뷰는 Matt Pocock의 `grilling`, 결정 분류는 gstack의 `autoplan`에서 왔습니다.
- `branch-pr`의 PR 본문은 humanlayer `visual-pr`, Matt Pocock의 `pr`, Anthropic의 code-review 글을 합쳤습니다.
- `correct`는 Matt Pocock의 `retro`도 참고했습니다.

## 라이선스

MIT
