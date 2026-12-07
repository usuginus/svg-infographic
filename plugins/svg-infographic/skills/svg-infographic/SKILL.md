---
name: svg-infographic
description: Draws business infographics (process flows, comparison tables, hierarchies, roadmaps, incident reviews, pull request walkthroughs) as a single slide-ready SVG, then converts it to PNG and checks how it looks before handing it over. Use it whenever the user asks to "make an infographic", "diagram this", "draw a flow chart", "turn this into a figure for a slide", "make it an image", or pastes a prompt that specifies SVG code, even if the skill is not named. Not for charts of numeric data (bar, line, etc.).
---

# SVG infographics

Organize text or business requirements into a single SVG that can be pasted straight into PowerPoint or a browser.
Renderers draw SVG differently, so **a figure is not done until it has been converted to PNG and checked by eye**.

## Steps

1. **Decide the message**: Identify the reader and the question the figure should answer. Write the source’s answer in one sentence to guide the diagram. Choose the visible heading using the language and slide context below.
2. **Pick the elements**: Choose the facts, steps, or comparison axes that support the conclusion. Put at most 3–5 items in one row. If there are more, ask the user whether to group them or split the figure.
3. **Decide the layout**: Choose the arrangement that fits the content. Do not force it into a fixed template. "Figure types and sizes" below is only a guide.
4. **Write the SVG**: Write a generator script in a temporary working directory using the parts library `scripts/svgparts.py` (see "Parts library"). Draw directly only what the library cannot, following the same color and weight rules.
5. **Convert to PNG and check**: `Slide.render()` saves the SVG, uses a Chrome-family browser in headless mode to produce a PNG at 2× resolution, and then runs `check()`. `check()` opens the SVG in the browser and measures it with the real fonts. Fix every problem it prints (`CHECK ...`) and every `WARN ...` line, then render again. For an SVG written without the library, run `python3 scripts/svgparts.py render in.svg out.png` and `python3 scripts/svgparts.py check in.svg`.
   - `check()` reports text wider than its `max_width`, text outside the canvas or across the edge of a card or box, overlapping text, lines or arrows that cross or touch text, arrows that enter a box, and filled areas over text
   - Open the PNG at its intended display width, such as the width of a README column. Check that the main message catches the eye first, labels stay with their arrows or nodes, and glyphs, lines, and shadows render correctly. For multilingual output, inspect each version at that width. Revise and render again if reading requires zooming or guessing which label belongs where.
   - Set `SVGPARTS_CHROME_ARGS` to add browser flags (for example `--no-sandbox` where the sandbox is unavailable, such as CI)
   - The browser is searched for in this order: Google Chrome, Chromium, Microsoft Edge. If none is found, ask the user to set the environment variable `SVGPARTS_CHROME` to the browser's executable
   - Do not use macOS `sips` or `qlmanage` for conversion. `sips` renders only two weights (≤500 as regular, ≥600 as heavy) and shifts `text-anchor="middle"` text to the right. `qlmanage` crops to a square. Use `sips` only when no browser is available at all, and tell the user that weights and centering will be wrong
6. **Hand it over**: Make the PNG visible to the user (display it if the environment can show images) and give the absolute paths of the SVG and PNG. Say what was included and what was left out. If the user asks for the code, also output the full SVG in an ```xml block.

## Parts library (scripts/svgparts.py)

Colors, font sizes, weights, and spacing are fixed inside the parts. Draw cards, arrows, badges, and so on with these parts so that every figure looks the same. To change the look, change the library.

Replace `<skill directory>` with the directory shown when the skill is loaded ("Base directory for this skill").

```python
import sys
sys.path.insert(0, "<skill directory>/scripts")
from svgparts import Slide, C

