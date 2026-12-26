# Settling the look

Read when a project has no look to follow, or the request replaces it. Sources: [sources.md](sources.md).

## Where it comes from

Start from the subject, not from a style name. List what belongs to this product and to no competitor: what it produces, the objects and materials around it, the words its users say, where and in what light they use it. Take one thing from that list as the idea and write it as a sentence: "예약표가 화면의 뼈대가 된다". When a competitor's name fits the sentence as well, look again.

Then place it by what the visitor came to do:

- **Doing a task** (app screens, settings, dashboards): familiar structure and controls. The idea shows in type, color, density, and one signature element that only this product has. Color goes to data, state, and the one main action.
- **Deciding** (landing, pricing): the idea may shape the whole page.
- **Reading** (docs, help): type size, line height, and rhythm come first; the text fills the page container.

## What to decide

| | Decide | Avoid |
|---|---|---|
| Idea | one sentence, plus what it rules out | "깔끔하고 모던하게": it excludes nothing |
| Color | a ground, a surface, two or three inks, one accent, and success, warning, and danger as roles; light, dark, or both from where it is used (an existing app keeps its default unless the user asked to change it) | the category's usual color, a gradient, a tinted grey that reads as dirty, pure black under long text |
| Type | one family, or two with separate jobs; a face that covers the product's language, so Korean UI gets one drawn for 한글 | a Latin face that lets 한글 fall back to the system font |
| Space | a 4-based scale, a density, one radius rule by element size | the same padding and radius on everything |
| Motion | calm or lively, one duration set, one easing | deciding it per component |

Contrast is part of choosing a color: 4.5:1 for text, 3:1 for large text, icons, and control edges, in both themes.

Before writing it down, ask what a generated screen for this category would look like. If yours is that screen, change the idea, not the accent color. In an app this is about the look: an unfamiliar structure for a familiar task is not a better idea.

## Write it down

`DESIGN.md` at the project root, one page, so the next screen needs no new decision:

1. The idea, and three to five rules that follow from it, each with something it forbids
2. Color roles, type roles, spacing, radius, and motion, by token name
3. What not to do, starting with the mistake most likely in this codebase

Values live in the token file the stack already uses (CSS custom properties, a theme file, Tailwind theme). With none, make one. When the task allows a single file only, the tokens at its top are the record and `DESIGN.md` is left out. `DESIGN.md` names tokens and says what they are for; it doesn't repeat the values. A redesign of the whole app's look replaces the old entries instead of adding a second set.
