# design-taste sources

Where each rule in [SKILL.md](../SKILL.md) comes from. The user's words are verbatim (dates Asia/Seoul, 2026); external references were opened and read when added.

## The user's feedback

| Rule | Date · app | User's words |
|---|---|---|
| 1 | 10-30 · cross-app | "필터는 아래에서 고를수있어요" (an example of the caption the user doesn't want; the ask was to let the UX lead the action instead) |
| 1, 2 | 10-24 · BestFrame | "쓸데없는 캡션이나 설명 빼고 온보딩을 이쁘게, 스와이프 설명 같은 거, 인터랙티브하게." |
| 2, 4 | 10-24 · BestFrame | "맨처음에 들어왔을때 사진불러오는동안 이탈될수있잖아. … (온보딩을 이때 해도 좋을듯). 지금 빈화면에 프로그래스바만 있는데 로띠같은 로딩 애니메이션을 캐릭터하나만들어서 넣어봐도좋을듯." |
| 3 | 10-21 · BestFrame | "갑자기 공유기능은 뭐하러넣음?" |
| 3 | 10-20 · 솜이랑 | "사진이 기기밖으로 안나가는게 뭐그렇게 포인트라고;; 당연한거지" |
| 3, 4 | 10-17 · 솜이랑 | "사진없을때 첫화면 너무 난잡하고 이상해. 사진 격자는 왜있는지모르겠음" |
| 4 | 10-21 · BestFrame | "현재 가지고 있는 사진들 처리를 다 완료했을때 뭔가 보여주면 좋을거같은데" |
| 4, 7 | 10-16 · 솜이랑 | "safe area 를 활용하지않는다거나 ios 최신 ui glass같은거 활용하지 않는게 좀 아쉽네. 사진 로드될때 스켈레톤없는 그런 디테일요소도 좀아쉽고. taste skill도 쓰면좋겠음" |
| 5 | 10-17 · 솜이랑 | "이거 하나씩 올리는 플로우가 별로인데 그냥 여러개 선택하는 플로우로 하면 안됨?" |
| 5 | 10-23 · BestFrame | "사진 리스트 너무 많을때 좀 버벅이는거같은데" |
| 6, 7 | 10-14 · 솜이랑 | "바텀시트가 safearea 대응안되어 x 못누름 사진권한없다고 받으라고함. 바로 받으러가야지;" |
| 7 | 10-17 · 솜이랑 | "댓글달때 입력창이 키보드에가려진다" / "달력 인풋이랑 처음 시작할때 달력 고르는거에서 텍스트안보임" |
| 7 | 10-22 · 솜이랑 | "아이폰 se에서 댓글영역이 잘리는데 스크롤도 안되는거같음" |
| 7 | 10-17 · 솜이랑 | "이걸 글래스 ui라고한거야?? 이런느낌으로해야지" |
| 8 | 10-16 · 솜이랑 | "앱전체리디자인은 뭘 리디자인한건지도 모를정도로 너무 리디자인된게 없어서 별로임" |
| 8 | 10-20 · 솜이랑 | "다크모드에서만 어둡게 보이는거라고 생각했는데 그게 아니라 디폴트가 어둡게바뀐거임?" / "다크모드에서는 검은 스타일 좋거든? 요건 유지하고 밝을 때 어케할지 고민해봐. DESIGN.md를 잘 구축하면 좋겠음" |
| 9 | 10-17 · 솜이랑 | "느낌은 좋은데 홈화면 너무 배꼈는디? ㅋㅋㅋ" |
| 9 | 10-27 · 귤까기 | "실제작품처럼 ㄱ" |
| 10 | 10-16 · 솜이랑 | "AI slop이 너무 많은데? 앱 디자인 관련이나 ai slop 없애는 스킬 해서 적용해야할거같고" |
| 10 | 10-24 · BestFrame | "감도 높게 만들고싶고, AI가 내 취향을 학습한다는것도 살짝 강조되면 좋을 것 같음" |
| 11 | 10-19 · 솜이랑 → BestFrame | "앱스토어에 있는 사진 무슨 우주인 있는거 너무 별론데? 동물사진이나 여행 사진 같은걸로" / "여행에서 찍은 여자사진 같은걸로 하는게 좋을거같은데. 주사용층이 그럴테니까" |
| 1, 3, 4, 5, 10, screen.md | 12-26 · cross-app | "매우좋은내용임" / "빼는게 좋은것 포함해서 싹 적용해" (on [deslop-ui](https://github.com/gwevans/skills), see below) |
| Design options | 10-25 · harness | "시안줄때는 항상 html로 빠르게 목업만들어서 주는 방식" |

### 2026-12-26: deslop-ui, all of it

The user read `deslop-ui` and asked for every rule in it, the four we had suggested leaving out included. The rules are in [screen.md](../../design/references/screen.md), written in our own words (origin and license: [design's sources](../../design/references/sources.md)). Where one met an older line here, the new decision replaced it:

- A side explanation that still helps goes in a tooltip (rule 1). Deleting it comes first, and a tooltip doesn't fix a confusing layout.
- An input's format or limit sits in its one label, not on a line beside it (rule 1).
- An upsell that was asked for or already exists may use color, repeat its button, and show what is locked (rule 3). Adding one unasked is still out.
- An empty state says what the user will get (rule 4), and a long list starts short (rule 5).
- Gradients, emoji as icons, and sparkle icons are out everywhere, not only the purple ones or the ones for AI (rule 10).
- Text fills the page container, and charts use straight lines and square marks (screen.md).
- A design rule the project wrote down wins over these.

## External references

| Rule | Source | What it says |
|---|---|---|
| 1 | [NN/g, 10 Usability Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) | #8 "Interfaces should not contain information that is irrelevant or rarely needed." #10 "It's best if the system doesn't need any additional explanation." |
| 1, 3 | [NN/g, Aesthetic and Minimalist Design](https://www.nngroup.com/articles/aesthetic-minimalist-design/) | "Every extra unit of information in an interface competes with the relevant units of information" |
| 2 | [NN/g, Mobile Instructional Overlays](https://www.nngroup.com/articles/mobile-instructional-overlay/) | "the presence of such instructional screens is often unnecessary." "Users cannot be expected to read a manual before using your app." |
| 1, 3 | [토스피드, 토스는 왜 단순함에 집착할까?](https://toss.im/tossfeed/article/importance-simplicity) | "별다른 설명 없이도 원하는 일을 끝낼 수 있는 매끄럽고 빠른 경험을 만드는 게 궁극적인 사용자 경험의 목표입니다." "경고 문구를 화면에 채워 넣기 보다는 고객이 실수를 했을 때만 무엇이 잘못되었는지 알려주고" |
| 1 | [토스피드, UX Writer 인터뷰](https://toss.im/tossfeed/article/uxwriter-interview) | 잡초 뽑기: "아무런 기능을 하지 않는 단어 … 제거해도 의미 전달에 문제가 없어요." (sentence-level filler, not UI captions) |
| 1 | [Coding Horror, Happy Talk Must Die](https://blog.codinghorror.com/happy-talk-must-die/) | quoting Krug: "You can – and should – eliminate as much happy talk as possible." |
| 1 (exceptions) | [Apple HIG, Writing](https://developer.apple.com/design/human-interface-guidelines/writing) | "use hint or placeholder text so people know how to format the information." (since 2026-12-26 the format goes in the label) "Provide clear next steps on any blank screens." Errors: "display it as close to the problem as possible" |

## X posts

Opened and read in the user's logged-in browser on 2026-10-30 (dates UTC). @dingyi's post was readable only through X's automatic translation, so its quote is the translation.

| Rule | Post | What it says |
|---|---|---|
| 1 | [@DenisJeliazkov, 2025-11-03](https://x.com/DenisJeliazkov/status/1985361405663711480) | "If your UI needs a tooltip, it's not done." (since 2026-12-26 this holds for what the user needs in order to act; a side explanation may be a tooltip) |
| 1 | [@Av1dlive, 2026-10-23](https://x.com/Av1dlive/status/2113673617422848244) | "cut helper text that compensates for confusing layouts. fix the layout." / "place necessary decisions where the user already expects to make them." |
| 1, 3 | [@Pixy7Crypto, 2026-10-24](https://x.com/Pixy7Crypto/status/2114190221658948075) | "필요 없는 버튼, 문구 그냥 다 삭제하세요 진짜 필요한 기능 1~2개만 남기면 됩니다." |
| 1 | [@juneLeee, 2026-04-08](https://x.com/juneLeee/status/2041724855112929367) | (토스 가이드 소개) "CTA 버튼만 보고도 다음 행동을 예상할 수 있어야 한다." |
| 2 | [@maxzrco, 2026-08-10](https://x.com/maxzrco/status/2086919205601820831) | "Every extra screen before that moment is another chance to bounce." |
| 3 | [@marcelkargul, 2026-10-27](https://x.com/marcelkargul/status/2115081397862068277) | "if it can be removed, remove it. every screen. every component. every frame." |
| 4 | [@technicalyblond, 2026-10-25](https://x.com/technicalyblond/status/2114416720202908148) | "Skeletons beat spinners because they reserve layout." |
| 4 | [@MichaelFilipiuk, 2021-11-14](https://x.com/MichaelFilipiuk/status/1459973460885659649) | "Design empty states. … Even a simple line of text is enough to solve that problem." |
| 7 | [@souLyft, 2025-06-17](https://x.com/souLyft/status/1934764678921748944) | "Use Liquid Glass only for the navigation / control layer … Keep the main content layer non-glass" / "Never stack "glass on glass."" |
| 7 | [@simonbs, 2025-07-04](https://x.com/simonbs/status/1941020569904075263) | "In iOS 26, sheets with the new Liquid Glass appearance become opaque at full height." |
| 7 | [@Iorel_X, 2026-10-27](https://x.com/Iorel_X/status/2115159570582786072) | "𝕏 uses true Liquid Glass … Instagram's is just a flat highlight sliding behind the icons." |
| 10 | [@ayushsoni_io, 2026-10-28](https://x.com/ayushsoni_io/status/2115322579187867898) | "design slop indicators - tags - italicized words - instrument serif, negative kerning - over the top detailed UI - dividers …" |
| 10 | [@dingyi, 2026-10-29](https://x.com/dingyi/status/2115790005423734818) | (번역) "보라색 그라데이션" / "카드 왼쪽 가장자리에 컬러 세로선 생성하는 걸 좋아함" |
| 10 | [@yuwen_lu_, 2026-04-06](https://x.com/yuwen_lu_/status/2041187936738447565) | "you see a font awesome icon or an emoji wrapped in a small colored box." / "just drop the icon completely" |

Not found on X: posts on safe areas or keyboard avoidance, and posts criticizing unrequested features such as a share button. Rules 6 and 7's platform details rest on the user's feedback alone.
