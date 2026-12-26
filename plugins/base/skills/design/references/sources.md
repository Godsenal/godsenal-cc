# Sources

The guidance in this folder is written in gbase's own words after reading the projects below (the first three on 2026-12-21, the fourth on 2026-12-22, the last on 2026-12-26). No sentence, code, table, or data file was copied from them; common values (contrast ratios, touch target sizes, usual durations) appear in several and in the platform guidelines. Where a standard conflicted with `gbase:design-taste`, it was left out (for example a minimum count of moving elements per page). `deslop-ui` is the exception: the owner took all of it, so the older line gave way.

| Project | License | What it informed |
|---|---|---|
| [impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus, 4.8.0 | Apache-2.0 | sizing the work by what the visitor came to do, the generated defaults to refuse, grouping by proximity, checking the rendered result |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) by Leonxlnx, v2 | MIT | taking the idea from the subject, the competitor test, a landing page as claims with proof, few sizes far apart |
| [skills](https://github.com/emilkowalski/skills) by Emil Kowalski, `emil-design-eng` | MIT | motion by frequency of use, durations by element, origin and interruption, press feedback |
| [unslop-anything](https://github.com/erkamyaman/unslop-anything) by Erkam Yaman, commit `21f37a3` | MIT | the look step: large text and zoom, covered controls, a failed load that looks empty, one batch of captures and one confirming look; settings-shaped content in inset groups. Left out: fewer containers as a goal and a list over cards by default (the owner's picks below went the other way), its scores, commands, and scripts |
| [skills](https://github.com/gwevans/skills) by gwevans, `skills/deslop-ui`, commit `bccaa78` | none: the repository has no license file, so all rights stay with its author | every rule of [screen.md](screen.md), text at the container's width, the flat bans in `landing.md`, three options before a large redesign, a connected design-research tool first in `gbase:design-refs`. Nothing left out |

Copying a passage, code, or data from one of these later changes what is owed: add its copyright and license text beside this file (Apache-2.0 also asks for its NOTICE, if it has one, and a statement of what was changed) and say here which part it covers. `deslop-ui` gives no permission to copy at all: keep it in our own words.

## The owner's picks

On 2026-12-22 the owner compared pairs of screens without knowing which came from where, one run each. Of two settings screens they took the one with rows in white inset groups over the one with hairlines only. Of two weekly running stats they took bars and a line along time over a newest-first list of numbers with a bar under each. A landing page pair was a tie. The two app screens they passed over were made with this skill as it was in 1.84.0, so the grouping bullet in `type-and-space.md` was rewritten and the app-screen paragraph in `SKILL.md` added. They gave no reasons, so neither is a rule of `gbase:design-taste`: a later pick on another kind of screen may go the other way. The fewest-borders rule of 2026-12-26 doesn't undo the first pick: those groups are set off by their fill.