s = Slide("Figure title", "One sentence describing the figure (used as aria-label)")
s.header("Only the API writes orders", "Note at top right (ticket number, etc.)")
s.stats(60, [("Downtime", "About 15 min", C.ORANGE), ("Affected bookings", "120", C.TEXT)])
s.section(152, "Row heading")
s.flow(166, [("Heading", ["Description line 1", "Description line 2"], None), ("Result", ["…"], C.ORANGE)])
s.render("/path/out.png")   # also writes /path/out.svg and runs check()
```

| Part | Use |
|---|---|
| `header(title, meta)` | Slide heading and the note at top right |
| `section(y, title)` | Row heading |
| `stat` / `stats` | Label and value pair (`stats` lays them out in one row) |
| `flow(y, items)` | Boxes in a row joined by arrows. An accent color sets the border and heading color |
| `card` / `pill` / `status` / `bullets` | Card, number or category badge, status indicator, bullet list. Combine them to build custom cards |
| `checklist(x, y, w, items)` | Show completion criteria with checked or empty boxes. Pass (label, completed boolean) pairs. |
| `glossary(x, y, w, items)` | Explain terms in a narrow column. Pass (term, definition) pairs. Both this part and checklist wrap their text and return the bottom y. |
| `legend(x, y, w, items)` | Color key for a diagram. Pass (label, color) pairs; entries wrap within the available width. |
| `callout(x, y, w, title, body, color=, icon=)` | Annotation for an exception or qualification. Its height follows the text. Both parts return the bottom y. |
| `table(x, y, w, headers, col_x, rows, highlight, row_icons)` | Table with a shaded header row. Rows in `highlight` get a light blue background; pass `{row: color}` to use the light background of another accent color. `row_icons` puts an 18px icon before the first cell of each row |
| `steps(x, y, items)` | Numbered steps stacked vertically |
| `arrow` / `arrow_down` / `line` / `dot` / `numbered` | Lines and marks |
| `columns(n, gap)` | Width and x positions that split the area inside the side margins into n columns |
| `text(..., max_width=)` | Text. With `max_width`, warns about possible overflow and `check()` measures it |
| `paragraph(x, y, w, text, max_lines=)` | Text wrapped to width `w`. Returns the baseline of the last line |
| `wrap(text, max_width, size)` | Splits text into lines that fit. English breaks at spaces; Japanese breaks after punctuation or particles and follows line-start rules |
| `icon(name, x, y, size, color)` | Line icon (see the list below) |
| `titled(x, y, icon, title)` | Card heading with an icon |
| `stat(..., icon=)` | Puts an icon on the right of a value card |
| `check(svg_path)` | Measures the SVG in the browser and returns layout problems (`render()` runs it automatically) |
| `ratio(x, y, w, label, value, color, part_label, fraction)` | Card showing a total and the share of a part as one bar |
| `node(x, y, w, h, icon, title, sub, accent)` | Diagram element (person, system, data, etc.). Icon, name, and description, centered |
| `chain(y, items)` | Nodes in one row joined by arrows. Shows who or what something passes through |
| `connector(x1, y1, x2, y2, label=)` | Arrow in any direction. Use it to join nodes vertically or diagonally |
| `zone(x, y, w, h, label)` | Dashed frame marking an owner or environment. Put nodes inside (for example, the boundary between your own system and an external service) |
| `span(x1, x2, y, label, color)` | Bracket and label marking a range of elements in a row ("before the email is sent", "after it is sent", etc.) |
| `timeline(y, items)` | Events in time order at equal spacing. State in the row heading that spacing is not proportional to time |
| `decision` / `box` / `terminal` | Decision diagram parts: decision (light blue, rounded), process (rectangle), end (ACK, NACK, done, etc.; the color shows what the outcome means) |
| `elbow(pts)` / `edge_label(x, y, label)` | Arrow with right-angle bends, and a label such as "Yes" or "No" placed on an arrow (with a background fill so it does not sit on the line) |
| `sketch(x, y, w, h, xlabels, ylabel)` | Frame for a schematic. Draw with the returned `line` / `area` / `label` in 0–1 coordinates. Writes "Schematic (not actual values)" automatically |
| `scale(x, w, v0, v1)` / `band(x1, x2, y, h, color, label)` | A function that maps values to coordinates, and a band showing a time window or range. Use them to build a time-proportional axis |
| `range_bar(x, y, w, label, lo, hi, vmax, value)` | Horizontal bar from minimum to maximum |
| `sequence(y, actors, messages)` | Sequence diagram: a box and dashed lifeline per actor, and numbered messages in order. Returns the x of each actor and the y below the last message |
| `rule_row(x, y, w, cond, result, cond_sub, result_sub, color)` | One "if this, then that" row: condition card, labeled arrow, and result card in the accent color |
| `action_list(y, items)` | Rows of follow-up actions with a title, description, and status |
| `swimlane(y, lanes, steps, edges)` | Swimlane: one band per owner, boxes placed by lane and column, joined by right-angle arrows |
| `before_after(y, before, after)` | Before and after cards with an arrow between them. Lines given as `(text, True)` are colored as changed |
| `tree(y, root)` | Hierarchy such as an org chart. Leaves are spread evenly and each parent is centered over its children |
| `cycle(cx, cy, radius, stages, center, highlight=)` | Clockwise ring with 3–6 short stage labels. Name the recurring activity in the center. Optionally highlight one stage by its zero-based index. |
| `card_cycle(cx, cy, radius, stages, center, card_w=, highlight=)` | Rounded step cards around a thin clockwise arrow path. Cards grow to fit wrapped stage names. Increase the radius for wider cards or more stages. |
| `funnel(x, y, w, stages)` | Narrow a set of candidates in successive rounds. Band widths show sequence, independent of counts. |
| `milestones(x, y, w, items)` | Mark decisions on a vertical line. Supply (decision, criterion for proceeding) pairs. |
| `hub_spoke(cx, cy, radius, hub, spokes, card_w=)` | Place peers around one shared subject, with an undirected connection to each. |
| `kanban(x, y, w, columns)` | Group tasks by status. Supply (status, task list) pairs in workflow order. |
| `staircase(x, y, w, levels)` | Show cumulative capabilities. Give (level, capability) pairs from earliest to most advanced. |
| `matrix(x, y, w, columns, rows, label_w=)` | Cross two sets of categories. Give each row as (row heading, list of cells in column order). Each row grows to fit its text. |
| `layer_stack(x, y, w, layers, label_w=)` | Show layers of a system and their responsibilities. Pass (layer name, description) pairs from top to bottom. |
| `roadmap(y, periods, rows)` | Roadmap: equal period columns and one row per team, with bars placed in period units |

`box()` (and so `decision`, `terminal`, `swimlane`, and `tree`) wraps a title that does not fit to two lines. `box(..., icon=)` puts an icon left of the text. `sequence` actors and `tree` nodes take an icon as an optional fifth element, `rule_row` takes `cond_icon` / `result_icon`, and `before_after` takes `icons=(before, after)`.

Items passed to the parts can be plain tuples or named items, which are easier to read and let you leave out optional fields: `Stat`, `FlowStep`, `ChainNode`, `Event`, `Step`, `Actor`, `Message`, `Action`, `Lane`, `LaneStep`, `TreeNode`, `Bar`, and `RoadmapRow`. For example, `Actor("you", "You", icon="user")` is the same as `("you", "You", None, None, "user")`.

Descriptions in `flow`, `chain` / `node`, and `timeline` can be a list of lines or a single string. A string is wrapped to the width of the part, and more than two lines is reported as a warning.

Built-in icons by use:

- People, systems, and finance: `user` `users` `building` `server` `database` `laptop` `ai` `container` `wallet` `coin` `point`
- Status, documents, and workflows: `warning` `check` `clock` `lock` `key` `document` `bell` `flag` `shield` `search` `funnel` `queue` `workflow`
- Development and communication: `cloud` `browser` `phone` `terminal` `branch` `folder` `mail` `calendar` `globe` `book` `chart` `link`
- Operations and logistics: `clipboard` `tag` `chat` `megaphone` `upload` `download` `sync` `flask` `layers` `package` `receipt` `truck` `pin` `sliders`

Check their shapes with `python3 scripts/svgparts.py icons out.png`. To add a missing icon, add it to `ICONS` and check its shape in the catalog before using it (strokes only, inside 2–22 of a 24×24 grid).

## Basics of a readable slide

- **One message per slide.** For an English explainer, prefer a heading that states the takeaway. For Japanese briefing slides, default to a short role and a concrete subject joined by a full-width colon, such as 「概要：暗号技術の弱点と暗号資産への影響」 or 「比較：主要チェーンの耐量子暗号への移行計画」. Choose the role to match the page (概要, 背景, 仕組み, 比較, 今後の対応). Put the takeaway in the diagram or its lead sentence. Use 「〜について」 when it reads naturally; a specific noun phrase often suffices. Follow a supplied title or deck convention.
- **Show the reading order with the layout.** Assume left to right, top to bottom. Place overview before detail, cause before effect.
- **Set a clear visual hierarchy.** Give the main message the most emphasis. Keep headings inside examples smaller or lighter, and style elements of equal importance alike.
- **Align.** Align left edges, top edges, and spacing. Cards in the same row have the same width and height. Laying them out with `columns()` aligns them automatically.
- **Use whitespace to show what belongs together.** Keep a label close to its node and leave a larger gap before the next group. Reserve space around the title, inside cards, and between sections. If a row feels crowded, trim repeated wording or reflow it before reducing type or padding. When the format allows it, give the canvas more height.
- **Give each color one meaning.** Orange is a problem, green is done or reached, blue is numbering and new items. Do not add other colors. Do not color things without a reason. An element drawn with an accent color also gets that color's light background (`tint()`), so the emphasis reads at a glance without adding colors.
- **Use fewer words.** At most two lines of description per item. Write facts as short phrases, not sentences. Give numbers their units.
- **Do not add decoration.** No gradients or heavy shadows. Use icons and diagrams only when the rules in the next section call for them.
- **Use the source's terms.** Do not call the same thing by different names within a figure.

## When to use icons and diagrams

**Put one main diagram on each slide that shows the conclusion. Text cards support it.** If content you were about to write as bullets matches one of the following, draw it.

- **When to use a diagram**
  - Something passes between people, systems, or data, or goes through them in order → `chain` / `node` / `connector`; boundaries of owners or environments → `zone`
  - The order of requests and responses between several systems is the point (who calls whom, and when) → `sequence`. Use `chain` when each step goes one way to the next
  - Rules of the form "if this, then do that" → one `rule_row` per rule. Use the decision diagram when the conditions depend on each other
  - Follow-up actions or a to-do list with status (incident reviews, release checklists) → `action_list`
  - A procedure whose destination depends on a condition ("ACK if out of scope", "NACK on failure", etc.) → decision diagram (`decision` / `box` / `terminal` / `elbow` / `edge_label`). Do not write a procedure with several exits as bullets
  - Behavior changes by category (error categories, etc.) → arrows from category to behavior to result. Draw retries as a loop with `elbow`
  - The point is how a quantity changes over time, or the gap to a limit (backlog, capacity versus load, etc.) → schematic (`sketch`). State in the figure that it is not real data
  - The point is how times or time windows overlap → time-proportional axis (`scale` / `band`). Use the equally spaced `timeline` only to show the order of events
  - The point is the size of a range (response time 120–300 ms, etc.) → `range_bar`. Make charts that compare values precisely with a charting library or skill
  - The point is a share of a whole → `ratio`
  - Boundaries of a range ("before the email is sent" and "after it is sent", etc.) → `span`
  - Differences before and after a change → `before_after`, coloring only the lines that changed
  - Who does each step of a process is the point (hand-offs between people, teams, or systems) → `swimlane`
  - The last stage feeds the next iteration → `cycle`. Start at the top and describe what returns to the first stage. Put detailed explanations beside the ring. Choose `card_cycle` when the stage names need individual cards or a second line.
  - Successive rounds narrow the choices → `funnel`. Each decision needs an explicit exit criterion → `milestones`.
  - Several peers relate to one subject → `hub_spoke`. Tasks are grouped by status → `kanban`. Each level builds on the previous one → `staircase`.
  - The reader needs to look up the intersection of two categories, such as a support policy by channel and severity → `matrix`
  - A system has ordered layers, each with a distinct responsibility → `layer_stack`. Place the user-facing layer first when explaining a system from the outside in
  - Reporting lines or ownership (org chart, system components by team) → `tree`
  - Plans over quarters or months by team → `roadmap`. Do not put "today" markers or progress percentages on it; they change over time
  - Use rows of text boxes (`flow`) for procedures without branches and for chains of causes
- For colors shared across a diagram, place a `legend` near the first use. For a caveat that qualifies the diagram, put a `callout` beside or below it.
- **How to draw arrows**
  - Arrows are at least 28px long (`elbow` and `connector` warn when they are shorter). Short arrows squash the head and hide the direction. When placing nodes side by side, leave at least 40px between them
  - When a label or icon sits above or below an arrow, make the gap at least the label width plus 20px. Use circled numbers only when they do not clash with another numbering in the same figure
  - Do not put labels such as "Yes" or "No" on top of the line. Put them to the right of a vertical arrow and above a horizontal arrow
  - In decision diagrams, decide the spacing between elements first, then place the elements. Make elements shorter if needed to keep arrows long enough
- **Do not include numbers that change over time**: customer counts, order counts, percentages, current settings (rps, etc.), and durations differ depending on when the figure is viewed. Specified values (expiry periods, retention periods, etc.) are fine. When showing a measured value as the basis for a decision, write in the figure when it was measured and that it will change
- **What to keep as text**: lists of conditions or notes ("what counts as an incident", etc.). A diagram adds no information
- **When to add icons**
  - Only on elements where telling the kind apart speeds up understanding (people, systems, money, status, time). Not on every card
  - At most one icon per element
  - In the same figure, use the same icon for the same thing, and never the same icon for different things
  - Use the secondary text color (`C.SUB`). Only elements you want to emphasize use their accent color (orange or green)
  - Size 22–24px (18px in table rows). Icons must not stand out more than the text
  - A column of identical icons is fine when every row is the same kind of thing (for example, an orange warning icon on each problem in a list of problems). It shows the kind at a glance; do not vary icons only for variety
- **What not to use**
  - Photos, illustrations, or images from image-generation AI. They do not match in style and their text cannot be edited
  - External icon sets. If you use one, check its license and get the user's permission before downloading any file

## Wording

- Write for the intended reader in the requested language. Choose the terms, verbs, and sentence order a native technical writer in that field would use. For multilingual figures, draft each version from the same source facts and allow labels and line breaks to differ.
- Paraphrase for brevity. Check the finished heading, labels, and arrows against the source: who acts, under what conditions, and with what outcome? Preserve negation, uncertainty, and any numbers or units that affect the conclusion. An arrow to a proposed step can imply approval even when its label is accurate.
- For example, “After the staff trial, we’ll decide whether to invite customers” can become “Decide whether to invite customers” or 「顧客にも案内するか判断」 on the step after the trial. 「顧客に案内」 would turn an open decision into a commitment.
- Use literal language. If the source says “turbocharge processing,” write “speed up processing.” Give a measured improvement only when the source supplies it.
- Apply the same wording rules to the message that accompanies the figure.

## Figure types and sizes

| Type | Examples | Size |
|---|---|---|
| Process flow | Horizontal steps, branches, swimlanes | 960×240–320 |
| Roadmap | Quarterly timeline, milestones by phase | 960×240–320 |
| Comparison table | Feature comparison, pricing plans, pros and cons | 960×540 |
| Hierarchy, pyramid | Org chart, strategy layers, DIKW | 960×540 |
| Explainer slide | Incident review, pull request changes, overview of an initiative | 960×540 |

- Use 960×540 (16:9) as the default for a figure that fills one slide. At 800 wide, the slide has empty space on both sides and the same font size looks cramped.
- Use about 24px outer margin and 20px card padding (16px for five boxes in a row).
- Always set a `viewBox` equal to `width` / `height` (the library does this automatically).

## Colors

| Role | Color | Library |
|---|---|---|
| Primary (number badges, new items) | `#2563EB` | `C.PRIMARY` |
| Accent: problems, points of attention | `#F97316` | `C.ORANGE` |
| Accent: done, reached | `#10B981` | `C.GREEN` |
| Background | `#F8FAFC` | `C.BG` |
| Card | `#FFFFFF`, border `#E2E8F0` | `C.CARD` / `C.LINE` |
| Primary text | `#1E293B` | `C.TEXT` |
| Secondary text | `#64748B` | `C.SUB` |
| Arrows, connectors | `#94A3B8` | `C.ARROW` |

