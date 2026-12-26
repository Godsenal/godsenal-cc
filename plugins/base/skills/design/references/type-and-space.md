# Type and space

Read when setting text sizes, line breaks, spacing, or density. The project's own tokens set the values. Sources: [sources.md](sources.md).

## Type

- **Few sizes, clearly apart.** Three to five roles carry a product. Two sizes a pixel or two apart read as a mistake: merge them, and separate roles by weight, ink, or space first.
- **Body** is 16px or more on the web and the platform's body size in an app; captions stop at 12–13px. Never lock out browser zoom or Dynamic Type.
- **Line length** follows the page container: text gets no maximum width of its own ([screen.md](screen.md), Layout). A long line is made readable by its line height: around 1.5 for text (1.6 suits Korean), more as the line grows, and 1.0–1.2 for large headings.
- **Tracking** tightens as Latin type grows, to about -0.04em at most. Korean takes less, about -0.02em, and none at text size.
- **Korean breaks between words:** `word-break: keep-all` with `overflow-wrap: anywhere` for long strings. Use `text-wrap: balance` on headings and look at each width; one leftover word on the last line means the copy changes.
- **Numbers that line up or change in place** use tabular figures, right-aligned in a table, unit in a quieter ink.
- Emphasis is weight or size, except on selection, where a weight change moves the text. One thing on a screen is loudest.

## Space

- **Distance says what belongs together.** The gap inside a group is clearly smaller than the gap between groups, about half or less. A heading sits closer to its own text than to what is above it.
- **Group the way that kind of content is usually grouped** on the platform and in this app. Settings, an account, and other screens that mix values, controls, and actions sit in filled or inset groups, set off by the fill and not by a border, so each group is seen before it is read. One long list of the same thing is plain rows with a hairline or a gap. Running text needs only space. A box around every one-line item, or a box inside a box, groups nothing.
- Rows of the same kind share a left edge, a height, and a baseline.
- **Density follows use:** a tool opened all day is tighter than a screen seen once.
- Touch targets are at least 44pt even when the mark is smaller, with 8px between neighbours.
- Squint at the screenshot: the main action, the content, and the groups should still be findable in that order. When they are not, change size or space before adding color.
- Edges and centres meet exactly. An icon beside text is centred on what is drawn, not on its box.

## What real content does

Write with the longest real string: a 40-character name, a translated label, a seven-digit number. Say where each text wraps, truncates, or scrolls. Truncation is for something the user can open; never for a price, a date, or an error.
