"""Draw the images shown in the README. Each one explains the skill and is itself drawn with the skill.

    python3 examples/gen_examples.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "plugins", "svg-infographic", "skills", "svg-infographic", "scripts"))
from svgparts import Slide, C, tint  # noqa: E402


def done(s, name):
    print(s.render(os.path.join(HERE, f"{name}.png")))


def cover(filename, *, headline, subtitle, description, font, headline_size, notes_title, notes,
          decision_label, decision, detail, steps, prompt, formats):
    s = Slide(headline, description, width=1120, height=680)
    s.text(42, 46, "svg-infographic", 22, C.PRIMARY, 600)
    s.text(1078, 46, "Codex   /   Claude Code", 16, C.SUB, 500, "end")
    s.line(42, 70, 1078, 70)
    s.raw(f'<g font-family="{font}">')
    s.text(40, 145, headline, headline_size, C.TEXT, max_width=1048)
    s.raw("</g>")
    s.text(42, 187, subtitle, 18, C.SUB, max_width=1048)

    s.titled(42, 282, "document", notes_title, 18)
    for i, line in enumerate(notes):
        s.text(42, 327 + 31 * i, line, 18, C.SUB, max_width=345)

    s.card(428, 241, 650, 342, border=C.LINE)
    s.text(464, 284, decision_label, 15, C.PRIMARY, 600)
    s.text(464, 342, decision, 32, C.TEXT, 500, max_width=578)
    s.text(464, 380, detail, 21, C.SUB, max_width=578)

    # The solid line shows the agreed plan. Customer rollout is still open.
    s.line(534, 462, 753, 462, C.PRIMARY, 3)
    s.raw(f'<path d="M753 462H972" fill="none" stroke="{C.ARROW}" stroke-width="3" stroke-dasharray="6 7"/>')
    for x, icon, (title, sub) in zip((534, 753, 972), ("users", "document", "flag"), steps):
        color, fill = (C.SUB, C.BG) if icon == "flag" else (C.PRIMARY, C.PRIMARY_BG)
        s.raw(f'<circle cx="{x}" cy="462" r="26" fill="{fill}" stroke="{color}" stroke-width="2"/>')
        s.icon(icon, x - 12, 450, 24, color)
        s.text(x, 520, title, 20, C.TEXT, 600, "middle")
        s.text(x, 550, sub, 15, C.SUB, 400, "middle")

    s.line(42, 617, 1078, 617)
    s.text(42, 653, prompt, 19, C.TEXT, 500)
    s.text(1078, 653, formats, 17, C.SUB, 500, "end")
    s.render(os.path.join(HERE, filename))
    if s.warnings or s.issues:
        raise SystemExit(1)


cover(
    "intro.png", headline="Got a long read? Turn it into a diagram.",
    subtitle="Give your agent an article, a spec, or a page of notes. See how the main ideas fit together.",
    description="The team will run an internal pilot and review feedback before deciding whether to invite customers.",
    font="Georgia, Times New Roman, serif", headline_size=48, notes_title="Meeting notes",
    notes=["We discussed opening the pilot", "to all customers at once. Support",
           "wanted to see what questions", "came up first, so we agreed to",
           "start with our own team. After", "the trial, we’ll review the feedback",
           "and decide whether to invite", "customers to join."],
    decision_label="THE NOTES IN ONE DIAGRAM", decision="Pilot internally first.",
    detail="Customer rollout depends on the feedback.",
    steps=[("Internal pilot", "Try it with the team"), ("Review feedback", "Read trial responses"),
           ("Expand?", "Decide after review")],
    prompt="Try svg-infographic with your next long read.", formats="You get an editable SVG and a PNG to share.",
)

cover(
    "intro-ja.png", headline="その長い文章、一枚の図にしませんか。",
    subtitle="記事も、設計書も、議事録も。要点と、そのつながりがひと目でわかります。",
    description="まずは社内で試す。顧客にも案内するかどうかは、試用した社員の声を聞いてから判断する。",
    font="Hiragino Mincho ProN, Yu Mincho, Noto Serif CJK JP, serif", headline_size=48, notes_title="会議メモ",
    notes=["新機能を最初から全顧客に案内する案も", "出た。サポート担当からは、どんな",
           "問い合わせが来るか、先に把握したい", "との意見があった。",
           "そこで、まずは社内で試すことにした。", "顧客にも案内するかは、使った社員の",
           "声を聞いてから決める。"],
    decision_label="この議事録を図にすると", decision="まずは社内で試す",
    detail="顧客への案内は、試用した社員の声を聞いてから決める。",
    steps=[("社内で試用", "社員が新機能を使う"), ("感想を集める", "疑問や使いにくい点を確認"),
           ("顧客にも案内する？", "試用後に判断")],
    prompt="読みたい文章を貼って、「図にして」と頼むだけ。", formats="編集できる SVG と共有用の PNG が生成されます。",
)


# ---- Gallery 1: the check loop as a sequence diagram ----
s = Slide("The check loop", "Order of messages between you, the assistant, the parts library, and the browser")
s.header("The assistant fixes layout issues found by the browser", "Sequence diagram")
_, bottom = s.sequence(70, [
    ("you", "You", None, None, "user"),
    ("assistant", "Codex / Claude Code", None, C.PRIMARY, "ai"),
    ("parts", "svgparts", "parts library", None, "container"),
    ("browser", "Browser", "headless", None, "laptop"),
], [
    ("you", "assistant", "Diagram this design doc", None),
    ("assistant", "parts", "Write the figure with parts", None),
    ("parts", "browser", "Render the PNG and run check()", None),
    ("browser", "assistant", "Overflow in one card", C.ORANGE),
    ("assistant", "parts", "Shorten the text and render again", None),
    ("browser", "assistant", "No problems found", C.GREEN),
    ("assistant", "you", "SVG, PNG, and what was left out", C.GREEN),
], step=36)
s.bullets(s.M, bottom + 36, s.W - 2 * s.M, [
    "render() runs check() automatically, so every figure is measured before it is shown",
    "Spacing and balance are still judged by eye in the PNG",
], step=26)
done(s, "gallery-1-sequence")


# ---- Gallery 2: before and after the skill ----
s = Slide("Before and after the skill", "The same figure rules, with and without the skill")
s.header("Every figure follows the same rules", "Before and after")
y = s.before_after(70, [
    "Heading names the topic",
    ("Metaphors such as \"fight the fire\"", True),
    ("Text runs past the edge of a card", True),
    ("Colors picked anew for each figure", True),
], [
    "Heading states the conclusion",
    ("Literal words: \"respond to the outage\"", True),
    ("Overflow is measured and fixed", True),
    ("Orange is a problem, green is done", True),
], titles=("Without the skill", "With the skill"), icons=("warning", "check"))
s.section(y + 40, "The same text, written both ways")
hw = (s.W - 2 * s.M - 64) / 2
for row, (before_label, before_text, after_label, after_text) in enumerate([
    ("Topic", "Cause", "Conclusion", "Cause: bookings pushed CPU to 100%"),
    ("Metaphor", "We fought the fire all morning", "Literal", "We restored search by 9:20"),
]):
    ry = y + 56 + row * 90
    for x, label, text, color in [(s.M, before_label, before_text, None),
                                  (s.M + hw + 64, after_label, after_text, C.GREEN)]:
        s.card(x, ry, hw, 76, color or C.LINE, tint(color))
        s.text(x + s.PAD, ry + 26, label, 12, C.SUB, 500)
        s.text(x + s.PAD, ry + 56, text, 16, C.TEXT, 600, max_width=hw - 2 * s.PAD)
    s.connector(s.M + hw + 14, ry + 38, s.M + hw + 50, ry + 38)
done(s, "gallery-2-before-after")


# ---- Gallery 3: what check() finds ----
s = Slide("What check() finds", "Problems check() reports with the real fonts, and what is still checked by eye")
s.header("check() finds what an estimate of text width cannot", "Comparison")
s.table(s.M, 70, s.W - 2 * s.M, ["Problem", "What it means", "Typical fix"], [16, 230, 600], [
    ("Overflow", "Text is wider than the space given to it", "Shorten it or let it wrap"),
    ("Crosses a box edge", "Text starts inside a card and ends outside", "Move it or widen the card"),
    ("Overlapping text", "Two pieces of text share the same space", "Add spacing between rows"),
    ("Line or arrow on text", "A line crosses or touches a label", "Move the label beside the line"),
    ("Arrow enters a box", "An arrow runs into a card it does not point to", "Route it around the card"),
    ("Filled area over text", "A shaded area in a schematic covers a label", "Move the label off the area"),
    ("Outside the canvas", "Text is cut off at the edge of the slide", "Move it inside the margins"),
], row_h=34, row_icons=[("warning", C.ORANGE)] * 7, highlight={0: C.ORANGE})
s.dot(s.M + 4, 360, C.ORANGE)
s.text(s.M + 16, 364, "Overflow was the problem found most often while drawing the images in this README", 12, C.SUB,
       max_width=s.W - 2 * s.M - 16)
s.section(400, "What is still checked by eye")
s.rule_row(s.M, 418, s.W - 2 * s.M, "check() reports nothing", "Open the PNG and look at it",
           "No overflow, overlap, or arrow problems", "Spacing, balance, and whether the message is clear", C.GREEN,
           cond_icon="check", result_icon="search")
done(s, "gallery-3-check")


# ---- Gallery 4: the parts, as a tree ----
s = Slide("The parts library", "Parts of svgparts grouped by what they draw")
s.header("Every part belongs to one of four groups", "Hierarchy")
y = s.tree(64, ("svgparts", "Standard library only", [
    ("Text and cards", None, [], None, "document"),
    ("Flows and diagrams", None, [], C.PRIMARY, "workflow"),
    ("Time and ranges", None, [], None, "clock"),
    ("Rules and changes", None, [], None, "flag"),
], None, "container"), box_w=200)
gw, gxs = s.columns(4, 16)
for x, parts in zip(gxs, [
    ["header, section", "text, paragraph", "card, pill, status", "stat, stats", "table", "action_list"],
    ["flow, chain, node", "zone, connector", "decision, box, terminal", "swimlane", "sequence", "tree"],
    ["timeline", "roadmap", "sketch, scale, band", "range_bar", "ratio"],
    ["rule_row", "before_after", "steps", "bullets", "icon"],
]):
    s.card(x, y + 20, gw, 200)
    s.bullets(x + s.PAD, y + 52, gw - 2 * s.PAD, parts, 13, step=28)
s.text(s.M, y + 256, "Each part fixes its colors, sizes, and spacing, and warns when its text may not fit.", 13, C.SUB,
       max_width=s.W - 2 * s.M)
done(s, "gallery-4-parts")
