"""Draw the Japanese summary of https://zenn.dev/usuginu/articles/15e2b8fb4c2751."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "plugins/svg-infographic/skills/svg-infographic/scripts"))
from svgparts import C, Slide  # noqa: E402

s = Slide("長い文章を、ひと目でつかめる一枚に",
          "注文設計の説明文を例に、画面から API、データベースへの流れを示す。"
          "API だけが注文を書き込むことが、図から読み取れる。")
s.text(24, 52, "長い文章を、ひと目でつかめる一枚に", 34, C.TEXT, 600)
s.text(24, 87, "Codex や Claude Code に文章を渡して「図にして」と頼むだけ。", 18, C.SUB)

s.card(24, 121, 283, 197)
s.titled(42, 154, "document", "渡す文章", 16)
for i, line in enumerate(["利用者が画面で注文を確定すると、", "画面から API に注文内容が送られる。",
                          "注文データを保存する処理は API に", "まとめ、画面からは直接書き込まない。"]):
    s.text(42, 193 + i * 25, line, 13, C.TEXT, max_width=249)
s.connector(317, 218, 355, 218, C.PRIMARY)

s.card(365, 121, 571, 197, C.PRIMARY, C.PRIMARY_BG)
s.text(387, 153, "できあがる図", 15, C.PRIMARY, 600)
s.text(387, 193, "注文を書き込むのは API だけ", 24, C.TEXT, 600)
for x, w, icon, title in [(387, 107, "laptop", "注文画面"), (594, 89, "server", "API"),
                          (784, 129, "database", "注文 DB")]:
    s.box(x, 237, w, 48, title, icon=icon, size=15)
s.connector(500, 261, 588, 261, C.ARROW, "注文を送る")
s.connector(689, 261, 778, 261, C.PRIMARY, "書き込む")

s.section(363, "描いた後も、検査・修正・再利用ができる")
for x, icon, heading, lines in [
    (24, "search", "ブラウザで実測", ["実際のフォントで文字幅を測り、", "はみ出しや矢印との重なりを検出。"]),
    (334, "workflow", "問題があれば描き直す", ["AI が描画コードを修正して再検査。", "余白とバランスは PNG で確認。"]),
    (644, "document", "編集用と共有用を出力", ["SVG は文字や位置を後から編集。", "PNG はスライドや Slack に貼れる。"]),
]:
    s.card(x, 383, 292, 104)
    s.titled(x + 17, 416, icon, heading, 15)
    for i, line in enumerate(lines):
        s.text(x + 17, 446 + i * 20, line, 13, C.SUB)
s.text(24, 522, "うすぎぬ「Claude Code ですばやくきれいなインフォグラフィックを作る」の例をもとに再構成", 12, C.SUB)
s.render(str(HERE / "article-review-ja.png"))
if s.issues or s.warnings:
    raise SystemExit(1)
