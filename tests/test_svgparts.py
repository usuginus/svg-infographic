"""Tests for the parts library. Run from the repository root:

    python3 -m unittest discover -s tests -v

Tests that need a browser are skipped when Chrome, Chromium, or Edge is not found.
"""
import glob
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "plugins", "svg-infographic", "skills", "svg-infographic", "scripts"))
import svgparts  # noqa: E402
from svgparts import C, Slide, check, text_width, wrap  # noqa: E402

try:
    svgparts.find_browser()
    HAS_BROWSER = True
except FileNotFoundError:
    HAS_BROWSER = False
needs_browser = unittest.skipUnless(HAS_BROWSER, "Chrome, Chromium, or Edge not found")


def gallery():
    """Three slides that use every part with its default spacing. They must produce no warnings and no issues."""
    a = Slide("Parts gallery A", "Basic parts")
    a.header("Parts gallery A: cards, flows, tables, and text", "svgparts")
    a.stats(64, [("Downtime", "About 15 min", C.ORANGE, "clock"), ("Requests", "1,200", C.TEXT, "document"),
                 ("Actions", "3 (2 done)", C.TEXT, "check")])
    a.section(150, "flow")
    a.flow(166, [("Receive", ["Take the application"], None),
                 ("Review", "Check the details and ask for missing documents", C.PRIMARY),
                 ("Decide", ["Approve or reject"], None), ("Notify", ["Email the result"], C.GREEN)])
    a.section(280, "table and steps")
    a.table(a.M, 296, 440, ["Channel", "Speed", "Cost"], [16, 150, 290], [
        ("Email", "Minutes", "Free"), ("Push", ("Seconds", C.GREEN, 500), "Free"),
        ("SMS", "Seconds", ("Paid", C.ORANGE, 500))], highlight=(1,),
        row_icons=["document", ("bell", C.PRIMARY), None])
    a.steps(500, 310, [("Join the queue", "Queued by request time"), ("Assign on return", "First in line gets it"),
                       ("Pass it on", "After 7 days, the next patron")])
    a.bullets(a.M, 450, 440, ["A bullet item", "Another bullet item"])
    a.paragraph(500, 462, 436, "A paragraph is wrapped to its width automatically, so long sentences need no "
                "manual line breaks.", 13, C.SUB, max_lines=3)
    a.pill(a.M, 494, "Category")
    a.numbered(150, 505, 3)
    a.status(190, 510, "In progress", C.ORANGE)

    b = Slide("Parts gallery B", "Diagram parts")
    b.header("Parts gallery B: nodes, zones, and decisions", "svgparts")
    b.section(84, "chain")
    b.chain(100, [("user", "Patron", ["Reserves a book"], None),
                  ("server", "System", "Checks availability and sets the queue", C.PRIMARY),
                  ("bell", "Notification", ["Emails the patron"], None),
                  ("building", "Desk", ["Hands over the book"], C.GREEN)])
    b.zone(b.M, 236, 440, 150, "zone")
    b.node(44, 266, 180, 104, "database", "Database", ["Stores bookings"])
    b.node(264, 266, 180, 104, "queue", "Queue", ["Holds requests"])
    b.connector(230, 318, 258, 318)
    b.span(44, 444, 418, "span")
    b.decision(500, 246, 180, 44, "Has a plan?")
    b.elbow([(590, 290), (590, 340)])
    b.edge_label(614, 315, "Yes")
    b.terminal(500, 340, 180, 40, "Done", C.GREEN)
    b.elbow([(680, 268), (780, 268), (780, 340)])
    b.edge_label(730, 268, "No")
    b.terminal(720, 340, 120, 40, "Skip")
    b.box(500, 420, 180, 48, "Process", sub="with a subtitle")
    b.titled(720, 452, "flag", "Titled heading")

    c = Slide("Parts gallery C", "Time and range parts")
    c.header("Parts gallery C: timelines, schematics, and ranges", "svgparts")
    c.section(84, "timeline (equal spacing, not proportional to time)")
    c.timeline(140, [("9:00", "Spike", ["Responses slow down"], None),
                     ("9:05", "Stop", "CPU hits its limit and requests time out", C.ORANGE),
                     ("9:12", "Scale up", ["From 2 to 4 servers"], C.PRIMARY),
                     ("9:20", "Recovered", ["Normal speed again"], C.GREEN)])
    c.section(250, "sketch")
    sk = c.sketch(44, 290, 400, 150, xlabels=("9:00", "10:00", "11:00"), ylabel="load")
    sk.area([(0, 0), (0.3, 0.6), (0.6, 0.9), (1, 0.4), (1, 0)], C.ORANGE)
    sk.line([(0, 0.8), (1, 0.8)], C.SUB, 1.5, dash=True)
    sk.label(0.72, 0.86, "limit")
    f = c.scale(520, 300, 0, 10)
    c.band(f(1), f(4), 290, 18, C.ORANGE, "busy")
    c.band(f(6), f(8), 320, 18, C.GREEN, "quiet")
    c.range_bar(500, 376, 436, "Response time", 120, 300, 500, "120–300 ms")
    c.ratio(500, 400, 436, "Total", "1,200", C.TEXT, "of which done", 0.6)
    d = Slide("Parts gallery D", "Sequences, rules, and action lists")
    d.header("Parts gallery D: sequences, rules, and action lists", "svgparts")
    _, bottom = d.sequence(70, [("u", "Patron", None, None, "user"), ("w", "Web app", "browser", C.PRIMARY, "laptop"),
                                ("a", "Reservation API", None, None), ("d", "Database", None, None)], [
        ("u", "w", "Choose a book", None), ("w", "a", "Request a reservation", C.PRIMARY),
        ("a", "d", "Save it", None), ("a", "w", "Queue position", None),
        ("u", "d", "A message that passes over a lifeline", C.ORANGE)])
    y = d.rule_row(d.M, bottom + 20, d.W - 2 * d.M, "Must it be read today?", "Send a push notification",
                   "A deadline is close", "Also email patrons without the app", cond_icon="clock", result_icon="bell")
    d.action_list(y + 20, [("Scale up before opening", "Run 4 servers from 8:30", "Done", C.GREEN),
                           ("Cache search results", "Return cached results for repeated searches", "In progress",
                            C.ORANGE)])
    e = Slide("Parts gallery E", "Swimlanes and before/after")
    e.header("Parts gallery E: swimlanes and before/after", "svgparts")
    y = e.swimlane(70, [("p", "Patron"), ("s", "System"), ("d", "Library desk")], [
        ("p", 0, "Reserve a book", None), ("s", 1, "Assign a copy", C.PRIMARY), ("s", 2, "Send an email", None),
        ("d", 2, "Set the book aside", None), ("p", 3, "Pick it up", C.GREEN)])
    e.before_after(y + 28, ["Patrons phone the desk", ("Staff search by hand", True)],
                   ["Patrons reserve on the web", ("The system assigns a copy", True)], icons=("warning", "check"))

    f = Slide("Parts gallery F", "Trees, roadmaps, and themes", theme={"PRIMARY": "#7C3AED"})
    f.header("Parts gallery F: trees, roadmaps, and themes", "svgparts")
    y = f.tree(70, ("Library", None, [
        ("Lending", "3 teams", [("Desk", None, [], None), ("Reservations", None, [], C.PRIMARY)], None),
        ("Collections", None, [("Buying", None, [], None), ("Repair", None, [], None)], None),
        ("Systems", None, [("Web app", None, [], None, "laptop")], C.GREEN, "server")], None, "building"))
    f.roadmap(y + 30, ["Q1", "Q2", "Q3", "Q4"], [
        ("Web app", [(0, 1.5, "Reservations", C.PRIMARY), (2, 4, "Mobile layout", C.GREEN)]),
        ("Desk", [(1, 1.4, "Self checkout", C.ORANGE)]),
        ("Systems", [(0.5, 3.5, "Move search to the new server", C.SUB)])])
    g = Slide("公開フロー", "公開フローで使う色と、公開に必要な条件")
    g.header("仕組み：レビューから公開まで")
    g.chain(80, [("branch", "変更を提案", "ブランチで編集", None),
                 ("terminal", "動作を確認", "テストを実行", C.PRIMARY),
                 ("cloud", "公開", "利用者に配布", C.GREEN)])
    bottom = g.legend(24, 212, 210, [("変更の提案", C.SUB), ("確認中", C.PRIMARY), ("公開済み", C.GREEN)])
    g.callout(24, bottom + 18, 400, "公開前に確認すること",
              "テストが通ったら、担当者が変更内容を確認して公開します。", icon="calendar")
    h = Slide("出荷の準備", "出荷前の確認事項と配送に関する用語")
    h.header("出荷前の確認事項と配送用語")
    h.titled(40, 100, "clipboard", "出荷前に確認すること")
    h.checklist(40, 145, 320, [("注文内容と送り先を照合する", True),
                               ("割れ物は緩衝材で包み、箱の中で動かないように固定する", True),
                               ("追跡番号を購入者に知らせる", False)])
    h.titled(515, 100, "truck", "配送用語")
    h.glossary(515, 145, 330, [("追跡番号", "荷物の配送状況を調べるために使う番号。"),
                               ("引受", "配送会社が発送元から荷物を受け取った状態。")])
    i = Slide("問い合わせ窓口", "問い合わせの内容と契約プランに応じた連絡先")
    i.header("対応方針：問い合わせ内容別の連絡先")
    i.matrix(40, 90, 880, ["操作の相談", "サービスの停止"], [
        ("標準プラン", ["ヘルプセンターのフォームで質問する", "障害情報を確認し、未掲載ならフォームで報告する"]),
        ("サポート付きプラン", ["担当者にメールで相談する", "専用の緊急窓口に電話する"])], label_w=148)
    j = Slide("予約システム", "予約を受け付けるシステムの各層の役割")
    j.header("構成：予約システムの各層の役割")
    j.layer_stack(48, 90, 864, [("画面", "空き状況を表示し、利用者が選んだ日時を受け付ける。"),
                               ("予約サービス", "予約の条件を確認し、指定された時間帯の枠を確保する。"),
                               ("データベース", "予約と残りの枠数をまとめて保存する。")])
    k = Slide("図解の改善サイクル", "描画結果を確認してSVGを直し、再び描画する流れ")
    k.header("仕組み：SVGの生成と修正")
    k.cycle(255, 292, 177, ["描画", "検証", "修正"], "図解の改善", highlight=1)
    k.glossary(510, 156, 370, [
        ("1　描画する", "SVGをブラウザーで開き、PNGに書き出す。"),
        ("2　仕上がりを確かめる", "文字の重なりやはみ出しを自動で調べ、画像を見て余白や読み順を確かめる。"),
        ("3　直して、もう一度描画する", "問題があればSVGの座標や改行を直す。再描画した画像で修正結果を確かめる。")])
    l = Slide("改善案の検証", "観察から仮説、試行、評価を経て次の観察につなげる流れ")
    l.header("進め方：問い合わせ対応の改善")
    l.cycle(265, 292, 177, ["観察", "仮説", "試行", "評価"], "業務改善")
    l.glossary(510, 131, 365, [
        ("1　観察", "問い合わせの記録を読み、利用者が迷った箇所を探す。"),
        ("2　仮説", "どの説明を変えれば迷いが減るか、見当をつける。"),
        ("3　試行", "該当する案内文を書き換え、一部の利用者に試す。"),
        ("4　評価", "変更後の問い合わせを読み、次に調べる箇所を決める。")])
    m = Slide("案内文の改善", "問い合わせを手掛かりに案内文を改善し、変更の効果を確かめる流れ")
    m.header("進め方：問い合わせを生かした案内文の改善")
    m.card_cycle(590, 294, 159, ["問い合わせを読む", "迷った箇所を特定", "案内文を書き直す",
                                 "変更の効果を確かめる"], "案内文の改善", card_w=162, highlight=3)
    m.section(217, "改善の手掛かり")
    m.paragraph(24, 253, 242, "同じ質問が繰り返し届く箇所から、案内文を見直します。", size=16)
    m.paragraph(24, 341, 242, "書き直した後も問い合わせを読み、迷いが解消したかを確かめます。")
    funnel = Slide("改善案の選定", "問い合わせから改善案を絞り込む手順")
    funnel.header("選定手順：最初に見直す案内文")
    funnel.funnel(140, 95, 680, ["問い合わせの記録を集める", "同じ質問が繰り返される箇所を探す",
                                  "案内文で解決できるものを残す", "最初に直す箇所を決める"])
    gates = Slide("公開の判断", "公開前の判断と通過条件")
    gates.header("判断基準：試行から全体公開まで")
    gates.milestones(150, 105, 650, [("試行を始める", "対象とする問い合わせと、効果を確かめる方法が決まっている。"),
                                     ("公開範囲を広げる", "試行に参加した利用者が、案内文だけで手続きを完了できた。"),
                                     ("全体に公開する", "残った指摘への対応が終わり、問い合わせ窓口に変更内容が伝わっている。")])
    hub = Slide("変更の影響範囲", "案内文を共有している接点")
    hub.header("影響範囲：案内文を参照する四つの接点")
    hub.hub_spoke(480, 284, 155, "手続きの案内", ["ヘルプ記事", "受付フォーム", "自動返信", "窓口の回答例"])
    board = Slide("作業状況", "案内文の改訂作業を進捗別に整理した例")
    board.header("進捗：案内文の改訂作業")
    board.kanban(64, 125, 832, [("着手前", ["ヘルプ記事を棚卸しする", "自動返信の文面を見直す"]),
                                 ("作業中", ["受付フォームに記入例を追加する"]), ("確認済み", ["窓口の回答例を更新する"])])
    stairs = Slide("改善活動の定着", "個人の工夫がチームの習慣になるまで")
    stairs.header("成熟度：案内文を継続して改善できるチームへ")
    stairs.staircase(52, 150, 856, [("記録する", "担当者が質問と回答を残す。"), ("共有する", "よくある質問をチームで整理する。"),
                                     ("標準化する", "回答例をまとめ、全員が同じ案内を使う。"), ("見直しを続ける", "問い合わせを定期的に読み、案内を更新する。")])
    return {"funnel": funnel, "milestones": gates, "hub-spoke": hub, "kanban": board, "staircase": stairs,
            "gallery-m": m, "gallery-k": k, "gallery-l": l, "gallery-i": i, "gallery-j": j, "gallery-h": h, "gallery-g": g, "gallery-a": a, "gallery-b": b, "gallery-c": c, "gallery-d": d, "gallery-e": e, "gallery-f": f}


