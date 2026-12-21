# Motion

Read when something moves or a pressable control is styled. Sources: [sources.md](sources.md).

## Whether

How often will the user see it? Something done all day, or from the keyboard, doesn't animate. An occasional sheet or toast moves briefly. A first run or a finished long task may have a moment of its own. Every motion has a job: show where something came from, confirm a press, or carry a change that would otherwise jump. "멋있어서" is no job on a screen seen daily.

## How

| What | Time |
|---|---|
| press, toggle, hover | 100–160ms |
| tooltip, menu, select | 150–220ms |
| sheet, dialog, drawer | 250–400ms |
| a landing page's one large move | up to about 800ms |

- Coming in or answering a touch: fast start, soft landing (`cubic-bezier(0.2, 0.9, 0.3, 1)` or near). Moving across the screen: ease in and out. A start that crawls feels like lag, so no plain `ease-in`. Constant speed only for progress.
- Leaving is quicker than arriving.
- Move `transform` and `opacity`. Animating size or position in the layout drops frames.
- Things grow from where they were triggered: a menu from its button, a dialog from the centre. Start near full size (about 0.95) with a fade, never from nothing.
- What the user can reverse midway (a drawer, a toggle, a drag) uses a transition or a spring, which picks up from where it is; a keyframe animation restarts. A flick closes a sheet by its speed, not only its distance.
- A list arrives with 30–60ms between items, for the first few only, and never blocks a tap.
- A press shows at once: a slight scale (about 0.97) or a darker fill. Hover effects go behind `@media (hover: hover)`, because a tap triggers them on a phone.
- Content is visible without the animation. If a script fails, nothing stays hidden.
- `prefers-reduced-motion` keeps the fade and drops the travel.

One authored moment beats the same fade-up on every section. Watch it once at a quarter of the speed before calling it done.
