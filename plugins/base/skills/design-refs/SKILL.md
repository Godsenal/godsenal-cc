---
name: design-refs
description: "Looks at real apps and sites in a browser before a new screen or a full redesign, and says what to take and leave, with links. Use for design references ('레퍼런스 찾아 줘', '참고할 만한 앱 보여 줘', '잘 만든 다른 서비스 살펴봐 줘'). Not for a small edit or a given design."
---

# design-refs

Look at how real products solved the problem before drawing your own answer. Read-only: no product code changes here.

## 출력 언어

사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 세부: [output-language.md](../../references/output-language.md).

## Steps

1. **Write the problem as one question.** "권한을 묻기 전에 가치를 어떻게 보여주나", not "온보딩 예쁜 앱". The question decides which screens count. When the product or screen is unclear, take the likeliest reading and say which.
2. **Pick where to look.** An app screen starts at a design-research MCP connected to this session (one that searches real apps' screens; an image it returns counts as seen once you open it), or without one at Mobbin's public pages; read [mobbin.md](references/mobbin.md) first. A landing or web page starts at the live sites of competitors and well-made services, with the MCP or Mobbin second. Take about two from outside the product's own field.
3. **Look at 5–8 of them.** Use the browser the environment's rules name, and follow those rules. Screenshot each screen and open the image before writing about it: alt text, page text, and what you remember of an app say nothing about layout. A screen you didn't see is not evidence, so it stays out of the report.
4. **Report**, then stop, or go on to the design when the task asked for one, under `gbase:design-taste` (a reference gives feel, never layout).

## Limits

- **A wall is where you turn back.** At a login, payment, or human check, don't sign up, sign in, pay, or work around it. Don't hand the login to the user either, even where the browser rules say to: references have a public substitute. Look at the public pages instead and name in the report what stayed closed, with logging in as the user's option.
- **No browser or research MCP, or nothing opened** → say you couldn't look and why, and leave 본 것 and 가져올 것 out. A list from memory isn't a substitute, not even a labeled one. When the task also asked for the screen, go on and build it; when references were the whole request, offer to go on without them or once a browser is available.
- Captures stay in a temporary folder (`mktemp -d`), never in the repo or a PR; documents get links only. Open the screens you need one at a time, never a bulk download. Close the tabs or browser space you opened.

## Report

- **질문**
- **본 것** — name, a link that opens that screen, and one line on what the screenshot shows
- **가져올 것** — two or three, each with the reference it came from and why it answers the question here
- **안 가져올 것** — and why
- **우리가 이미 나은 것** — from the product's own screen; no screen to compare yet → say so
- **못 본 것** — walls and pages that failed; leave out when there were none