If the user specifies colors, pass them as a theme: `Slide(..., theme={"PRIMARY": "#7C3AED"})`. The keys are the role names in `C` (`PRIMARY`, `ORANGE`, `GREEN`, `TEXT`, and so on). Light backgrounds (`PRIMARY_BG`, `ORANGE_BG`, `GREEN_BG`) and `ORANGE_LINE` are derived from their main color unless given. Colors are swapped when the SVG is saved, so every part follows the theme. Keep the meaning of each role: whatever color replaces orange still marks problems.

## Text

- Font: `'Hiragino Sans', 'Yu Gothic UI', 'Noto Sans JP', 'Noto Sans CJK JP', system-ui, sans-serif`. With `system-ui` alone, Japanese text falls back to inconsistent fonts on Windows.
- Sizes: heading 20px, row heading 15px, card heading 14–15px, values 16px, descriptions 12–13px. **Never go below 12px** (it becomes unreadable when the slide is scaled down or projected).
- Weights: **never use 700**. At 700, CJK text is heavy and the whole figure looks dark.
  - 600: headings, row headings, card headings, and badges only
  - 500: values and secondary labels
  - 400: descriptions
  - Emphasize with color rather than weight. When many elements are bold, it is no longer clear what matters.
- **SVG does not wrap text.** Use `paragraph()`, a string description, or `wrap()`, or decide line breaks yourself and call `text()` once per line.
  - `text_width()` estimates width from a table of ASCII widths measured with Hiragino Sans, and counts a full-width (CJK) character as font-size px. Other fonts differ, so trust `check()` over the estimate.
  - Do not break in the middle of a word. In Japanese, break after a particle or after "・".

## Rendering compatibility (things that differ between renderers)

- **Do not use `<marker>`.** sips did not draw the arrowheads. Draw the line and head of an arrow as one `<path>` (`arrow()`).
- Write colors and sizes directly as element attributes. CSS classes in `<style>` do not work in some renderers, such as PowerPoint.
- Shadows (`feDropShadow`) render in Chrome and sips but are ignored by some renderers. Cards also get a border so they stay distinct without the shadow (`card()`).
- Do not use external images (`<image href>`), external fonts, or `<foreignObject>`. Draw icons with `<rect>`, `<circle>`, `<path>`, and `<polygon>`.
- Put a one-sentence description of the figure in `<title>` and `aria-label` (the arguments of `Slide()`).
