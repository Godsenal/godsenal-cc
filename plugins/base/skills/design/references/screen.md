# Screen rules

Read before an edit that adds, removes, moves, restyles, or rewords something on a screen, and when checking one. A rule the project wrote down (`DESIGN.md`, a design system) wins where it differs. Sources: [sources.md](sources.md).

**On a screen that already exists**, go through these sections for what the request covers (the one spot and its siblings for a small edit, the whole screen for a cleanup, an improvement, a redesign, or a check), fix each break there, then take more away within the same scope. In a check, propose what would come off the screen instead of removing it. Report what you removed, and name a break you saw elsewhere instead of fixing it.

## Words

- Text the user can act without comes out, sublabels first. A side explanation that still helps goes in a tooltip that opens on hover and keyboard focus, and by tapping a small info button on touch. What the user must know before acting (a cost, something that can't be undone) stays in view.
- Say it in the customer's words, and call one thing by one name on every screen. Table names, internal states, and technical terms stay in the code, unless the term is part of what the product sells.
- A fact appears once per page.
- An input has one label, and a format or limit is part of it ("비밀번호 (8자 이상)"). A second line under the field is for an error only.
- Copy is plain and literal: no slogan, no playful heading, no "A가 아니라 B" contrast.
- A button says what it does ("초대 보내기", not "확인").
- No small label above a heading, no 01/02/03, no all caps.
- Two facts are set apart by layout (a column, a new line, a gap), never by a dot, a bar, or a slash between them. No ornamental characters (`§`, `¶`) in headings and lists.
- No invented claim about the product (a number, a customer count, a speed), not even as a placeholder. Show real data or the product's own interface; sample rows inside a mockup or a picture of that interface are fine when they look real and add up.

## Less

- As few elements as the task allows. When the page feels busy, something goes.
- Counts, timestamps, summary-number cards, and share bars go, unless the user acts on them or asked to see them.
- Borders are the last tool for grouping, after space and a quiet fill, and one never sits inside another. No colored bar down the left edge of anything.
- A badge marks an exception the user must notice. The normal state and plain attributes are text or nothing.
- Color carries meaning (a state, data, the main action). Rank comes from size and weight first.
- No gradient, glow, pulsing dot, or icon that is only decoration. No sparkle icon anywhere: use one that shows what the thing does. Icons come from one set, and an emoji is never an icon.
- A section that doesn't apply to this user is hidden. An empty one stays when the user can fill it, with the button that does, or when it is worth having as a nudge toward a feature or an upsell. It says what they will get from it.

## Upsell and promotion

A plan upgrade, a cross-sell, or a promotion is exempt from three limits: it may use color for attention (still no gradient or glow), repeat its button, as a long landing page does with its main one, and show something before it can be used. A locked feature stays visible. This covers the ones the product has or the user asked for; it is no reason to add one.

## Layout

- Things that belong together sit close, and the wider gaps between groups give the page its pauses. A control sits beside what it changes.
- One element dominates each view and anchors it, so a simple page isn't a bland one.
- The main content shows without scrolling on a 14-inch laptop (about 1512×860 inside the browser), and the narrow width still works.
- Use the project's page container; with none, set one (about 1200px on the web) and use it on every page. Inside it, content takes the full width before anything wraps or truncates, and text gets no maximum width of its own. Only a short form or a card standing alone may be narrower.
- Padding belongs to the parent, not to each child. One alignment per section, edges that meet exactly, and controls side by side at the same size.
- A list or panel that scrolls inside the page hides or styles the system scrollbar.
- Nothing shifts: loading, hover, and selected states have their space reserved, and selecting never changes the font weight.

## Behavior

- The whole row is the target, and something shows that before the pointer arrives (a chevron, a link color).
- What the user came to find out comes first, as one line or one chart and not a row of number cards; detail follows. A long list starts short with "더 보기"; a photo picker or a feed, opened in order to scroll, is virtualized instead.
- Loading is one skeleton in the shape of the final layout, never one after another, and an empty state never flashes before the data.
- One filled primary button per view.
- A modal never opens another modal: use a step inside it, a page, or an inline edit. Where that changes a flow the request doesn't cover, propose it.
- On the web, tabs and filters live in the URL, so a view can be shared and survives a refresh.

## Consistency

- Use the component that exists, and make the same change on every sibling page that shows it. A worker given one unit names those pages in its report instead.
- A brand, a dependency, or an integration worth showing appears as its logo where one is available, with its name as the accessible label.
- Monospace is for text a machine reads literally: code, commands, IDs. Menu and select options use the body font.

## Charts

Lines run straight from point to point, with no smoothing. Marks are square: square points, square bar ends, square legend keys. A point with no neighbour to connect to is always drawn, or its value disappears.

## Taking UI out

Remove what only it used as well: handlers, state, queries, styles, strings, flags, and routes nothing reaches any more.
