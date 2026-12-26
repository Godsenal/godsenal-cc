---
name: design
description: "Start here for UI design work, before any other design skill: runs only the steps its size needs (references, look, build, a check of the rendered screen). Use to design, redesign, or audit a screen or landing page ('화면 디자인해 줘', '랜딩 만들어 줘', '밋밋해, 개편해 줘', '디자인 점검해 줘'). Not for a spacing or copy tweak, a given design, logic, or API or system design."
---

# design

The guide for a piece of UI work: size it, run only the steps that size needs, and finish by looking at the rendered result. The steps live in other gbase skills and in `references/`.

## 출력 언어

사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 화면 안의 문구는 앱의 언어를 따른다. 세부: [output-language.md](../../references/output-language.md).

## Size it first

Say the size and the steps in one line before the first edit (`크기: 새 화면 → 조사, 방향, 만들기, 점검`).

| The request | Steps |
|---|---|
| **Tweak**: a gap, a label, one button, one state | 4 · 5, on that spot and the same spot on sibling pages |
| **Improve** an existing screen, its structure kept | 2 (follow what is there) · 4 · 5 |
| **New** screen, flow, or landing page, or a **full redesign** | 1 · 2 · 3 · 4 · 5 |
| **Check** ("점검해 줘", an audit) | 5, then 4 · 5 for what is broken, a break of a rule in [screen.md](references/screen.md) included; taking content or a function off the screen, and a change of taste, structure, or flow, is proposed, not made |
| **A design is given** (a Figma file, a picked mockup) | build to it, then 5 against it |

In doubt between two sizes, take the smaller one and name the larger as an offer. A small request that turns into a redesign is worse than one that stays small.

## Steps

1. **References.** `Skill(skill: "gbase:design-refs")`, once, before any layout. Skip it when the user gave references or a report is already in the session.
2. **Direction.** `DESIGN.md`, a token or theme file, or screens that already share a look decide it: read them and follow them. Only when none of these exists, or the request is to replace the whole app's look (a redesign of one screen keeps an existing `DESIGN.md` and tokens), read [direction.md](references/direction.md), settle the look, and write it to `DESIGN.md` and the token file before the first screen (when step 3 draws options, after the pick). Choose it yourself and say why in one line; don't stop to ask. In an app with `docs/HARNESS.md` whose design stage is still open, that decision belongs to `/gapp:design`: say so, and settle only what this screen needs, inside the screen: `DESIGN.md` or a token file written now would mark that stage done.
3. **Options.** For a large redesign (a whole app or site, or several screens) with a design tool connected to this session (an MCP that draws, such as Figma's), draw about three options there, in a new draft file of your own and never in an existing one, that differ in structure (for an app screen: grouping, order, and where the main action sits), show them with the link, and wait for the pick before any code, step 2's `DESIGN.md` and token file included; headless ([headless.md](../../references/headless.md)): draw nothing there, build the structure you recommend, and name the others in the `결정 필요:` line. Otherwise the mockup is only offered: for a new screen with more than one good answer, end the report with one line saying `/gbase:mockup <request>` shows options side by side. It runs only when the user types it, so don't call it, and don't wait for an answer.
4. **Build.** `Skill(skill: "gbase:design-taste")` before the first edit. Its rules win over every reference here; a design rule the project wrote down (`DESIGN.md`, a design system) wins over both.

   **An app screen you draw new or redesign** (a list, a detail, a form, settings, data) starts from the structure people already know for that kind of screen on that platform; the product shows in its content, type, and color, and a redesign shows in hierarchy, grouping, and emphasis. Its form follows what the user came to find out: how something changes is a chart along time, how much is left is an amount against its limit, which one to open is a list, one exact value is a number. A measure the user asked to see keeps that form when it barely moves, because "it held steady" is the answer. On a screen you only improve, a different form is proposed, not made; taking out what screen.md rules out is not a different form.

   Read [screen.md](references/screen.md) before the first edit, unless `gbase:design-taste` already had you read it. Read the others only when the work touches them:
   - text sizes, line breaks, spacing, or density → [type-and-space.md](references/type-and-space.md)
   - anything that moves, or a pressable control you style → [motion.md](references/motion.md)
   - a landing, marketing, or pricing page on the web → [landing.md](references/landing.md)
5. **Look.** Run the real screen, screenshot it, and open the image. Check what the change can affect, captured in one batch:
   - every section of [screen.md](references/screen.md) against the image, and against the code for what an image can't show (hover, the URL, a nested modal)
   - the smallest width, a 14-inch laptop with its main content above the fold, and a wide width, dark mode where the app has one, very long text, text at 200% zoom or the largest system size
   - every control: at least 44pt to touch, reached by Tab with a visible focus on the web, and never stuck under the on-screen keyboard, a fixed bar, or the home indicator (it scrolls clear, and focus doesn't land behind one)
   - contrast from the actual color values (4.5:1 for text, 3:1 for large text, icons, and control edges), not by eye
   - no data, and where the screen loads or sends something, the failure: a failed load says so and offers a retry instead of looking empty, and a failed send keeps what was typed and gives the reason beside the field or the button that sent it

   Fix what you find, take away what the screen can do without (for a check, propose it), and look once more; a third round is only for something still broken. Two things are reported instead of fixed: behavior an existing screen never had and screen.md doesn't ask for (a retry, kept input), and anything a design you were given shows (a value, an element, its wording): that design isn't trimmed to fit these rules. Report each as seen, fixed, or not checked. Use the browser or simulator the environment's rules name. When the screen can't be run, say it was not looked at and why; reading the code is not a look, so claim nothing about how it renders.

## Other design skills

One may be installed (`impeccable`, `design-taste-frontend`, `frontend-design`, `emil-design-eng`, a stack's own UI skill). The steps above are the process; don't start a second one. Load an outside skill when the user names it, or for a stack detail the files here don't cover, and drop what conflicts with `gbase:design-taste`.
