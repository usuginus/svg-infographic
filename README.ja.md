# svg-infographic

[English](README.md)

記事や設計書、議事録の要点を一枚の図にまとめる、[Codex](https://developers.openai.com/codex/) と [Claude Code](https://docs.claude.com/en/docs/claude-code) 用のスキルです。文章を貼って「図にして」と頼むと、内容に合わせて処理の流れや項目同士の関係を図解します。図は編集用の SVG と、チャットやスライドに貼れる PNG の両方で出力します。

[![会議メモを一枚の図にした例。「まずは社内で試す」という決定と、顧客への案内は試用後に判断するという方針が読み取れる。](examples/intro-ja.png)](examples/intro-ja.svg)

## 使い方

インストールしたら、元の文章と一緒に、何を読み取りたいかを伝えてください。スキル名の指定は不要です。

- 「この設計書を読んで、注文が確定するまでの流れを図にして」
- 「この3案の違いがひと目でわかる比較表を作って」
- 「この障害報告から、発生から復旧までの経緯を時系列にまとめて」

図の見出しやラベルは、依頼した言語で作成します。

## インストール

### Codex

ターミナルで次のコマンドを実行し、Codex で新しいチャットを開いてください。

```sh
codex plugin marketplace add usuginus/svg-infographic
codex plugin add svg-infographic@svg-infographic
```

### Claude Code

Claude Code で次のコマンドを実行してください。

```
/plugin marketplace add usuginus/svg-infographic
/plugin install svg-infographic@svg-infographic
```

## 図の例

[日本語の図解例：設計書の説明文から、注文をデータベースに書き込むのは誰かを読み取る](examples/article-review/article-review-ja.png)

| | |
|---|---|
| ![図の作成から検査、修正までのやり取り](examples/gallery-1-sequence.png) | ![作成ルールを適用する前と後の比較](examples/gallery-2-before-after.png) |
| **シーケンス図**　誰がどの順番で SVG を描き、検査し、修正するかを示します。 | **変更前後の比較**　見出しや配色をそろえると、図がどう変わるかを比較できます。 |
| ![ブラウザで検出できるレイアウトの問題と対処方法](examples/gallery-3-check.png) | ![描画部品を用途別に分類した階層図](examples/gallery-4-parts.png) |
| **対応表**　レイアウトの問題と修正方法を一覧にし、目視で確認する点も示します。 | **階層図**　図の作成に使える部品を、用途別に4つのグループに分けています。 |

ほかに描ける図や部品の使い分けは、[スキルの説明（英語）](plugins/svg-infographic/skills/svg-infographic/SKILL.md#parts-library-scriptssvgpartspy)を参照してください。

## 読みやすい図に仕上げる工夫

- **見出しで主題を示し、図で要点を伝える。** たとえば「仕組み：注文データの書き込み経路」という見出しの下に、どのサービスが注文を書き込むのかを図で示します。本文でも用語を統一し、同じ意味には同じ色を使います。
- **実際の表示を確かめる。** 描いた SVG をブラウザで開き、文字が枠からはみ出していないか、矢印とラベルが重なっていないかを調べます。問題があれば描き直し、最後に PNG で余白や配置を確認します。
- **日本語のまとまりを保って改行する。** 説明文は枠の幅に合わせて折り返します。句読点や助詞の後を優先し、カタカナの単語やひと続きの英数字はまとめて扱います。
- **色をまとめて変更する。** たとえばテーマに `{"PRIMARY": "#7C3AED"}` を指定すると、各部品のメインカラーと対応する背景色を一括で変更できます。

## Python から図を描く

同梱の描画ライブラリ `svgparts` は、Python スクリプトからも利用できます。次の例はリポジトリのルートで実行します。

```python
import sys
sys.path.insert(0, "plugins/svg-infographic/skills/svg-infographic/scripts")
from svgparts import Slide, C, FlowStep

s = Slide("申し込みの流れ", "受付から結果通知までの3ステップ")
s.header("申し込み内容を確認してから、結果をメールで通知する")
s.flow(120, [
    FlowStep("受付", "申し込みを受け取る"),
    FlowStep("確認", "担当者が内容を確認する", C.PRIMARY),
    FlowStep("通知", "結果をメールで送る", C.GREEN),
])
s.render("out.png")  # 同じ場所に out.svg も保存し、レイアウトを検査する
```

各ステップは、例のように `FlowStep` を使っても、タプルで指定しても構いません。[描画ライブラリ](plugins/svg-infographic/skills/svg-infographic/scripts/svgparts.py)のあるディレクトリで `python3 svgparts.py check in.svg` を実行すると、手元の SVG を検査できます。`python3 svgparts.py icons icons.png` でアイコンの一覧も出力できます。

## 動作環境

- **Python 3** — 描画ライブラリは Python の標準ライブラリだけで動作します。
- **ブラウザ** — PNG の出力とレイアウトの検査に Google Chrome、Chromium、Microsoft Edge のいずれかを使います。自動で見つからない場合は、環境変数 `SVGPARTS_CHROME` に実行ファイルのパスを指定してください。追加の起動オプションは `SVGPARTS_CHROME_ARGS` で指定できます。
- **日本語フォント** — ヒラギノ角ゴシック、游ゴシック UI、Noto Sans JP、Noto Sans CJK JP のいずれかを使用してください。

## 開発

テストの実行と、README の表紙・ギャラリー画像の再生成は、リポジトリのルートで行います。

```sh
python3 -m unittest discover -s tests -v
python3 examples/gen_examples.py
```

テストでは、各部品を既定の設定で配置したときに警告が出ないことや、作例の SVG にレイアウトの問題がないことを確認します。GitHub Actions の実行環境は Ubuntu で、日本語フォントには Noto Sans CJK を使っています。

## 不具合の報告・機能の提案

不具合の報告や部品の提案は、日本語でも受け付けています。詳しくは[開発に参加するには](CONTRIBUTING.md)と[変更履歴](CHANGELOG.md)をご覧ください。セキュリティ上の問題は、[報告手順](SECURITY.md)に沿って非公開でお知らせください。

## ライセンス

[MIT](LICENSE)
