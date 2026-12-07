"""Parts library for SVG infographics.

Usage:
    import sys; sys.path.insert(0, "<skill directory>/scripts")
    from svgparts import Slide, C

    s = Slide("Figure title", "One sentence describing the figure (used as aria-label)")
    s.header("Slide heading", "Note at top right (optional)")
    ...
    s.render("out.png")    # saves out.svg, renders a 2x PNG, and checks the layout with real fonts

CLI:
    python3 svgparts.py render in.svg out.png   # convert an existing SVG to PNG
    python3 svgparts.py check in.svg            # report layout problems (exit 1 if any)
    python3 svgparts.py icons out.png           # draw the icon catalog

Colors, sizes, and weights follow the rules in SKILL.md. To change how a part looks,
change this file so that every figure stays consistent.
"""
from __future__ import annotations

__all__ = [
    "C", "FONT", "ICONS", "CHECK_KINDS", "Slide", "Sketch",
    "Stat", "FlowStep", "ChainNode", "Event", "Step", "Actor", "Message", "Action",
    "Lane", "LaneStep", "TreeNode", "Bar", "RoadmapRow",
    "check", "render", "catalog", "find_browser", "text_width", "wrap", "tint", "theme_colors",
]

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from typing import NamedTuple, Sequence
from xml.sax.saxutils import escape

FONT = "'Hiragino Sans', 'Yu Gothic UI', 'Noto Sans JP', 'Noto Sans CJK JP', system-ui, sans-serif"

# Browsers used for PNG conversion, searched in order. SVGPARTS_CHROME overrides them.
_BROWSER_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
_BROWSER_COMMANDS = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge"]


def find_browser():
    """Return the browser executable used for PNG conversion. Raise if none is found."""
    env = os.environ.get("SVGPARTS_CHROME")
    if env:
        if os.path.exists(env) or shutil.which(env):
            return env
        raise FileNotFoundError(f"Browser set in SVGPARTS_CHROME not found: {env}")
    for p in _BROWSER_PATHS:
        if os.path.exists(p):
            return p
    for c in _BROWSER_COMMANDS:
        found = shutil.which(c)
        if found:
            return found
    raise FileNotFoundError(
        "Chrome, Chromium, or Edge not found. Set SVGPARTS_CHROME to the browser executable")


def _browser_cmd(*args):
    """Command line for the headless browser. SVGPARTS_CHROME_ARGS adds flags (for example --no-sandbox in CI)."""
    extra = os.environ.get("SVGPARTS_CHROME_ARGS", "").split()
    return [find_browser(), "--headless=new", "--disable-gpu", *extra, *args]


class C:
    """Colors. See the color table in SKILL.md for their roles."""
    PRIMARY = "#2563EB"
    PRIMARY_BG = "#EFF6FF"
    ORANGE = "#F97316"     # problems, points of attention
    ORANGE_BG = "#FFF7ED"
    ORANGE_LINE = "#FDBA74"
    GREEN = "#10B981"      # done, reached
    GREEN_BG = "#ECFDF5"
    BG = "#F8FAFC"
    CARD = "#FFFFFF"
    LINE = "#E2E8F0"
    TEXT = "#1E293B"
    SUB = "#64748B"
    ARROW = "#94A3B8"


# Items passed to the parts. Each is a NamedTuple, so a plain tuple in the same order works too, and fields with a
# default can be left out: ("Receive", "Take the application") is the same as FlowStep("Receive", "...").
class Stat(NamedTuple):
    label: str
    value: str
    color: str = C.TEXT
    icon: str | None = None


class FlowStep(NamedTuple):
    title: str
    desc: str | Sequence[str] = ()
    accent: str | None = None


class ChainNode(NamedTuple):
    icon: str
    title: str
    sub: str | Sequence[str] = ()
    accent: str | None = None


class Event(NamedTuple):
    time: str
    title: str
    desc: str | Sequence[str] = ()
    accent: str | None = None


class Step(NamedTuple):
    title: str
    desc: str = ""


class Actor(NamedTuple):
    key: str
    name: str
    sub: str | None = None
    accent: str | None = None
    icon: str | None = None


class Message(NamedTuple):
    src: str
    dst: str
    label: str
    accent: str | None = None


class Action(NamedTuple):
    title: str
    desc: str
    status: str
    color: str = C.SUB


class Lane(NamedTuple):
    key: str
    name: str


class LaneStep(NamedTuple):
    lane: str
    col: int
    title: str
    accent: str | None = None
    icon: str | None = None


class TreeNode(NamedTuple):
    title: str
    sub: str | None = None
    children: Sequence = ()
    accent: str | None = None
    icon: str | None = None


class Bar(NamedTuple):
    start: float
    end: float
    label: str
    color: str = C.PRIMARY


class RoadmapRow(NamedTuple):
    name: str
    bars: Sequence = ()


def _as(cls, item):
    """item as cls: a cls is returned as is, and a plain tuple is converted (missing fields take their defaults)."""
    return item if isinstance(item, cls) else cls(*item)


# Icons drawn with strokes on a 24x24 grid. "CUR" is replaced with the stroke color (for filled dots).
# All shapes are original. New icons: strokes only, round joins, inside 2-22 of the grid.
ICONS = {
    "user": ['<circle cx="12" cy="8" r="4"/>',
             '<path d="M4,21 C4,16.6 7.6,14 12,14 C16.4,14 20,16.6 20,21"/>'],
    "users": ['<circle cx="9" cy="8" r="3.5"/>',
              '<path d="M2.5,20 C2.5,16.2 5.4,14 9,14 C12.6,14 15.5,16.2 15.5,20"/>',
              '<path d="M15,4.8 A3.5,3.5 0 0 1 15,11.6"/>',
              '<path d="M17.5,14.4 C20,15.2 21.5,17.3 21.5,20"/>'],
    "building": ['<rect x="4" y="3" width="16" height="18" rx="1.5"/>',
                 '<path d="M8,7.5 H10 M14,7.5 H16 M8,11.5 H10 M14,11.5 H16 M10,21 V16.5 H14 V21"/>'],
    "server": ['<rect x="3" y="4" width="18" height="7" rx="2"/>',
               '<rect x="3" y="13" width="18" height="7" rx="2"/>',
               '<circle cx="7" cy="7.5" r="0.9" fill="CUR" stroke="none"/>',
               '<circle cx="7" cy="16.5" r="0.9" fill="CUR" stroke="none"/>',
               '<path d="M11,7.5 H17 M11,16.5 H17"/>'],
    "database": ['<ellipse cx="12" cy="5.5" rx="8" ry="3"/>',
                 '<path d="M4,5.5 V18.5 C4,20.2 7.6,21.5 12,21.5 C16.4,21.5 20,20.2 20,18.5 V5.5"/>',
                 '<path d="M4,12 C4,13.7 7.6,15 12,15 C16.4,15 20,13.7 20,12"/>'],
    "laptop": ['<rect x="4.5" y="5" width="15" height="10.5" rx="1.5"/>',
               '<path d="M2,19 H22"/>'],
    "ai": ['<rect x="6" y="6" width="12" height="12" rx="2"/>',
           '<rect x="9.5" y="9.5" width="5" height="5" rx="1"/>',
           '<path d="M9.5,2.5 V6 M14.5,2.5 V6 M9.5,18 V21.5 M14.5,18 V21.5 '
           'M2.5,9.5 H6 M2.5,14.5 H6 M18,9.5 H21.5 M18,14.5 H21.5"/>'],
    "container": ['<path d="M12,2.5 L20.5,7 V17 L12,21.5 L3.5,17 V7 Z"/>',
                  '<path d="M3.5,7 L12,11.5 L20.5,7 M12,11.5 V21.5"/>'],
    "wallet": ['<path d="M5,7 L15.5,3.5 L16.5,7"/>',
               '<rect x="3" y="7" width="18" height="13" rx="2"/>',
               '<path d="M21,11.5 H17 A2,2 0 0 0 17,15.5 H21"/>'],
    "coin": ['<circle cx="12" cy="12" r="9"/>',
             '<circle cx="12" cy="12" r="5"/>'],
    "point": ['<circle cx="12" cy="12" r="9"/>',
              '<path d="M10,16.5 V7.5 H13 A2.6,2.6 0 0 1 13,12.7 H10"/>'],
    "warning": ['<path d="M12,3.5 L21.5,20 H2.5 Z"/>',
                '<path d="M12,9.5 V14"/>',
                '<circle cx="12" cy="17" r="0.9" fill="CUR" stroke="none"/>'],
    "check": ['<circle cx="12" cy="12" r="9"/>',
              '<path d="M8,12.3 L11,15.3 L16.3,9.3"/>'],
    "clock": ['<circle cx="12" cy="12" r="9"/>',
              '<path d="M12,7 V12 L15.5,14"/>'],
    "lock": ['<rect x="5" y="10.5" width="14" height="10.5" rx="2"/>',
             '<path d="M8,10.5 V7.5 A4,4 0 0 1 16,7.5 V10.5"/>'],
    "key": ['<circle cx="7.5" cy="16" r="4.5"/>',
            '<path d="M10.7,12.8 L20,3.5 M16.5,7 L19,9.5 M14,9.5 L16,11.5"/>'],
    "document": ['<path d="M6,2.5 H14 L19,7.5 V21.5 H6 Z"/>',
                 '<path d="M14,2.5 V7.5 H19 M9,12.5 H16 M9,16.5 H16"/>'],
    "bell": ['<path d="M6,16 V11 A6,6 0 0 1 18,11 V16 L19.5,18 H4.5 Z"/>',
             '<path d="M10,21 H14"/>'],
    "flag": ['<path d="M5,21 V3.5"/>',
             '<path d="M5,4 H17.5 L15,8 L17.5,12 H5"/>'],
    "shield": ['<path d="M12,3 L20,6 V12 C20,16.5 16.5,20 12,21.5 C7.5,20 4,16.5 4,12 V6 Z"/>'],
    "search": ['<circle cx="10.5" cy="10.5" r="6.5"/>',
               '<path d="M15.5,15.5 L21,21"/>'],
    "funnel": ['<path d="M3,4 H21 L14,12.5 V19 L10,21 V12.5 Z"/>'],
    "queue": ['<rect x="3" y="4" width="18" height="4.5" rx="1.2"/>',
              '<rect x="3" y="10" width="18" height="4.5" rx="1.2"/>',
              '<rect x="3" y="16" width="18" height="4.5" rx="1.2"/>'],
    "workflow": ['<rect x="2.5" y="3" width="7" height="6" rx="1.5"/>',
                 '<rect x="14.5" y="9" width="7" height="6" rx="1.5"/>',
                 '<rect x="2.5" y="15" width="7" height="6" rx="1.5"/>',
                 '<path d="M9.5,6 H12 V12 H14.5 M12,12 V18 H9.5"/>'],
    "cloud": ['<path d="M6 18h11a4.5 4.5 0 0 0 .6-9A6 6 0 0 0 6 8.5 4.8 4.8 0 0 0 6 18Z"/>'],
    "browser": ['<path d="M3 4h18v16H3z M3 9h18 M6 6.5h1 M10 6.5h1"/>'],
    "phone": ['<path d="M7 3h10q1 0 1 1v16q0 1-1 1H7q-1 0-1-1V4q0-1 1-1z M10 17.5h4"/>'],
    "terminal": ['<path d="M3 4h18v16H3z M6 9l3 3-3 3 M12 15h4"/>'],
    "branch": ['<path d="M7 16V7 M7 14c0-4 10-1 10-7 M7 3a2 2 0 1 0 .01 0z M17 3a2 2 0 1 0 .01 0z M7 16a2.5 2.5 0 1 0 .01 0z"/>'],
    "folder": ['<path d="M3 6h7l2 3h9v10H3z"/>'],
    "mail": ['<path d="M3 5h18v14H3z M3 6l9 7 9-7"/>'],
    "calendar": ['<path d="M4 5h16v16H4z M4 10h16 M8 3v4 M16 3v4 M8 14h2 M14 14h2"/>'],
    "globe": ['<path d="M12 3a9 9 0 1 0 .01 0z M12 3c-5 4-5 14 0 18 5-4 5-14 0-18z M3 12h18"/>'],
    "book": ['<path d="M12 6q-4-3-10-2v14q6-1 10 2 4-3 10-2V4q-6-1-10 2z M12 6v14"/>'],
    "chart": ['<path d="M3 3v18h18 M7 17v-4 M12 17V9 M17 17V5"/>'],
    "link": ['<path d="M9 14l6-6 M8 10l-3 3a4 4 0 0 0 6 6l3-3 M10 8l3-3a4 4 0 0 1 6 6l-3 3"/>'],
    "clipboard": ['<path d="M8 5H5v16h14V5h-3 M9 3h6v4H9z M8 12h8 M8 16h5"/>'],
    "tag": ['<path d="M3 4h9l9 9-8 8-10-10z M7 8h1"/>'],
    "chat": ['<path d="M3 4h18v13H9l-6 4z M7 9h10 M7 13h6"/>'],
    "megaphone": ['<path d="M3 9h6l10-5v16L9 15H3z M8 15l2 6h3l-2-5 M9 9v6"/>'],
    "upload": ['<path d="M12 16V3 M7 8l5-5 5 5 M3 15v6h18v-6"/>'],
    "download": ['<path d="M12 3v13 M7 11l5 5 5-5 M3 15v6h18v-6"/>'],
    "sync": ['<path d="M4 11a8 8 0 0 1 14-5l2 2 M20 3v5h-5 M20 13a8 8 0 0 1-14 5l-2-2 M4 21v-5h5"/>'],
    "flask": ['<path d="M9 3h6 M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3 M7 15h10"/>'],
    "layers": ['<path d="M3 7l9-4 9 4-9 4z M3 12l9 4 9-4 M3 17l9 4 9-4"/>'],
    "package": ['<path d="M3 7l9-4 9 4v10l-9 5-9-5z M3 7l9 5 9-5 M12 12v10 M7 5l10 5"/>'],
    "receipt": ['<path d="M5 3l2 1.5L9 3l3 1.5L15 3l2 1.5L19 3v18l-3-1.5-4 1.5-4-1.5L5 21z M8 8h8 M8 12h8 M8 16h4"/>'],
    "truck": ['<path d="M3 6h11v11H3z M14 10h4l3 4v3h-7 M5 18a2 2 0 1 0 4 0 2 2 0 1 0-4 0 M15 18a2 2 0 1 0 4 0 2 2 0 1 0-4 0"/>'],
    "pin": ['<path d="M12 21s7-8 7-12a7 7 0 1 0-14 0c0 4 7 12 7 12z M9.5 9a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0"/>'],
    "sliders": ['<path d="M3 6h5m4 0h9 M8 3v6h4V3z M3 17h11m4 0h3 M14 14v6h4v-6z"/>'],
}


