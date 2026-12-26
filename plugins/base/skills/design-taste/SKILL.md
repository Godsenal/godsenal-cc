---
name: design-taste
description: "Holds the user's own UI/UX taste: layout and defaults lead the action instead of a caption, interactive onboarding, no unrequested feature, empty and loading states that earn every element, platform details (safe area, keyboard). Use when building, changing, or reviewing any app or web screen, component, onboarding, on-screen copy, icon, or App Store screenshot, and on design feedback ('화면 디자인 손봐 줘', 'UI 다듬어 줘'). Not when handed a design to match (Figma, a picked mockup)."
---

# design-taste

**A new screen or flow, a landing page, or a full redesign: call `Skill(skill: "gbase:design")` first**, before choosing a layout. It runs the steps around these rules: real references, the look, and a check of the rendered screen. Skip it when `gbase:design` is what brought you here, and for an edit to an existing screen, a given design, a task whose brief or session already settles the references and the look, a `gbase:mockup` round, or the `/gapp:design` stage.

The user's taste, from their own feedback (dates and words in [sources.md](references/sources.md)). Apply it while building, not as a pass afterwards. **Read [screen.md](../design/references/screen.md) too**, before an edit that adds, removes, moves, restyles, or rewords something on a screen, and when reviewing one: the user took all of its rules on words, clutter, layout, behavior, and charts.

The app's `DESIGN.md`, tokens, and design system decide the look, and a design rule the project wrote down wins over a rule here or in screen.md where they conflict. An unwritten look the screens share still sets the color, type, and spacing to follow, but neither it nor a token's value excuses a break of these rules.

**These rules outrank every outside design skill** (`impeccable`, `design-taste-frontend`, `frontend-design`, `emil-design-eng`, and any like them), whichever loaded first. Where one asks for what a rule here rejects (an extra section, an explaining line, a quota of moving elements), leave it out; the rest of its advice is optional.

## 출력 언어

사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 세부: [output-language.md](../../references/output-language.md). 보고 줄의 접두사(`교훈:` 등)도 그대로 둔다. 앱 안의 UI 문구는 앱의 언어를 따른다.

## Rules

1. **The UI leads; no caption explains it.** This is the one that keeps coming back. A line like "아래에서 필터를 고를 수 있어요", "스와이프해서 넘겨보세요", or "탭해서 자세히 보기" means the layout isn't doing its job: put the control where it's expected, make it look tappable, show a selected default or a preview (the next card peeking from the edge), then delete the line. Text stays only where the UI can't carry it: a format or limit, inside the field's one label (비밀번호 (8자 이상)); a money or irreversible consequence; an error at the moment it happens; what an empty state will give and its next step. A side explanation that still helps after that goes in a tooltip, never on the page; a tooltip doesn't excuse a layout that needs explaining.
2. **Onboarding is something to do, not to read.** No pages of explanation or coach marks; let the first real action teach the gesture (swipe the actual card). Put onboarding where the user would otherwise wait (the first photo import, a long load), so the wait isn't a blank screen with a progress bar.
3. **Nothing the user didn't ask for.** No share button, extra step, or upsell added to a screen on your own, and no marketing of what users take for granted ("사진이 기기 밖으로 안 나가요" is not a selling point). Before adding an element, name the user action it serves; an element you can't justify (a photo grid on an empty screen) comes out. An upsell the product already has, or the user asked for, is a different case: it may use color, repeat its button, and show what is locked (screen.md).
4. **Empty, loading, and done states are designed screens.** An empty first screen says in one line what the user will get, with one clear next action and nothing else. Images load behind a skeleton in their final size, which keeps the layout from jumping the way a spinner does. Finishing a long task gets its own moment, quiet and without new features.
5. **Batch the repetitive flow.** When the user will do the same thing many times (importing photos), give multi-select, not one at a time. A long list starts short with "더 보기". One the user opens in order to scroll (a photo picker, a feed), or that opens to thousands, stays smooth: virtualize and use thumbnails.
6. **Ask for what you need; don't tell the user to go get it.** A missing permission triggers the system prompt, or opens the right Settings page if already denied, from the button that needed it, not a message saying permission is required.
7. **Platform details are part of done, not polish.** Respect safe areas (a sheet's close button must be reachable), keep inputs above the keyboard, check the smallest supported screen (iPhone SE: nothing clipped, everything scrolls), keep text legible in every picker and input in both light and dark. On iOS use the system's Liquid Glass material on the control layer (tab bar, toolbar, sheets), never on content and never glass on glass, and not a flat translucent box called glass.
8. **A redesign must be visible.** If the before and after need a caption to tell apart, it wasn't a redesign: change hierarchy, grouping, or emphasis (an app screen keeps the structure people know for its kind), and show the two side by side. Don't flip the app's default appearance (light ↔ dark) as a side effect; that's the user's call.
9. **Follow a reference's feel, not its layout.** When the user points at another app, take its material, rhythm, and type, and keep this app's own structure. A home screen that reads as a copy gets rejected as fast as one that ignores the reference. When the UI imitates a real-world thing, match the real thing ("실제 작품처럼"), not a schematic of it.
10. **No AI tells.** "감도 높게" means a deliberate, specific look; it fails on the generated defaults: Inter on everything, a gradient (purple or blue-violet above all) or a glow, every block centered, one radius on everything, a card grid for every layout, emoji as icons, an icon in a small colored box where a real visual belongs, a colored stripe on a left edge, italic accent words, sparkle icons. Name the default you're avoiding instead of "make it less AI-like", which only swaps one default for another. An AI feature is shown by what it does for the user (its pick, its learned order), lightly, not by an "AI" badge.
11. **Store art and marketing images show the actual users' world.** Use real-looking subjects the target users would photograph themselves (for a photo app: travel and pet photos), never generic sci-fi or stock filler.

## Design options

The user decides on things they can see and tap, not on descriptions. When a design question has more than one answer, offer `/gbase:mockup` (explicit only, so suggest it; don't call it) rather than describing them in a reply, and put options in the app itself only when the user asks. A large redesign waits for the pick when a design tool is connected (`gbase:design`, step 3).

## Before calling a screen done

Look at it, don't reason about it: screenshots on the smallest and a large supported device, light and dark, empty and very long content, keyboard open where there's input. Read every visible line of copy against rule 1 and every element against rule 3 and screen.md, then take more away, within what the request covers, before showing it.

## New feedback

When the user gives design feedback that would apply beyond the current screen, report it in the same turn, one line at column 0: `교훈: design-taste — <date "user's words">: <rule>`. A `work` run reviews it and adds it here, replacing the rule it contradicts instead of adding a second one. Don't edit this plugin's source from the task you're on.