class TextWidthTest(unittest.TestCase):
    def test_ascii_widths_differ_by_character(self):
        self.assertLess(text_width("i", 10), text_width("W", 10))

    def test_full_width_character_is_one_em(self):
        self.assertEqual(text_width("予約", 12), 24)


class WrapTest(unittest.TestCase):
    def test_english_breaks_at_spaces(self):
        s = "Returned books go straight to the next patron in line and the queue moves forward"
        lines = wrap(s, 220, 13)
        self.assertGreater(len(lines), 1)
        self.assertEqual(" ".join(lines), s)
        for ln in lines:
            self.assertLessEqual(text_width(ln, 13), 220)

    def test_japanese_keeps_line_start_rules(self):
        s = "返却された本は、予約の順番が最も早い利用者に自動で割り当てられ、メールで知らせる"
        lines = wrap(s, 200, 13)
        self.assertEqual("".join(lines), s)
        for ln in lines:
            self.assertNotIn(ln[0], svgparts._NO_LINE_START)
            self.assertNotIn(ln[-1], svgparts._NO_LINE_END)
            self.assertLessEqual(text_width(ln, 13), 200)

    def test_japanese_prefers_break_after_particle(self):
        self.assertEqual(wrap("同じ本を予約した人の中で、申し込んだ順に並ぶ", 180, 13),
                         ["同じ本を予約した人の中で、", "申し込んだ順に並ぶ"])

    def test_japanese_keeps_ascii_runs_whole(self):
        lines = wrap("CPU使用率が80%を5分超えたら担当者に知らせる", 150, 13)
        self.assertTrue(any("CPU" in ln for ln in lines))
        self.assertTrue(any("80%" in ln for ln in lines))

    def test_japanese_keeps_a_particle_with_its_closing_bracket(self):
        self.assertEqual(wrap("「順番待ち」と「用意できた」の2つの状態がある", 120, 13),
                         ["「順番待ち」と", "「用意できた」の", "2つの状態がある"])

    def test_japanese_keeps_katakana_words_whole(self):
        self.assertIn("インフォグラフィック", wrap("インフォグラフィックの部品集", 80, 13))

    def test_japanese_prefers_punctuation_on_a_full_line(self):
        lines = wrap("見出しには、見た人に持ち帰ってほしい結論を書く。話題の名前は書かない。", 230, 13)
        self.assertEqual(lines[1], "持ち帰ってほしい結論を書く。")

    def test_japanese_does_not_break_early_at_punctuation(self):
        lines = wrap("返却された本は、予約の順番が最も早い利用者に自動で割り当てられ、メールで知らせる", 200, 13)
        self.assertEqual(len(lines), 3)

    def test_japanese_avoids_starting_a_line_with_a_particle(self):
        self.assertEqual(wrap("SVG と PNG をスライドへ", 131, 12), ["SVG と PNG を", "スライドへ"])

    def test_word_wider_than_line_is_kept_whole(self):
        self.assertEqual(wrap("Supercalifragilistic word", 60, 13), ["Supercalifragilistic", "word"])