# Width of each printable ASCII character (U+0020-U+007E) as a fraction of font-size.
# Measured in Chrome with Hiragino Sans; each value is the widest of weights 400, 500, and 600.
_ASCII_WIDTHS = [
    0.33, 0.34, 0.41, 0.72, 0.71, 0.94, 0.86, 0.23, 0.41, 0.41, 0.38, 0.69, 0.27, 0.41, 0.27, 0.52,
    0.71, 0.71, 0.71, 0.71, 0.71, 0.71, 0.71, 0.71, 0.71, 0.71, 0.27, 0.27, 0.54, 0.69, 0.54, 0.62,
    0.94, 0.81, 0.75, 0.79, 0.81, 0.69, 0.64, 0.79, 0.83, 0.29, 0.59, 0.78, 0.64, 0.99, 0.82, 0.84,
    0.71, 0.84, 0.77, 0.72, 0.71, 0.83, 0.78, 1.06, 0.81, 0.76, 0.71, 0.41, 0.52, 0.41, 0.59, 0.50,
    0.50, 0.63, 0.71, 0.63, 0.71, 0.64, 0.42, 0.69, 0.67, 0.27, 0.31, 0.65, 0.27, 1.01, 0.67, 0.67,
    0.71, 0.71, 0.49, 0.59, 0.43, 0.67, 0.62, 0.89, 0.62, 0.63, 0.54, 0.41, 0.42, 0.41, 0.61,
]


def text_width(s: str, size: float):
    """Estimated rendered width in px. ASCII uses the measured table above, full-width characters count as 1x,
    and anything else as 0.7x. Fonts differ by platform, so render() also measures the real widths."""
    w = 0.0
    for ch in s:
        o = ord(ch)
        if 0x20 <= o <= 0x7E:
            w += size * _ASCII_WIDTHS[o - 0x20]
        elif unicodedata.east_asian_width(ch) in ("F", "W", "A"):
            w += size
        else:
            w += size * 0.7
    return w


# Characters that must not start a line, and characters that must not end one (Japanese line-breaking rules).
_NO_LINE_START = set("、。，．,.・：；:;！？!?）」』】〕〉》ーぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ々")
_NO_LINE_END = set("（「『【〔〈《")


def _tokens(s):
    """Split text into units that are never broken: an ASCII word, a run of spaces, a katakana word, or one other
    character."""
    return re.findall(r"[ ]+|[\x21-\x7E]+|[\u30A1-\u30FA\u30FC]+|.", s)


# Particles after which a Japanese line usually breaks well (the end of a phrase).
_PARTICLES = set("はがをにでとのもへや")


def _is_hiragana(ch):
    return "\u3040" <= ch <= "\u309F"


def wrap(s: str, max_width, size: float = 13):
    """Split s into lines that fit max_width (estimated with text_width). English breaks at spaces.
    Japanese breaks between characters but never inside a katakana word. It prefers a break after punctuation,
    then after a particle, then where hiragana gives way to kanji or katakana (usually the end of a phrase). It
    avoids starting a line with hiragana and never starts one with 、。」 etc.
    A single unit wider than max_width is kept on its own line; the overflow check reports it."""
    toks = _tokens(s)
    lines, cur = [], []

    def width(ts):
        return text_width("".join(ts).strip(" "), size)

    def can_break(prev, nxt):
        return not (nxt[0] in _NO_LINE_START or prev[-1] in _NO_LINE_END)

    def rank(cand, i, fill):
        """How good a break before cand[i] is. 2: at a space before a word, or after punctuation on a line at least
        70% full. 1: after a particle, or after punctuation on a shorter line. 0.5: where hiragana ends and kanji,
        katakana, or ASCII starts. 0: anywhere else, including any break that would start a line with hiragana
        (a particle or the rest of a word)."""
        prev = cand[i - 1][-1]
        nxt = next((ch for tok in cand[i:] for ch in tok if ch != " "), "")
        if prev in "、。，,・":
            return 2 if fill >= 0.7 else 1
        if _is_hiragana(nxt):
            return 0
        if prev == " " or cand[i][0] == " ":
            return 2
        if prev in "）」』】":
            return 2 if fill >= 0.7 else 1
        if prev in _PARTICLES:
            return 1
        return 0.5 if _is_hiragana(prev) else 0

    for t in toks:
        if not cur:
            if t.strip(" "):
                cur = [t]
            continue
        if width(cur + [t]) <= max_width:
            cur.append(t)
            continue
        # Choose where to break: among breaks that keep the line at least half full, the best-ranked one (the last
        # of those if several share the rank). Without one, a ranked break on a shorter line is still better than
        # splitting a word or starting a line with hiragana; the last allowed break is the final fallback.
        cand = cur + [t]
        best, best_rank, short, short_rank, last_allowed = None, 0, None, 0, None
        for i in range(len(cand) - 1, 0, -1):
            if width(cand[:i]) > max_width or not can_break(cand[i - 1], cand[i]):
                continue
            if last_allowed is None:
                last_allowed = i
            fill = width(cand[:i]) / max_width
            r = rank(cand, i, fill)
            if r > best_rank and fill >= 0.5:
                best, best_rank = i, r
            if r > short_rank:
                short, short_rank = i, r
        best = best or short or last_allowed or len(cur)
        lines.append("".join(cand[:best]).strip(" "))
        cur = [x for x in cand[best:]]
        while cur and not cur[0].strip(" "):
            cur.pop(0)
    if cur:
        lines.append("".join(cur).strip(" "))
    return lines


def _mix(hex_color, other, t):
    """Blend hex_color toward other by t (0-1)."""
    a = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def theme_colors(theme: dict | None):
    """Expand a theme such as {"PRIMARY": "#7C3AED"} to every C role it affects. A missing light background
    (PRIMARY_BG, ORANGE_BG, GREEN_BG) or ORANGE_LINE is derived from its main color."""
    out = {}
    for k, v in (theme or {}).items():
        if not hasattr(C, k):
            raise ValueError(f"Unknown color role in theme: {k}")
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", v):
            raise ValueError(f"Theme colors must be #RRGGBB: {k}={v}")
        out[k] = v.upper()
    for main, bg in (("PRIMARY", "PRIMARY_BG"), ("ORANGE", "ORANGE_BG"), ("GREEN", "GREEN_BG")):
        if main in out and bg not in out:
            out[bg] = _mix(out[main], "#FFFFFF", 0.92)
    if "ORANGE" in out and "ORANGE_LINE" not in out:
        out["ORANGE_LINE"] = _mix(out["ORANGE"], "#FFFFFF", 0.45)
    return out


def tint(accent: str, default: str = C.CARD):
    """Light background for an accent color (blue, green, or orange). Other colors get default."""
    return {C.PRIMARY: C.PRIMARY_BG, C.GREEN: C.GREEN_BG, C.ORANGE: C.ORANGE_BG}.get(accent, default)


