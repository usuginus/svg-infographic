# svg-infographic

Turn a long read into an infographic you can understand at a glance. Paste an article, a proposal, or a chapter into Codex or Claude Code and ask for one figure. The skill finds the main idea, shows how the details connect, and delivers an editable SVG and a PNG.

[日本語](README.ja.md)

[![Got a long read? Turn it into a diagram. Meeting notes become a visual summary of the pilot decision.](examples/intro.png)](examples/intro.svg)

## Try it

> “Turn this passage into one infographic. What should someone understand at a glance?”

Paste the original text with your request. A comparison can show why two things differ, a timeline can explain how events unfolded, and a flow diagram can show how one step leads to the next.

## Install

### Codex

Run in your terminal.

```sh
codex plugin marketplace add usuginus/svg-infographic
codex plugin add svg-infographic@svg-infographic
```

Start a new Codex chat and ask for a figure.

### Claude Code

```
/plugin marketplace add usuginus/svg-infographic
/plugin install svg-infographic@svg-infographic
```

## What you can draw

| | |
|---|---|
| ![The assistant fixes layout issues found by the browser](examples/gallery-1-sequence.png) | ![Every figure follows the same rules](examples/gallery-2-before-after.png) |
| **Sequence diagram**: the check loop between you, the assistant, the parts library, and the browser | **Before and after**: what changes when figures follow the skill's rules |
| ![check() finds what an estimate of text width cannot](examples/gallery-3-check.png) | ![Every part belongs to one of four groups](examples/gallery-4-parts.png) |
| **Table and rule row**: the problems the browser check reports, and what is still checked by eye | **Tree**: the parts of the library, grouped by what they draw |

The full list of parts and when to use each one is in [SKILL.md](plugins/svg-infographic/skills/svg-infographic/SKILL.md#parts-library-scriptssvgpartspy).

## How the layout is checked

The parts library estimates text widths as it draws. Then a headless browser loads the SVG with the actual fonts and checks for overflow, overlapping labels, arrows crossing text, and other layout problems. The assistant revises the figure and inspects the rendered PNG for spacing and balance.

Descriptions wrap in English and Japanese. Use a theme such as `{"PRIMARY": "#7C3AED"}` to apply your own colors across the figure. The [example generator](examples/gen_examples.py) draws the cover and gallery with the same parts library.

## Use the parts library directly

The library also works without the skill:

```python
import sys
sys.path.insert(0, "plugins/svg-infographic/skills/svg-infographic/scripts")
from svgparts import Slide, C

s = Slide("Figure title", "One sentence describing the figure")
s.header("A heading that states the conclusion", "Note")
s.flow(120, [
    ("Receive", "Take the application", None),
    ("Review", "Check the details", C.PRIMARY),
    ("Notify", "Email the result", C.GREEN),
])
s.render("out.png")   # also writes out.svg and prints any layout problems
```

`python3 svgparts.py check in.svg` checks an SVG made some other way, and `python3 svgparts.py icons icons.png` draws the icon catalog.

## Requirements

- Python 3 (standard library only)
- Google Chrome, Chromium, or Microsoft Edge for rendering and checking. If none is found, set `SVGPARTS_CHROME` to the browser's executable. `SVGPARTS_CHROME_ARGS` adds flags such as `--no-sandbox`
- For Japanese text, one of Hiragino Sans, Yu Gothic UI, Noto Sans JP, or Noto Sans CJK JP

## Development

```
python3 -m unittest discover -s tests -v
python3 examples/gen_examples.py
```

The tests draw every part with its default spacing and every image in `examples/`, and require no warnings and no layout problems. GitHub Actions runs them on Ubuntu with Noto Sans CJK.

```
.agents/plugins/marketplace.json         # Codex marketplace
.claude-plugin/marketplace.json          # Claude Code marketplace
plugins/svg-infographic/
  .codex-plugin/plugin.json              # Codex plugin definition
  .claude-plugin/plugin.json             # plugin definition
  skills/svg-infographic/
    SKILL.md                             # steps and rules
    scripts/svgparts.py                  # parts library
examples/                                # README images and the script that draws them
tests/                                   # unit tests
```

## Contributing

Bug reports and new parts are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [changelog](CHANGELOG.md). Report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