class DefaultsTest(unittest.TestCase):
    def test_gallery_has_no_estimate_warnings(self):
        for name, s in gallery().items():
            with self.subTest(name):
                self.assertEqual(s.warnings, [])

    def test_named_items_draw_the_same_as_tuples(self):
        from svgparts import Actor, FlowStep, Message, TreeNode
        a, b = Slide("t", "t"), Slide("t", "t")
        a.flow(100, [("Receive", "Take the application"), ("Review", ["Check it"], C.PRIMARY)])
        b.flow(100, [FlowStep("Receive", "Take the application"), FlowStep("Review", ["Check it"], C.PRIMARY)])
        a.sequence(220, [("u", "You", None, None, "user"), ("c", "Claude")], [("u", "c", "Ask")])
        b.sequence(220, [Actor("u", "You", icon="user"), Actor("c", "Claude")], [Message("u", "c", "Ask")])
        a.tree(400, ("Root", None, [("A",), ("B", "sub")]))
        b.tree(400, TreeNode("Root", children=[TreeNode("A"), TreeNode("B", "sub")]))
        self.assertEqual(a.out, b.out)

    def test_sequence_rejects_message_to_itself(self):
        s = Slide("t", "t")
        with self.assertRaises(ValueError):
            s.sequence(70, [("a", "A", None, None), ("b", "B", None, None)], [("a", "a", "loop", None)])

    def test_theme_swaps_colors_and_derives_backgrounds(self):
        s = Slide("t", "t", theme={"PRIMARY": "#7c3aed"})
        s.decision(10, 10, 120, 40, "Has a plan?")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.svg")
            s.save(path, quiet=True)
            with open(path, encoding="utf-8") as fh:
                svg = fh.read()
        self.assertIn("#7C3AED", svg)
        self.assertNotIn(C.PRIMARY, svg)
        self.assertNotIn(C.PRIMARY_BG, svg)

    def test_theme_rejects_unknown_roles(self):
        with self.assertRaises(ValueError):
            Slide("t", "t", theme={"PURPLE": "#7C3AED"})

    def test_table_highlight_takes_a_color_per_row(self):
        s = Slide("t", "t")
        s.table(10, 10, 400, ["A", "B"], [16, 200], [("x", "y"), ("z", "w")], highlight={0: C.ORANGE, 1: C.GREEN})
        svg = "".join(s.out)
        self.assertIn(C.ORANGE_BG, svg)
        self.assertIn(C.GREEN_BG, svg)

    def test_box_icon_keeps_text_inside(self):
        s = Slide("t", "t")
        s.box(10, 10, 180, 48, "Reservation API", sub="internal", icon="server")
        self.assertEqual(s.warnings, [])
        self.assertTrue(any(o.startswith("<g transform") for o in s.out))

    def test_long_box_title_wraps_to_two_lines(self):
        s = Slide("t", "t")
        s.box(10, 10, 120, 48, "Set the book aside")
        self.assertEqual(sum(1 for o in s.out if o.startswith("<text")), 2)

    def test_short_arrow_is_reported(self):
        s = Slide("t", "t")
        s.connector(0, 0, 20, 0)
        self.assertTrue(any(w.startswith("Arrow too short") for w in s.warnings))