class Slide:
    def __init__(self, title: str, description: str, width: float = 960, height: float = 540, margin: float = 24,
            pad: float = 20, theme: dict | None = None):
        """theme maps C role names to colors, for example {"PRIMARY": "#7C3AED", "GREEN": "#0F766E"}.
        The colors are swapped when the SVG is saved, so every part follows the theme."""
        self.W, self.H, self.M, self.PAD = width, height, margin, pad
        self.theme = theme_colors(theme)
        self.out = []
        self.warnings = []
        a = self.out.append
        a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
          f'viewBox="0 0 {width} {height}" font-family="{FONT}" role="img" aria-label="{escape(description)}">')
        a(f"<title>{escape(title)}</title>")
        a('<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%">'
          '<feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#0F172A" flood-opacity="0.07"/></filter></defs>')
        a(f'<rect width="{width}" height="{height}" fill="{C.BG}"/>')

    # ---- basic elements ----
    def raw(self, svg: str):
        self.out.append(svg)

    def text(self, x: float, y: float, s: str, size: float = 13, color: str = C.TEXT, weight: int = 400,
            anchor: str = "start", max_width=None, on_line: bool = False):
        """With max_width, warns when the estimated width exceeds it, and render() checks the measured width.
        on_line=True marks text that is meant to sit on a line (it has its own background), so the check skips it."""
        extra = ""
        if max_width is not None:
            w = text_width(s, size)
            if w > max_width:
                self.warnings.append(f"Possible overflow: \"{s}\" estimated {w:.0f}px > allowed {max_width:.0f}px")
            extra += f' data-maxw="{max_width:.1f}"'
        if on_line:
            extra += ' data-online="1"'
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                        f'fill="{color}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')

    def paragraph(self, x: float, y: float, w: float, s: str, size: float = 13, color: str = C.TEXT, weight: int = 400,
            line_h: float | None = None, max_lines: int | None = None):
        """Text wrapped to width w with wrap(). y is the first baseline. Returns the baseline of the last line.
        Warns when the text needs more than max_lines lines."""
        line_h = line_h or round(size * 1.5)
        lines = wrap(s, w, size)
        if max_lines is not None and len(lines) > max_lines:
            self.warnings.append(f"Too many lines: \"{s}\" needs {len(lines)} lines > {max_lines}")
        for i, ln in enumerate(lines):
            self.text(x, y + i * line_h, ln, size, color, weight, max_width=w)
        return y + (len(lines) - 1) * line_h

    def _desc(self, desc, w, size=12, max_lines=2):
        """Description given as a list of lines, or as a string that is wrapped to w."""
        if isinstance(desc, str):
            lines = wrap(desc, w, size)
            if len(lines) > max_lines:
                self.warnings.append(f"Too many lines: \"{desc}\" needs {len(lines)} lines > {max_lines}")
            return lines
        return list(desc)

    def card(self, x: float, y: float, w: float, h: float, border: str = C.LINE, fill: str = C.CARD):
        """Card with 12px corners and a shadow. The border keeps it distinct where shadows are not rendered."""
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" fill="{fill}" '
                        f'stroke="{border}" stroke-width="1" filter="url(#sh)" data-part="box"/>')

    def line(self, x1: float, y1: float, x2: float, y2: float, color: str = C.LINE, width: float = 1):
        self.out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"/>')

    def arrow(self, x1: float, x2: float, y: float):
        """Right-pointing arrow. Drawn as one path for line and head, without <marker>."""
        self.out.append(f'<path d="M{x1:.1f},{y:.1f} H{x2:.1f} M{x2-6:.1f},{y-6:.1f} L{x2:.1f},{y:.1f} L{x2-6:.1f},{y+6:.1f}" '
                        f'stroke="{C.ARROW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" fill="none" data-part="arrow"/>')

    def arrow_down(self, x: float, y1: float, y2: float):
        self.out.append(f'<path d="M{x:.1f},{y1:.1f} V{y2:.1f} M{x-6:.1f},{y2-6:.1f} L{x:.1f},{y2:.1f} L{x+6:.1f},{y2-6:.1f}" '
                        f'stroke="{C.ARROW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" fill="none" data-part="arrow"/>')

    def pill(self, x: float, y: float, label: str, fill: str = C.PRIMARY, color: str = "#FFFFFF",
            border: str | None = None, h: float = 22, size: float = 12, w: float | None = None):
        """Number or category badge. Without w, the width follows the text. Returns the badge width."""
        if w is None:
            w = round(text_width(label, size) + 24)
        s = f' stroke="{border}" stroke-width="1"' if border else ""
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}"{s} data-part="box"/>')
        self.text(x + w / 2, y + h / 2 + size * 0.36, label, size, color, 600, "middle")
        return w

    def dot(self, x: float, y: float, color: str, r: float = 3.5):
        self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')

    def numbered(self, cx: float, cy: float, n: int, r: float = 12, fill: str = C.PRIMARY):
        self.out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"/>')
        self.text(cx, cy + 5, str(n), 13, "#FFFFFF", 600, "middle")

    def icon(self, name: str, x: float, y: float, size: float = 22, color: str = C.SUB):
        """Icon (a key of ICONS). (x, y) is the top left. The stroke looks 1.75px at any size."""
        k = size / 24
        body = "".join(ICONS[name]).replace("CUR", color)
        self.out.append(f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.4f})" fill="none" stroke="{color}" '
                        f'stroke-width="{1.75 / k:.2f}" stroke-linecap="round" stroke-linejoin="round">{body}</g>')

    def connector(self, x1: float, y1: float, x2: float, y2: float, color: str = C.ARROW, label: str | None = None):
        """Arrow in any direction (head at the end point). label is written small above the midpoint."""
        import math
        if math.hypot(x2 - x1, y2 - y1) < 28:
            self.warnings.append(f"Arrow too short: ({x1:.0f},{y1:.0f})->({x2:.0f},{y2:.0f}) is "
                                 f"{math.hypot(x2 - x1, y2 - y1):.0f}px. Make it at least 28px")
        ang = math.atan2(y2 - y1, x2 - x1)
        hx1 = x2 - 7 * math.cos(ang - 0.6)
        hy1 = y2 - 7 * math.sin(ang - 0.6)
        hx2 = x2 - 7 * math.cos(ang + 0.6)
        hy2 = y2 - 7 * math.sin(ang + 0.6)
        self.out.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} M{hx1:.1f},{hy1:.1f} L{x2:.1f},{y2:.1f} L{hx2:.1f},{hy2:.1f}" '
                        f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none" data-part="arrow"/>')
        if label:
            self.text((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, 12, C.SUB, 400, "middle")

    def titled(self, x: float, y: float, icon: str, title: str, size: float = 15, color: str = C.TEXT,
            icon_color: str = C.SUB, max_width=None):
        """Heading with an icon. y is the text baseline."""
        self.icon(icon, x, y - size + 1 - (22 - size) / 2, 22, icon_color)
        self.text(x + 30, y, title, size, color, 600, max_width=None if max_width is None else max_width - 30)

    # ---- layout ----
    def columns(self, n: int, gap: float = 12, left: float | None = None, right: float | None = None):
        """Split the area inside the side margins into n columns. Returns (width, x of each column)."""
        left = self.M if left is None else left
        right = self.W - self.M if right is None else right
        w = (right - left - gap * (n - 1)) / n
        return w, [left + i * (w + gap) for i in range(n)]

    # ---- composite parts ----
    def header(self, title: str, meta: str | None = None, y: float = 42):
        """Slide heading (20px, 600) and note at top right (12px). The heading states the conclusion."""
        self.text(self.M, y, title, 20, C.TEXT, 600, max_width=self.W - 2 * self.M - (220 if meta else 0))
        if meta:
            self.text(self.W - self.M, y, meta, 12, C.SUB, 400, "end")

    def section(self, y: float, title: str):
        """Row heading (15px, 600)."""
        self.text(self.M, y, title, 15, C.TEXT, 600, max_width=self.W - 2 * self.M)

    def stat(self, x: float, y: float, w: float, label: str, value: str, color: str = C.TEXT, h: float = 58,
            icon: str | None = None):
        """Label and value pair. Value is 16px, 500. With icon, an icon is placed on the right."""
        self.card(x, y, w, h)
        room = w - 2 * self.PAD - (30 if icon else 0)
        self.text(x + self.PAD, y + 22, label, 12, C.SUB, max_width=room)
        self.text(x + self.PAD, y + 45, value, 16, color, 500, max_width=room)
        if icon:
            self.icon(icon, x + w - self.PAD - 22, y + (h - 22) / 2, 22, color if color != C.TEXT else C.SUB)

    def stats(self, y: float, items: Sequence, gap: float = 12):
        """stat cards in one row. items = [(label, value, color) or (label, value, color, icon), ...]"""
        w, xs = self.columns(len(items), gap)
        for x, item in zip(xs, (_as(Stat, i) for i in items)):
            self.stat(x, y, w, item.label, item.value, item.color, icon=item.icon)

    def ratio(self, x: float, y: float, w: float, label: str, value: str, value_color: str, part_label: str,
            fraction: float, fill: str = C.GREEN, track: str = C.ORANGE_BG, h: float = 58):
        """Card showing a total and the share of a part as one bar.
        Total on the left; the part's label and the bar on the right. The bar fill is fraction (0-1)."""
        self.card(x, y, w, h)
        self.text(x + self.PAD, y + 22, label, 12, C.SUB)
        self.text(x + self.PAD, y + 45, value, 16, value_color, 500)
        left = x + self.PAD + max(text_width(value, 16), text_width(label, 12)) + 24
        right = x + w - self.PAD
        self.text(right, y + 22, part_label, 12, C.SUB, 400, "end", max_width=right - left)
        bw = right - left
        self.raw(f'<rect x="{left:.1f}" y="{y + 33:.1f}" width="{bw:.1f}" height="10" rx="5" fill="{track}"/>')
        self.raw(f'<rect x="{left:.1f}" y="{y + 33:.1f}" width="{bw * fraction:.1f}" height="10" rx="5" fill="{fill}"/>')

    def node(self, x: float, y: float, w: float, h: float, icon: str, title: str, sub: str = (),
            accent: str | None = None):
        """Diagram element (person, system, data, etc.). Icon on top, then name and description, centered."""
        color = accent or C.TEXT
        self.card(x, y, w, h, accent or C.LINE, tint(accent))
        self.icon(icon, x + w / 2 - 12, y + 14, 24, accent or C.SUB)
        self.text(x + w / 2, y + 58, title, 13, color, 600, "middle", max_width=w - 16)
        for j, s_ in enumerate(self._desc(sub, w - 16)):
            self.text(x + w / 2, y + 78 + j * 17, s_, 12, C.SUB, 400, "middle", max_width=w - 16)

    def zone(self, x: float, y: float, w: float, h: float, label: str):
        """Frame marking an owner or environment (light fill, dashed). label goes at top left. Put nodes inside."""
        self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" fill="#F1F5F9" '
                 f'stroke="#CBD5E1" stroke-width="1" stroke-dasharray="4 4" data-part="zone"/>')
        self.text(x + 14, y + 19, label, 12, C.SUB, 600, max_width=w - 28)

    def span(self, x1: float, x2: float, y: float, label: str, color: str = C.SUB):
        """Bracket over x1-x2 with a label above, for ranges such as "before the email is sent"."""
        self.raw(f'<path d="M{x1:.1f},{y + 6:.1f} V{y:.1f} H{x2:.1f} V{y + 6:.1f}" stroke="{color}" stroke-width="1.5" '
                 f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        self.text((x1 + x2) / 2, y - 7, label, 12, color, 500, "middle", max_width=x2 - x1)

    def timeline(self, y: float, items: Sequence, gap: float = 16, left: float | None = None,
            right: float | None = None):
        """Events in time order at equal spacing (spacing is not proportional to time).
        items = [(time, heading, [description...], accent or None), ...]. y is the axis position."""
        w, xs = self.columns(len(items), gap, left, right)
        x0 = xs[0]
        x1 = xs[-1] + w
        self.line(x0, y, x1, y, C.LINE, 2)
        for x, (t, title, desc, accent) in zip(xs, (_as(Event, i) for i in items)):
            color = accent or C.TEXT
            self.dot(x + 6, y, accent or C.PRIMARY, 5)
            self.text(x, y - 14, t, 14, color, 600, max_width=w)
            self.text(x, y + 28, title, 13, color, 600, max_width=w)
            for j, d in enumerate(self._desc(desc, w)):
                self.text(x, y + 48 + j * 18, d, 12, C.SUB, max_width=w)
        return w, xs

    # ---- decision diagrams ----
    def box(self, x: float, y: float, w: float, h: float, title: str, sub: str | None = None, fill: str = C.CARD,
            border: str = C.LINE, color: str = C.TEXT, rx=10, size: float = 13, icon: str | None = None):
        """Process step in a decision diagram (rectangle without shadow). Text is centered.
        Without sub, a title wider than the box is wrapped to two lines.
        With icon, the icon sits left of the text and the pair is centered together.
        A box with an accent border (blue, green, or orange) and the default fill gets the light accent background."""
        if fill == C.CARD:
            fill = tint(border)
        self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
                 f'stroke="{border}" stroke-width="1.2" data-part="box"/>')
        if icon:
            room = w - 16 - 30
            tw = min(room, max(text_width(title, size), text_width(sub, 12) if sub else 0))
            gx = x + (w - 30 - tw) / 2
            self.icon(icon, gx, y + (h - 22) / 2, 22, color if color != C.TEXT else C.SUB)
            if sub:
                self.text(gx + 30, y + h / 2 - 3, title, size, color, 600, max_width=room)
                self.text(gx + 30, y + h / 2 + 14, sub, 12, C.SUB, 400, max_width=room)
            else:
                self.text(gx + 30, y + h / 2 + size * 0.36, title, size, color, 600, max_width=room)
            return
        if sub:
            self.text(x + w / 2, y + h / 2 - 3, title, size, color, 600, "middle", max_width=w - 16)
            self.text(x + w / 2, y + h / 2 + 14, sub, 12, C.SUB, 400, "middle", max_width=w - 16)
        else:
            lines = wrap(title, w - 16, size)
            if len(lines) == 2:
                self.text(x + w / 2, y + h / 2 - 3, lines[0], size, color, 600, "middle", max_width=w - 16)
                self.text(x + w / 2, y + h / 2 + 14, lines[1], size, color, 600, "middle", max_width=w - 16)
            else:
                self.text(x + w / 2, y + h / 2 + size * 0.36, title, size, color, 600, "middle", max_width=w - 16)

    def decision(self, x: float, y: float, w: float, h: float, label: str):
        """Decision in a decision diagram ("Has a plan?", etc.). Light blue and rounded, unlike process boxes."""
        self.box(x, y, w, h, label, fill=C.PRIMARY_BG, border=C.PRIMARY, color=C.PRIMARY, rx=h / 2)

    def terminal(self, x: float, y: float, w: float, h: float, label: str, color: str = C.SUB, sub: str | None = None):
        """End of a decision diagram (ACK, NACK, done, etc.). color shows what the outcome means."""
        bg = tint(color, "#F1F5F9")
        self.box(x, y, w, h, label, sub=sub, fill=bg, border=color, color=color if color != C.SUB else C.TEXT,
                 rx=min(h / 2, 14))

    def elbow(self, pts: Sequence[tuple[float, float]], color: str = C.ARROW, width: float = 2):
        """Polyline arrow (head at the end). pts = [(x, y), ...]. Right-angle bends read best.
        Warns when the last segment is under 28px, which squashes the head. Put labels beside the line, not on it."""
        import math
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        if math.hypot(bx - ax, by - ay) < 28:
            self.warnings.append(f"Arrow too short: ({ax:.0f},{ay:.0f})->({bx:.0f},{by:.0f}) is "
                                 f"{math.hypot(bx - ax, by - ay):.0f}px. Make it at least 28px")
        ang = math.atan2(by - ay, bx - ax)
        h1 = (bx - 7 * math.cos(ang - 0.6), by - 7 * math.sin(ang - 0.6))
        h2 = (bx - 7 * math.cos(ang + 0.6), by - 7 * math.sin(ang + 0.6))
        d += f" M{h1[0]:.1f},{h1[1]:.1f} L{bx:.1f},{by:.1f} L{h2[0]:.1f},{h2[1]:.1f}"
        self.raw(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" '
                 f'stroke-linecap="round" stroke-linejoin="round" data-part="arrow"/>')

    def edge_label(self, x: float, y: float, label: str, color: str = C.SUB, bg: str = C.BG):
        """Label for an arrow ("Yes", "No", etc.) with a background fill so it does not sit on the line. y is the center."""
        w = text_width(label, 12) + 10
        self.raw(f'<rect x="{x - w / 2:.1f}" y="{y - 9:.1f}" width="{w:.1f}" height="18" rx="4" fill="{bg}"/>')
        self.text(x, y + 4.3, label, 12, color, 500, "middle", on_line=True)

    # ---- schematics, axes, ranges ----
    def sketch(self, x: float, y: float, w: float, h: float, xlabels: Sequence[str] = (), ylabel: str | None = None,
            note: str = "Schematic (not actual values)"):
        """Frame for a schematic that explains a shape. Draw lines and areas on the returned Sketch in 0-1 coordinates.
        It is not a chart of real data, so note is always shown."""
        self.line(x, y, x, y + h, C.ARROW, 1.2)
        self.line(x, y + h, x + w, y + h, C.ARROW, 1.2)
        if ylabel:
            self.text(x + 6, y + 4, ylabel, 12, C.SUB)
        if note:
            self.text(x + w, y - 8, note, 12, C.SUB, 400, "end")
        n = len(xlabels)
        for i, lb in enumerate(xlabels):
            if not lb:
                continue
            fx = 0 if n == 1 else i / (n - 1)
            anchor = "start" if i == 0 else ("end" if i == n - 1 else "middle")
            self.text(x + fx * w, y + h + 18, lb, 12, C.SUB, 400, anchor)
        return Sketch(self, x, y, w, h)

    def scale(self, x: float, w: float, v0: float, v1: float):
        """Return a function mapping v0-v1 to x-(x+w) (for time-proportional axes, etc.)."""
        return lambda v: x + (v - v0) / (v1 - v0) * w

    def band(self, x1: float, x2: float, y: float, h: float, color: str, label: str | None = None,
            label_color: str | None = None):
        """Band showing a time window or range. color is the band color. label goes to the right of the band."""
        bg = tint(color, "#F1F5F9")
        self.raw(f'<rect x="{x1:.1f}" y="{y:.1f}" width="{max(x2 - x1, 4):.1f}" height="{h}" rx="{min(h / 2, 5)}" '
                 f'fill="{bg}" stroke="{color}" stroke-width="1.2"/>')
        if label:
            self.text(x2 + 8, y + h / 2 + 4.3, label, 12, label_color or C.SUB, 500)

    def range_bar(self, x: float, y: float, w: float, label: str, lo: float, hi: float, vmax: float, value: str,
            color: str = C.PRIMARY, label_w: float = 150, value_w: float = 96):
        """Horizontal bar from minimum to maximum. y is the row center. Use a charting library for precise comparisons."""
        self.text(x, y + 4.5, label, 12.5, C.TEXT, 400, max_width=label_w - 8)
        tx, tw = x + label_w, w - label_w - value_w
        self.raw(f'<rect x="{tx:.1f}" y="{y - 4:.1f}" width="{tw:.1f}" height="8" rx="4" fill="{C.LINE}"/>')
        x1, x2 = tx + lo / vmax * tw, tx + hi / vmax * tw
        self.raw(f'<rect x="{x1:.1f}" y="{y - 4:.1f}" width="{max(x2 - x1, 6):.1f}" height="8" rx="4" fill="{color}"/>')
        self.text(x + w, y + 4.5, value, 12.5, color if color != C.PRIMARY else C.TEXT, 500, "end")

    def chain(self, y: float, items: Sequence, h: float = 104, gap: float = 44):
        """Nodes in one row joined by arrows. items = [(icon, name, [description...], accent or None), ...]"""
        w, xs = self.columns(len(items), gap)
        for i, (x, (icon, title, sub, accent)) in enumerate(zip(xs, (_as(ChainNode, i) for i in items))):
            self.node(x, y, w, h, icon, title, sub, accent)
            if i < len(items) - 1:
                self.connector(x + w + 6, y + h / 2, x + w + gap - 6, y + h / 2)
        return w, xs

    def flow(self, y: float, items: Sequence, h: float = 84, gap: float = 28, pad: float = 16):
        """Boxes in a row joined by arrows.
        items = [(heading, [description line 1, line 2], accent or None), ...]
        A box with an accent gets its border and heading in that color."""
        w, xs = self.columns(len(items), gap)
        for i, (x, (title, desc, accent)) in enumerate(zip(xs, (_as(FlowStep, i) for i in items))):
            self.card(x, y, w, h, accent or C.LINE, tint(accent))
            self.text(x + pad, y + 28, title, 14, accent or C.TEXT, 600, max_width=w - 2 * pad)
            for j, d in enumerate(self._desc(desc, w - 2 * pad)):
                self.text(x + pad, y + 51 + j * 18, d, 12, C.SUB, max_width=w - 2 * pad)
            if i < len(items) - 1:
                self.arrow(x + w + gap / 2 - 7, x + w + gap / 2 + 7, y + h / 2)
        return w, xs

    def bullets(self, x: float, y: float, w: float, items: Sequence, size: float = 13, step: float = 24):
        """Bullet list. y is the baseline of the first line."""
        for j, item in enumerate(items):
            yy = y + j * step
            self.dot(x + 3, yy - size * 0.35, C.ARROW, 2.5)
            self.text(x + 12, yy, item, size, C.TEXT, max_width=w - 12)

    def status(self, x: float, y: float, label: str, color: str):
        """Dot and status label (green for done, gray for not started, orange for in progress)."""
        self.dot(x + 4, y - 4, color)
        self.text(x + 14, y, label, 12, color, 500)

    def legend(self, x: float, y: float, w: float, items: Sequence[tuple[str, str]]):
        """Lay out (label, color) keys in reading order. Return the bottom y."""
        if w <= 16:
            raise ValueError("legend width must leave room for the label")
        left, top = x, y
        bottom = y
        for label, color in items:
            entry_width = 16 + text_width(label, 13)
            if left > x and left + entry_width > x + w:
                left, top = x, bottom + 8
            self.dot(left + 5, top + 9, color, 5)
            bottom = self.paragraph(left + 16, top + 14, w - (left - x) - 16, label) + 4
            left += entry_width + 24
        return bottom

    def callout(self, x: float, y: float, w: float, title: str, body: str,
                color: str = C.PRIMARY, icon: str | None = None):
        """Draw a titled annotation sized to its wrapped text. Return the bottom y."""
        inset = 48 if icon else 16
        width = w - inset - 16
        if width <= 0:
            raise ValueError("callout width must leave room for text")
        titles = wrap(title, width, 15)
        lines = wrap(body, width, 13)
        height = 32 + len(titles) * 22 + len(lines) * 20
        self.card(x, y, w, height, color, tint(color))
        if icon:
            self.icon(icon, x + 16, y + 15, 22, color)
        baseline = y + 29
        for title_line in titles:
            self.text(x + inset, baseline, title_line, 15, C.TEXT, 600, max_width=width)
            baseline += 22
        for body_line in lines:
            self.text(x + inset, baseline, body_line, 13, C.SUB, max_width=width)
            baseline += 20
        return y + height

    def checklist(self, x: float, y: float, w: float, items: Sequence[tuple[str, bool]]):
        """Draw (label, completed) rows with a checkbox. Return the bottom y."""
        if w <= 26:
            raise ValueError("checklist width must leave room for the label")
        bottom = y
        for label, completed in items:
            color = C.GREEN if completed else C.SUB
            self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="16" height="16" rx="3" '
                     f'fill="{tint(color)}" stroke="{color}"/>')
            if completed:
                self.icon("check", x + 2, y + 2, 12, color)
            last = self.paragraph(x + 26, y + 13, w - 26, label)
            bottom = max(y + 16, last + 4)
            y = bottom + 12
        return bottom

    def glossary(self, x: float, y: float, w: float, items: Sequence[tuple[str, str]]):
        """Stack terms above their definitions, wrapping both. Return the bottom y."""
        if w <= 0:
            raise ValueError("glossary width must be positive")
        bottom = y
        for term, definition in items:
            last = self.paragraph(x, y + 15, w, term, 15, C.TEXT, 600)
            bottom = self.paragraph(x, last + 22, w, definition, 13, C.SUB) + 4
            y = bottom + 18
        return bottom

    def table(self, x: float, y: float, w: float, headers: Sequence[str], col_x: Sequence[float], rows: Sequence,
            highlight: Sequence[int] | dict = (), head_h: float = 30, row_h: float = 31,
            row_icons: Sequence | None = None):
        """Table. col_x is the left edge of each column (offset from the table's left edge).
        A cell is a string or (string, color, weight). highlight lists rows with a light blue background, or maps
        row numbers to an accent color ({0: C.ORANGE}) to give each row that color's light background.
        row_icons gives one entry per row: an icon name, (icon name, color), or None. The icon (18px) goes at the
        start of the first column and the first cell moves right to make room."""
        n = len(rows)
        shade = highlight if isinstance(highlight, dict) else {i: C.PRIMARY for i in highlight}
        self.card(x, y, w, head_h + row_h * n)
        self.raw(f'<path d="M{x + 1:.1f},{y + head_h:.1f} V{y + 12:.1f} A11,11 0 0 1 {x + 12:.1f},{y + 1:.1f} '
                 f'H{x + w - 12:.1f} A11,11 0 0 1 {x + w - 1:.1f},{y + 12:.1f} V{y + head_h:.1f} Z" fill="#F1F5F9"/>')
        bounds = list(col_x) + [w]
        for k, hd in enumerate(headers):
            self.text(x + col_x[k], y + head_h / 2 + 4.5, hd, 12, C.SUB, 600)
        for i, row in enumerate(rows):
            ry = y + head_h + i * row_h
            if i in shade:
                bottom = 11 if i == n - 1 else 0
                self.raw(f'<rect x="{x + 1:.1f}" y="{ry:.1f}" width="{w - 2:.1f}" height="{row_h - bottom}" '
                         f'fill="{tint(shade[i], C.PRIMARY_BG)}"/>')
            self.line(x, ry, x + w, ry)
            shift = 0
            if row_icons and row_icons[i]:
                name, icolor = (row_icons[i], C.SUB) if isinstance(row_icons[i], str) else row_icons[i]
                self.icon(name, x + col_x[0], ry + (row_h - 18) / 2, 18, icolor)
                shift = 26
            for k, cell in enumerate(row):
                s, color, weight = (cell, C.TEXT, 400) if isinstance(cell, str) else cell
                dx = shift if k == 0 else 0
                self.text(x + col_x[k] + dx, ry + row_h / 2 + 5, s, 12.5 if k else 13, color, weight,
                          max_width=bounds[k + 1] - col_x[k] - dx - 12)

    def steps(self, x: float, y: float, items: Sequence, step: float = 50):
        """Numbered steps stacked vertically. items = [(heading, description), ...]. y is the center of the first circle."""
        for i, (title, desc) in enumerate(_as(Step, i) for i in items):
            cy = y + i * step
            self.numbered(x + 12, cy, i + 1)
            self.text(x + 34, cy - 1, title, 14, C.TEXT, 600)
            self.text(x + 34, cy + 18, desc, 12, C.SUB)
            if i < len(items) - 1:
                self.line(x + 12, cy + 16, x + 12, cy + step - 16, C.LINE, 2)

    # ---- sequences, rules, action lists ----
    def sequence(self, y: float, actors: Sequence, messages: Sequence, step: float = 30, head_h: float = 44,
            left: float | None = None, right: float | None = None, numbered: bool = True):
        """Sequence diagram. actors = [(key, name, sub or None, accent or None[, icon]), ...] are placed in equal columns
        with a dashed lifeline below each. messages = [(from_key, to_key, label, accent or None), ...] are drawn
        top to bottom, one row per step, with the label centered above the arrow on a background fill.
        With numbered=True, labels are prefixed "1. ", "2. ", and so on.
        Returns (x of each actor by key, y below the last message)."""
        actors = [_as(Actor, a) for a in actors]
        messages = [_as(Message, m) for m in messages]
        n = len(actors)
        w, xs = self.columns(n, 12, left, right)
        cx = {a[0]: x + w / 2 for x, a in zip(xs, actors)}
        bottom = y + head_h + 24 + step * len(messages)
        for x, (key, name, sub, accent, icon) in zip(xs, actors):
            self.box(x, y, w, head_h, name, sub=sub, color=accent or C.TEXT, border=accent or C.LINE, icon=icon)
            self.raw(f'<path d="M{cx[key]:.1f},{y + head_h:.1f} V{bottom:.1f}" stroke="{C.LINE}" '
                     f'stroke-width="1.5" stroke-dasharray="4 4"/>')
        for i, (a, b, label, accent) in enumerate(messages):
            if a == b:
                raise ValueError(f"sequence(): message {i + 1} goes from {a!r} to itself")
            yy = y + head_h + 30 + i * step
            x1, x2 = cx[a], cx[b]
            d = 1 if x2 > x1 else -1
            color = accent or C.ARROW
            self.connector(x1 + 6 * d, yy, x2 - 6 * d, yy, color)
            text = f"{i + 1}. {label}" if numbered else label
            tw = text_width(text, 12)
            mid = (x1 + x2) / 2
            self.raw(f'<rect x="{mid - tw / 2 - 4:.1f}" y="{yy - 19:.1f}" width="{tw + 8:.1f}" height="15" rx="3" '
                     f'fill="{C.BG}"/>')
            self.text(mid, yy - 7, text, 12, accent or C.SUB, 500 if accent else 400, "middle",
                      max_width=self.W - 2 * self.M, on_line=True)
        return cx, bottom

    def rule_row(self, x: float, y: float, w: float, cond: str, result: str, cond_sub: str | None = None,
            result_sub: str | None = None, color: str = C.PRIMARY, label: str = "Yes", split: float = 0.42,
            h: float = 64, cond_icon: str | None = None, result_icon: str | None = None):
        """One "if this, then that" row: a card with the condition, an arrow with a label, and a card with the
        result in the accent color. split is the share of w given to the condition card. cond_icon and result_icon
        put an icon before each title. Returns y below the row."""
        gap = max(64, text_width(label, 12) + 40)
        cw = (w - gap) * split
        rw = w - gap - cw
        for cx_, cww, title, sub, accent, icon in [(x, cw, cond, cond_sub, None, cond_icon),
                                                   (x + cw + gap, rw, result, result_sub, color, result_icon)]:
            self.card(cx_, y, cww, h, accent or C.LINE, tint(accent))
            ty = y + (27 if sub else h / 2 + 5)
            if icon:
                self.titled(cx_ + self.PAD, ty, icon, title, 14, accent or C.TEXT, accent or C.SUB,
                            max_width=cww - 2 * self.PAD)
            else:
                self.text(cx_ + self.PAD, ty, title, 14, accent or C.TEXT, 600, max_width=cww - 2 * self.PAD)
            if sub:
                self.text(cx_ + self.PAD, y + 48, sub, 12, C.SUB, max_width=cww - 2 * self.PAD)
        self.connector(x + cw + 8, y + h / 2, x + cw + gap - 8, y + h / 2, label=label)
        return y + h

    def action_list(self, y: float, items: Sequence, x: float | None = None, w: float | None = None, h: float = 46,
            gap: float = 6, title_w: float | None = None):
        """Rows of follow-up actions: title, description, and status.
        items = [(title, description, status, status_color), ...]. title_w is the width of the title column
        (by default the widest title plus 40px). Returns y below the last row."""
        items = [_as(Action, i) for i in items]
        x = self.M if x is None else x
        w = self.W - 2 * self.M if w is None else w
        if title_w is None:
            title_w = max(text_width(t, 14) for t, *_ in items) + 40 + self.PAD
        status_w = max(text_width(st, 12) for _, _, st, _ in items) + 14 + self.PAD
        for i, (title, desc, st, color) in enumerate(items):
            ry = y + i * (h + gap)
            self.card(x, ry, w, h)
            self.text(x + self.PAD, ry + h / 2 + 5, title, 14, C.TEXT, 600, max_width=title_w - self.PAD - 12)
            self.text(x + title_w, ry + h / 2 + 5, desc, 12.5, C.SUB,
                      max_width=w - title_w - status_w - 16)
            self.status(x + w - status_w, ry + h / 2 + 5, st, color)
        return y + len(items) * (h + gap) - gap

    # ---- swimlanes, before/after, trees, roadmaps ----
    def swimlane(self, y: float, lanes: Sequence, steps: Sequence, edges: Sequence | None = None,
            cols: int | None = None, lane_h: float = 88, label_w: float | None = None, gap: float = 72,
            box_h: float = 48):
        """Swimlane diagram. lanes = [(key, name), ...] are horizontal bands, one per owner.
        steps = [(lane_key, col, title, accent or None), ...] place a box in a lane at column col (0-based).
        edges = [(i, j, label or None), ...] join steps by index; by default each step joins the next.
        label_w defaults to the widest lane name plus 40px. Returns y below the last lane."""
        lanes = [_as(Lane, ln) for ln in lanes]
        steps = [_as(LaneStep, st) for st in steps]
        cols = cols or max(st.col for st in steps) + 1
        if label_w is None:
            label_w = max(text_width(name, 13) for _, name in lanes) + 40
        x0 = self.M + label_w
        col_w = (self.W - self.M - x0) / cols
        bw = col_w - gap
        row = {key: i for i, (key, _) in enumerate(lanes)}
        for i, (key, name) in enumerate(lanes):
            ly = y + i * lane_h
            fill = "#F1F5F9" if i % 2 == 0 else C.BG
            self.raw(f'<rect x="{self.M:.1f}" y="{ly:.1f}" width="{self.W - 2 * self.M:.1f}" height="{lane_h}" '
                     f'fill="{fill}"/>')
            self.text(self.M + 14, ly + lane_h / 2 + 5, name, 13, C.TEXT, 600, max_width=label_w - 24)
        self.line(x0, y, x0, y + len(lanes) * lane_h, C.LINE, 1)
        boxes = []
        for lane, col, title, accent, icon in steps:
            bx = x0 + col * col_w + gap / 2
            by = y + row[lane] * lane_h + (lane_h - box_h) / 2
            self.box(bx, by, bw, box_h, title, color=accent or C.TEXT, border=accent or C.LINE, icon=icon)
            boxes.append((bx, by))
        if edges is None:
            edges = [(i, i + 1, None) for i in range(len(steps) - 1)]
        for i, j, label in edges:
            (ax, ay), (bx, by) = boxes[i], boxes[j]
            ca, cb = steps[i][1], steps[j][1]
            if ay == by:
                d = 1 if bx > ax else -1
                x1, x2 = (ax + bw, bx) if d > 0 else (ax, bx + bw)
                self.connector(x1 + 6 * d, ay + box_h / 2, x2 - 6 * d, by + box_h / 2)
                if label:
                    self.edge_label((x1 + x2) / 2, ay + box_h / 2 - 16, label)
            elif ca == cb:
                d = 1 if by > ay else -1
                y1, y2 = (ay + box_h, by) if d > 0 else (ay, by + box_h)
                self.elbow([(ax + bw / 2, y1 + 4 * d), (bx + bw / 2, y2 - 4 * d)])
                if label:
                    self.edge_label(ax + bw / 2 + 8 + text_width(label, 12) / 2, (y1 + y2) / 2, label)
            else:
                d = 1 if bx > ax else -1
                sx = ax + bw if d > 0 else ax
                ex = bx if d > 0 else bx + bw
                mx = (sx + ex) / 2
                self.elbow([(sx + 4 * d, ay + box_h / 2), (mx, ay + box_h / 2), (mx, by + box_h / 2),
                            (ex - 6 * d, by + box_h / 2)])
                if label:
                    self.edge_label(mx, (ay + by + box_h) / 2, label)
        return y + len(lanes) * lane_h

    def before_after(self, y: float, before: Sequence, after: Sequence, titles: Sequence[str] = ("Before", "After"),
            h: float | None = None, gap: float = 64, step: float = 26, icons: Sequence | None = None):
        """Two cards side by side with an arrow between them. before and after are lists of lines; a line given as
        (text, True) is a changed line and is colored (orange before, green after). icons = (before icon, after
        icon) puts an icon before each title, in the card's accent color. Returns y below the cards."""
        w = (self.W - 2 * self.M - gap) / 2
        n = max(len(before), len(after))
        h = h or 56 + n * step
        for k, (x, title, items, color) in enumerate([(self.M, titles[0], before, C.ORANGE),
                                                       (self.M + w + gap, titles[1], after, C.GREEN)]):
            self.card(x, y, w, h)
            if icons and icons[k]:
                self.titled(x + self.PAD, y + 30, icons[k], title, 15, C.TEXT, color, max_width=w - 2 * self.PAD)
            else:
                self.text(x + self.PAD, y + 30, title, 15, C.TEXT, 600, max_width=w - 2 * self.PAD)
            for i, item in enumerate(items):
                text, changed = (item, False) if isinstance(item, str) else item
                yy = y + 60 + i * step
                self.dot(x + self.PAD + 3, yy - 4.5, color if changed else C.ARROW, 3 if changed else 2.5)
                self.text(x + self.PAD + 14, yy, text, 13, color if changed else C.TEXT, 500 if changed else 400,
                          max_width=w - 2 * self.PAD - 14)
        self.connector(self.M + w + 14, y + h / 2, self.M + w + gap - 14, y + h / 2)
        return y + h

    def tree(self, y: float, root: TreeNode | tuple, box_w: float | None = None, box_h: float = 52,
            level_gap: float = 40, gap: float = 16, left: float | None = None, right: float | None = None):
        """Hierarchy such as an org chart. root = (title, sub or None, [children...], accent or None[, icon]),
        where each child has the same shape. Leaves are spread evenly; a parent is centered over its children.
        Returns y below the deepest level."""
        left = self.M if left is None else left
        right = self.W - self.M if right is None else right

        def leaves(nd):
            kids = _as(TreeNode, nd).children
            return 1 if not kids else sum(leaves(c) for c in kids)

        def depth(nd):
            return 1 + max((depth(c) for c in _as(TreeNode, nd).children), default=0)

        n = leaves(root)
        slot = (right - left) / n
        bw = box_w or min(180, slot - gap)
        if bw > slot - gap:
            self.warnings.append(f"tree(): boxes of {bw:.0f}px do not fit {n} leaves in {right - left:.0f}px")

        def place(nd, lvl, first):
            k = leaves(nd)
            cx = left + (first + k / 2) * slot
            by = y + lvl * (box_h + level_gap)
            title, sub, kids, accent, icon = _as(TreeNode, nd)
            self.box(cx - bw / 2, by, bw, box_h, title, sub=sub, color=accent or C.TEXT, border=accent or C.LINE,
                     icon=icon)
            if kids:
                mid = by + box_h + level_gap / 2
                xs, f = [], first
                for c in kids:
                    xs.append(place(c, lvl + 1, f))
                    f += leaves(c)
                d = (f"M{cx:.1f},{by + box_h:.1f} V{mid:.1f} M{min(xs):.1f},{mid:.1f} H{max(xs):.1f} " +
                     " ".join(f"M{x:.1f},{mid:.1f} V{mid + level_gap / 2:.1f}" for x in xs))
                self.raw(f'<path d="{d}" stroke="{C.ARROW}" stroke-width="1.5" fill="none" data-part="line"/>')
            return cx

        place(root, 0, 0)
        return y + depth(root) * (box_h + level_gap) - level_gap

    def cycle(self, cx: float, cy: float, radius: float, stages: Sequence[str], center: str,
              highlight: int | None = None):
        """Clockwise ring of arrow segments, starting at twelve o'clock. highlight is a zero-based stage."""
        import math
        if not 3 <= len(stages) <= 6 or radius < 100:
            raise ValueError("cycle needs 3–6 stages and a radius of at least 100")
        if highlight is not None and not 0 <= highlight < len(stages):
            raise ValueError("cycle highlight must refer to a stage")
        inner = radius * 0.51
        middle = (radius + inner) / 2
        sweep = math.tau / len(stages)
        gap = 5 / inner
        tip = min(0.18, sweep / 5)

        def point(r, angle):
            return f"{cx + r * math.cos(angle):.2f},{cy + r * math.sin(angle):.2f}"

        for index, label in enumerate(stages):
            angle = index * sweep - math.pi / 2
            start = angle - sweep / 2 + gap
            end = start + sweep - gap
            path = (f"M{point(radius, start)} A{radius},{radius} 0 0 1 {point(radius, end)} "
                    f"L{point(middle, end + tip)} L{point(inner, end)} "
                    f"A{inner},{inner} 0 0 0 {point(inner, start)} L{point(middle, start + tip)} Z")
            selected = index == highlight
            fill = C.PRIMARY if selected else C.PRIMARY_BG
            self.raw(f'<path d="{path}" fill="{fill}" stroke="{C.PRIMARY}" stroke-width="1.2" '
                     'stroke-linejoin="round"/>')
            lx = cx + middle * math.cos(angle)
            ly = cy + middle * math.sin(angle)
            self.text(lx, ly - 5, str(index + 1), 12, C.CARD if selected else C.PRIMARY, 600, "middle")
            self.text(lx, ly + 15, label, 15, C.CARD if selected else C.TEXT, 600, "middle",
                      max_width=radius - inner - 8)
        self.text(cx, cy + 6, center, 18, C.TEXT, 600, "middle", max_width=inner * 1.8)
        return cy + radius

    def card_cycle(self, cx: float, cy: float, radius: float, stages: Sequence[str], center: str,
                   card_w: float = 138, highlight: int | None = None):
        """Place rounded cards along a clockwise circular path. Return the lowest card edge."""
        import math
        if not 3 <= len(stages) <= 6 or card_w <= 24 or radius <= 0:
            raise ValueError("card_cycle needs 3–6 stages, positive radius and card width above 24")
        if highlight is not None and not 0 <= highlight < len(stages):
            raise ValueError("card_cycle highlight must refer to a stage")
        wrapped = [wrap(label, card_w - 16, 15) for label in stages]
        card_h = max(52, 20 + 20 * max(map(len, wrapped)))
        sweep = math.tau / len(stages)
        # Leave enough space between adjacent cards for a visible shaft and arrowhead.
        if 2 * radius * math.sin(sweep / 2) < math.hypot(card_w, card_h) + 28:
            raise ValueError("increase the radius or reduce card_w to leave room for arrows")

        def point(angle):
            return cx + radius * math.cos(angle), cy + radius * math.sin(angle)

        def edge_angle(angle, direction):
            # Find where the arc exits the card's bounding rectangle plus a small gap.
            x, y = point(angle)
            lo, hi = 0., sweep
            for _ in range(18):
                mid = (lo + hi) / 2
                px, py = point(angle + direction * mid)
                if abs(px - x) < card_w / 2 + 6 and abs(py - y) < card_h / 2 + 6:
                    lo = mid
                else:
                    hi = mid
            return angle + direction * hi

        bottom = cy
        for i, lines in enumerate(wrapped):
            angle = i * sweep - math.pi / 2
            x, y = point(angle)
            sx, sy = point(edge_angle(angle, 1))
            end = edge_angle(angle + sweep, -1)
            ex, ey = point(end)
            # The arrowhead follows the tangent at the end of the arc.
            bx, by = ex + 8 * math.sin(end), ey - 8 * math.cos(end)
            dx, dy = 4 * math.cos(end), 4 * math.sin(end)
            path = (f"M{sx:.2f},{sy:.2f} A{radius},{radius} 0 0 1 {ex:.2f},{ey:.2f} "
                    f"M{bx + dx:.2f},{by + dy:.2f} L{ex:.2f},{ey:.2f} L{bx - dx:.2f},{by - dy:.2f}")
            self.raw(f'<path d="{path}" fill="none" stroke="{C.PRIMARY}" stroke-width="1.7" '
                     'stroke-linecap="round" stroke-linejoin="round" data-part="arrow"/>')
            border = C.PRIMARY if i == highlight else C.LINE
            self.card(x - card_w / 2, y - card_h / 2, card_w, card_h, border, tint(border))
            baseline = y + 5 - (len(lines) - 1) * 10
            for row, line in enumerate(lines):
                self.text(x, baseline + row * 20, line, 15, C.TEXT, 600, "middle", max_width=card_w - 16)
            bottom = max(bottom, y + card_h / 2)
        self.text(cx, cy + 6, center, 18, C.TEXT, 600, "middle",
                  max_width=2 * radius - math.hypot(card_w, card_h) - 12)
        return bottom

    def funnel(self, x: float, y: float, w: float, stages: Sequence[str]):
        """Draw progressively narrower bands for qualitative selection stages."""
        if not stages or w < 96:
            raise ValueError("funnel needs stages and enough width for its final band")
        taper = 0.24 * w / len(stages)
        for index, stage in enumerate(stages):
            left = x + index * taper
            right = x + w - index * taper
            room = right - left - 2 * taper - 16
            lines = wrap(stage, room, 15)
            h = 26 + 20 * len(lines)
            points = f"{left},{y} {right},{y} {right-taper},{y+h} {left+taper},{y+h}"
            final = index == len(stages) - 1
            self.raw(f'<polygon points="{points}" fill="{C.PRIMARY_BG if final else C.CARD}" '
                     f'stroke="{C.PRIMARY if final else C.LINE}"/>')
            for row, line in enumerate(lines):
                self.text(x + w / 2, y + 28 + row * 20, line, 15, C.TEXT, 600, "middle", max_width=room)
            y += h + 6
        return y - 6

    def milestones(self, x: float, y: float, w: float, items: Sequence[tuple[str, str]]):
        """Mark each decision on a vertical rail with its exit criterion."""
        if w <= 48:
            raise ValueError("milestones width must leave room for text")
        last_marker = None
        bottom = y
        for title, criterion in items:
            marker = y + 10
            if last_marker is not None:
                self.line(x + 8, last_marker + 8, x + 8, marker - 8, C.ARROW)
            self.raw(f'<path d="M{x+8},{marker-7} l7,7 -7,7 -7,-7 Z" fill="{C.PRIMARY_BG}" stroke="{C.PRIMARY}"/>')
            last = self.paragraph(x + 32, y + 15, w - 32, title, 15, C.TEXT, 600)
            bottom = self.paragraph(x + 32, last + 22, w - 32, criterion, 13, C.SUB) + 5
            last_marker, y = marker, bottom + 24
        return bottom

    def hub_spoke(self, cx: float, cy: float, radius: float, hub: str, spokes: Sequence[str], card_w: float = 120):
        """Connect peer cards to a central subject, without implying order or direction."""
        import math
        if not 2 <= len(spokes) <= 6 or card_w <= 24:
            raise ValueError("hub_spoke needs 2–6 spokes and space for labels")
        if radius < math.hypot(card_w, 56) + 12:
            raise ValueError("increase the radius to separate the hub and spoke cards")
        nodes = []
        for index, label in enumerate(spokes):
            angle = index * math.tau / len(spokes) - math.pi / 2
            dx, dy = math.cos(angle), math.sin(angle)
            offset = min(card_w / (2 * max(abs(dx), 1e-9)), 28 / max(abs(dy), 1e-9))
            self.line(cx + dx * offset, cy + dy * offset,
                      cx + dx * (radius - offset), cy + dy * (radius - offset), C.ARROW)
            nodes.append((cx + radius * dx, cy + radius * dy, label))
        self.box(cx - card_w / 2, cy - 28, card_w, 56, hub, border=C.PRIMARY, size=15)
        for x, y, label in nodes:
            self.box(x - card_w / 2, y - 28, card_w, 56, label, size=14)
        return max(y for _, y, _ in nodes) + 28

    def kanban(self, x: float, y: float, w: float, columns: Sequence[tuple[str, Sequence[str]]]):
        """Group task cards under status headings. Empty columns retain their heading."""
        if not columns:
            raise ValueError("kanban needs a status column")
        stride = (w + 16) / len(columns)
        width = stride - 16
        if width <= 32:
            raise ValueError("increase the width for the status columns")
        top = max(self.paragraph(x + i * stride, y + 16, width, title, 15, C.TEXT, 600)
                  for i, (title, _) in enumerate(columns)) + 14
        bottom = top
        for i, (_, tasks) in enumerate(columns):
            left = x + i * stride
            self.line(left, top, left + width, top, C.PRIMARY, 2)
            row = top + 12
            for task in tasks:
                h = 26 + 20 * len(wrap(task, width - 24))
                self.card(left, row, width, h)
                self.paragraph(left + 12, row + 26, width - 24, task, line_h=20)
                bottom = max(bottom, row + h)
                row += h + 8
        return bottom

    def staircase(self, x: float, y: float, w: float, levels: Sequence[tuple[str, str]]):
        """Show cumulative capabilities on ascending steps. y is the top of the highest step."""
        if not levels:
            raise ValueError("staircase needs a level")
        stride = w / len(levels)
        room = stride - 28
        if room <= 0:
            raise ValueError("increase the width for the step labels")
        rise = 28
        content_h = max(36 + 22 * len(wrap(title, room, 15)) + 20 * len(wrap(body, room))
                        for title, body in levels)
        baseline = y + (len(levels) - 1) * rise + content_h
        for i, (title, body) in enumerate(levels):
            left = x + i * stride
            top = y + (len(levels) - 1 - i) * rise
            self.card(left, top, stride - 4, baseline - top, C.LINE, C.PRIMARY_BG)
            last = self.paragraph(left + 12, top + 27, room, title, 15, C.TEXT, 600)
            self.paragraph(left + 12, last + 24, room, body, 13, C.SUB)
        return baseline

    def matrix(self, x: float, y: float, w: float, columns: Sequence[str],
               rows: Sequence[tuple[str, Sequence[str]]], label_w: float = 110):
        """Map row and column categories to text cells. Wrap each row to fit its tallest cell."""
        gap = 8
        if not columns or any(len(cells) != len(columns) for _, cells in rows):
            raise ValueError("matrix needs a column heading for each cell")
        cell_w = (w - label_w) / len(columns) - gap
        if min(cell_w, label_w) <= 24:
            raise ValueError("matrix width must leave room for labels and cells")
        lefts = [x + label_w + gap + i * (cell_w + gap) for i in range(len(columns))]
        bottom = max(self.paragraph(left + 12, y + 15, cell_w - 24, title, 14, C.TEXT, 600)
                     for left, title in zip(lefts, columns)) + 6
        for label, cells in rows:
            top = bottom + gap
            line_count = max([len(wrap(label, label_w - 24, 14))] +
                             [len(wrap(cell, cell_w - 24, 13)) for cell in cells])
            height = 30 + max(0, line_count - 1) * 21
            self.paragraph(x + 12, top + 20, label_w - 24, label, 14, C.TEXT, 600, line_h=21)
            for left, cell in zip(lefts, cells):
                self.card(left, top, cell_w, height)
                self.paragraph(left + 12, top + 20, cell_w - 24, cell, line_h=21)
            bottom = top + height
        return bottom

    def layer_stack(self, x: float, y: float, w: float, layers: Sequence[tuple[str, str]],
                    label_w: float = 140):
        """Stack (layer name, responsibility) bands from top to bottom. Return the bottom y."""
        body_w = w - label_w - 32
        if body_w <= 0 or label_w <= 32:
            raise ValueError("layer_stack width must leave room for both columns")
        bottom = y
        for label, body in layers:
            lines = max(len(wrap(label, label_w - 32, 15)), len(wrap(body, body_w, 13)))
            height = 40 + max(0, lines - 1) * 22
            self.card(x, y, w, height)
            self.line(x + label_w, y + 9, x + label_w, y + height - 9)
            self.paragraph(x + 16, y + 25, label_w - 32, label, 15, C.TEXT, 600, line_h=22)
            self.paragraph(x + label_w + 16, y + 25, body_w, body, line_h=22)
            bottom = y + height
            y = bottom + 8
        return bottom

    def roadmap(self, y: float, periods: Sequence[str], rows: Sequence, label_w: float = 150, row_h: float = 40,
            bar_h: float = 24):
        """Roadmap. periods = ["Q1", "Q2", ...] are equal columns. rows = [(name, [(start, end, label, color), ...]),
        ...] where start and end are in period units (0 is the start of the first period, 1.5 is the middle of the
        second). The label goes inside the bar when it fits, otherwise to its right. Returns y below the last row."""
        x0, x1 = self.M + label_w, self.W - self.M
        f = self.scale(x0, x1 - x0, 0, len(periods))
        top = y + 28
        for i, p in enumerate(periods):
            self.text((f(i) + f(i + 1)) / 2, y + 14, p, 12, C.SUB, 500, "middle", max_width=f(1) - f(0) - 8)
            self.line(f(i), top, f(i), top + len(rows) * row_h, C.LINE, 1)
        self.line(f(len(periods)), top, f(len(periods)), top + len(rows) * row_h, C.LINE, 1)
        for r, (name, bars) in enumerate(_as(RoadmapRow, row) for row in rows):
            ry = top + r * row_h
            self.line(self.M, ry, x1, ry, C.LINE, 1)
            self.text(self.M, ry + row_h / 2 + 5, name, 13, C.TEXT, 600, max_width=label_w - 12)
            for start, end, label, color in (_as(Bar, b) for b in bars):
                bx1, bx2 = f(start) + 3, f(end) - 3
                bg = tint(color, "#F1F5F9")
                by = ry + (row_h - bar_h) / 2
                self.raw(f'<rect x="{bx1:.1f}" y="{by:.1f}" width="{bx2 - bx1:.1f}" height="{bar_h}" rx="6" '
                         f'fill="{bg}" stroke="{color}" stroke-width="1.2" data-part="box"/>')
                if text_width(label, 12) <= bx2 - bx1 - 16:
                    self.text(bx1 + 8, by + bar_h / 2 + 4.3, label, 12, color if color != C.SUB else C.TEXT, 500,
                              max_width=bx2 - bx1 - 16)
                else:
                    self.text(bx2 + 8, by + bar_h / 2 + 4.3, label, 12, C.SUB, 500, max_width=x1 - bx2 - 8)
        self.line(self.M, top + len(rows) * row_h, x1, top + len(rows) * row_h, C.LINE, 1)
        return top + len(rows) * row_h

    # ---- output ----
    def save(self, path: str, quiet: bool = False):
        """Write the SVG and print the estimate-based warnings (unless quiet)."""
        svg = "\n".join(self.out + ["</svg>"]) + "\n"
        if self.theme:
            swap = {getattr(C, k).upper(): v for k, v in self.theme.items()}
            svg = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: swap.get(m.group(0).upper(), m.group(0)), svg)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        if not quiet:
            for w in self.warnings:
                print("WARN", w, file=sys.stderr)
        return path

    def render(self, png_path: str, svg_path: str | None = None, scale: float = 2, check_layout: bool = True):
        """Save the SVG (next to the PNG unless svg_path is given), render the PNG, and run check().
        Problems found by check() are printed and kept in self.issues."""
        svg_path = svg_path or os.path.splitext(png_path)[0] + ".svg"
        self.save(svg_path, quiet=True)
        png = render(svg_path, png_path, scale)
        self.issues = check(svg_path) if check_layout else []
        # The measured check replaces the estimated overflow warnings; other warnings are still printed.
        for w in self.warnings:
            if not (check_layout and w.startswith("Possible overflow")):
                print("WARN", w, file=sys.stderr)
        for i in self.issues:
            print("CHECK", i, file=sys.stderr)
        return png


class Sketch:
    """Schematic returned by Slide.sketch(). (0, 0) is bottom left, (1, 1) is top right."""

    def __init__(self, slide, x: float, y: float, w: float, h: float):
        self.s, self.x, self.y, self.w, self.h = slide, x, y, w, h

    def p(self, fx: float, fy: float):
        return self.x + fx * self.w, self.y + (1 - fy) * self.h

    def line(self, pts: Sequence[tuple[float, float]], color: str = C.PRIMARY, width: float = 2.5, dash: bool = False):
        d = "M" + " L".join("{:.1f},{:.1f}".format(*self.p(fx, fy)) for fx, fy in pts)
        da = ' stroke-dasharray="6 5"' if dash else ""
        self.s.raw(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" '
                   f'stroke-linecap="round" stroke-linejoin="round"{da} data-part="line"/>')

    def area(self, pts: Sequence[tuple[float, float]], color: str, opacity=0.18):
        d = "M" + " L".join("{:.1f},{:.1f}".format(*self.p(fx, fy)) for fx, fy in pts) + " Z"
        self.s.raw(f'<path d="{d}" fill="{color}" fill-opacity="{opacity}" stroke="none" data-part="area"/>')

    def label(self, fx: float, fy: float, text: str, color: str = C.SUB, anchor: str = "start", size: float = 12,
            weight: int = 500):
        px, py = self.p(fx, fy)
        self.s.text(px, py, text, size, color, weight, anchor)