@needs_browser
class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def path(self, name):
        return os.path.join(self.tmp.name, name)

    def test_gallery_has_no_issues(self):
        for name, s in gallery().items():
            with self.subTest(name):
                s.render(self.path(name + ".png"))
                self.assertEqual(s.issues, [])

    def test_examples_have_no_issues(self):
        for svg in sorted(glob.glob(os.path.join(ROOT, "examples", "*.svg"))):
            with self.subTest(os.path.basename(svg)):
                self.assertEqual(check(svg), [])

    def test_broken_layout_is_reported(self):
        s = Slide("broken", "deliberately broken layout")
        s.card(24, 80, 200, 60)
        s.text(44, 110, "This text is far too long for the card it sits in", 14, C.TEXT, 600, max_width=160)
        s.text(100, 200, "Overlap A", 14)
        s.text(110, 204, "Overlap B", 14)
        s.connector(300, 300, 500, 300)
        s.text(380, 305, "on the arrow", 12)
        s.card(600, 280, 120, 60)
        s.connector(560, 310, 680, 310)
        s.text(950, 520, "outside", 14)
        sk = s.sketch(300, 380, 200, 100)
        sk.area([(0, 0), (0.5, 1), (1, 0)], C.ORANGE)
        sk.label(0.45, 0.5, "covered")
        s.save(self.path("broken.svg"), quiet=True)
        kinds = {i.split(":")[0] for i in check(self.path("broken.svg"))}
        self.assertLessEqual(kinds, set(svgparts.CHECK_KINDS))
        self.assertEqual(kinds, {"Overflow", "Crosses the edge of a box", "Overlapping text",
                                 "Arrow crosses text", "Arrow enters a box", "Outside the canvas",
                                 "Filled area covers text"})


if __name__ == "__main__":
    unittest.main()