def render(svg_path: str, png_path: str, scale: float = 2):
    """Render to PNG with a headless Chrome-family browser. The size is read from the SVG width/height."""
    with open(svg_path, encoding="utf-8") as f:
        head = f.read(2000)
    w = int(float(re.search(r'width="([\d.]+)"', head).group(1)))
    h = int(float(re.search(r'height="([\d.]+)"', head).group(1)))
    svg_abs, png_abs = os.path.abspath(svg_path), os.path.abspath(png_path)
    if os.path.exists(png_abs):
        os.remove(png_abs)
    subprocess.run(_browser_cmd("--hide-scrollbars", f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                                f"--screenshot={png_abs}", pathlib.Path(svg_abs).as_uri()),
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return png_abs


# Every problem check() reports starts with one of these kinds followed by ": ". The kinds are part of the
# public API; the text after the colon is not.
CHECK_KINDS = (
    "Overflow", "Outside the canvas", "Crosses the edge of a box", "Overlapping text",
    "Arrow crosses text", "Line crosses text", "Arrow touches text", "Line touches text",
    "Arrow enters a box", "Filled area covers text",
)

# Runs in the browser. Collects layout problems as strings into the element #out.
_CHECK_JS = r"""
document.fonts.ready.then(() => {
  const svg = document.querySelector('svg');
  const W = +svg.getAttribute('width'), H = +svg.getAttribute('height');
  const out = [];
  const r = b => ({x1: b.x, y1: b.y, x2: b.x + b.width, y2: b.y + b.height});
  const name = t => JSON.stringify(t.textContent.length > 40 ? t.textContent.slice(0, 40) + '…' : t.textContent);
  // Horizontal extent is measured. Vertical extent comes from the baseline and font size (0.85em above, 0.18em
  // below) because getBBox() height is the font's line height, which differs widely between fonts.
  const glyphs = t => {
    const bb = t.getBBox(), size = +t.getAttribute('font-size') || 13, base = t.y.baseVal[0].value;
    return {x1: bb.x, x2: bb.x + bb.width, y1: base - 0.85 * size, y2: base + 0.18 * size};
  };
  const texts = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim()).map(t => ({t, b: glyphs(t)}));
  const boxes = [...svg.querySelectorAll('[data-part="box"]')].map(e => r(e.getBBox()));
  const arrows = [...svg.querySelectorAll('[data-part="arrow"]')];
  const lines = [...svg.querySelectorAll('[data-part="arrow"], [data-part="line"]')];
  const samples = el => { const n = el.getTotalLength(), p = []; for (let d = 0; d <= n; d += 2) p.push(el.getPointAtLength(d)); return p; };
  const inter = (a, b, m) => a.x1 + m < b.x2 && b.x1 + m < a.x2 && a.y1 + m < b.y2 && b.y1 + m < a.y2;
  const inside = (a, b) => a.x1 >= b.x1 && a.x2 <= b.x2 && a.y1 >= b.y1 && a.y2 <= b.y2;
  for (const {t, b} of texts) {
    const maxw = t.getAttribute('data-maxw');
    const w = t.getComputedTextLength();
    if (maxw !== null && w > +maxw + 0.5)
      out.push(`Overflow: ${name(t)} is ${w.toFixed(0)}px > allowed ${(+maxw).toFixed(0)}px`);
    if (b.x1 < 0 || b.y1 < 0 || b.x2 > W || b.y2 > H)
      out.push(`Outside the canvas: ${name(t)}`);
    for (const c of boxes) {
      if (inter(b, c, 0) && !inside(b, c))
        out.push(`Crosses the edge of a box: ${name(t)}`);
    }
  }
  for (let i = 0; i < texts.length; i++)
    for (let j = i + 1; j < texts.length; j++)
      if (inter(texts[i].b, texts[j].b, 1))
        out.push(`Overlapping text: ${name(texts[i].t)} and ${name(texts[j].t)}`);
  for (const a of lines) {
    const pts = samples(a);
    const what = a.getAttribute('data-part') === 'arrow' ? 'Arrow' : 'Line';
    for (const {t, b} of texts) {
      if (t.getAttribute('data-online')) continue;
      if (pts.some(p => p.x > b.x1 + 1 && p.x < b.x2 - 1 && p.y > b.y1 + 1 && p.y < b.y2 - 1))
        out.push(`${what} crosses text: ${name(t)}`);
      else if (pts.some(p => p.x > b.x1 - 2 && p.x < b.x2 + 2 && p.y > b.y1 - 2 && p.y < b.y2 + 2))
        out.push(`${what} touches text: ${name(t)}`);
    }
  }
  for (const a of svg.querySelectorAll('[data-part="area"]')) {
    for (const {t, b} of texts) {
      const probe = [[b.x1 + 1, b.y1 + 1], [b.x2 - 1, b.y1 + 1], [b.x1 + 1, b.y2 - 1], [b.x2 - 1, b.y2 - 1],
                     [(b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2]];
      if (probe.some(([x, y]) => a.isPointInFill(new DOMPoint(x, y))))
        out.push(`Filled area covers text: ${name(t)}`);
    }
  }
  for (const a of arrows) {
    const pts = samples(a);
    for (const c of boxes) {
      if (pts.some(p => p.x > c.x1 + 3 && p.x < c.x2 - 3 && p.y > c.y1 + 3 && p.y < c.y2 - 3)
          && !pts.every(p => p.x >= c.x1 && p.x <= c.x2 && p.y >= c.y1 && p.y <= c.y2))
        out.push(`Arrow enters a box: the box at (${c.x1.toFixed(0)},${c.y1.toFixed(0)})`);
    }
  }
  document.getElementById('out').textContent = '@@CHECK@@' + JSON.stringify([...new Set(out)]) + '@@END@@';
});
"""


def check(svg_path: str):
    """Open the SVG in a headless Chrome-family browser and return layout problems found with the real fonts:
    text wider than its max_width, text outside the canvas or across the edge of a card or box, overlapping text,
    lines or arrows that cross or touch text, arrows that enter a box, and filled areas over text.
    An empty list means no problems were found."""
    with open(svg_path, encoding="utf-8") as f:
        svg = f.read()
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "check.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write('<!doctype html><meta charset="utf-8"><body style="margin:0">' + svg +
                    '<pre id="out"></pre><script>' + _CHECK_JS + "</script></body>")
        res = subprocess.run(_browser_cmd("--virtual-time-budget=5000", "--dump-dom", pathlib.Path(page).as_uri()),
                             check=True, capture_output=True, text=True, encoding="utf-8")
    m = re.search(r"@@CHECK@@(.*?)@@END@@", res.stdout, re.S)
    if not m:
        raise RuntimeError("check() got no result from the browser")
    import html
    import json
    return json.loads(html.unescape(m.group(1)))


def catalog(png_path: str):
    """Render all icons to a PNG. Check shapes with this after adding or changing an icon."""
    names = list(ICONS)
    cols = 7
    rows = (len(names) + cols - 1) // cols
    s = Slide("Icon catalog", "Catalog of svgparts icons", width=cols * 120 + 48, height=rows * 96 + 48)
    for i, name in enumerate(names):
        x = 24 + (i % cols) * 120
        y = 24 + (i // cols) * 96
        s.card(x + 4, y + 4, 112, 88)
        s.icon(name, x + 60 - 16, y + 18, 32, C.TEXT)
        s.text(x + 60, y + 76, name, 12, C.SUB, 400, "middle")
    svg = os.path.splitext(png_path)[0] + ".svg"
    s.save(svg)
    return render(svg, png_path)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "render":
        print(render(sys.argv[2], sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == "check":
        problems = check(sys.argv[2])
        for p in problems:
            print("CHECK", p)
        sys.exit(1 if problems else 0)
    elif len(sys.argv) == 3 and sys.argv[1] == "icons":
        print(catalog(sys.argv[2]))
    else:
        print("usage: svgparts.py render in.svg out.png | svgparts.py check in.svg | svgparts.py icons out.png",
              file=sys.stderr)
        sys.exit(2)
