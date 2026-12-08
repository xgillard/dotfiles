"""Helpers to build editable PPTX decks in Xavier Gillard's style (16:9, 13.333x7.5in).

Run with:  uv run --with python-pptx python your_deck.py
Inline markup in text: [[RRGGBB|coloured words]] (or [[cyan|..]] palette names) and **bold**.
Coordinates are in a 1600x900 design grid; font sizes are in pt.
"""
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

PAL = dict(blue="3AA6DB", pink="FF5A93", yellow="FDC962", red="FF2D3F", cyan="00E5D8",
           green="8BC063", purple="C060DF", orange="FF9F43", grey="777777", black="000000",
           white="FFFFFF", paper="F4F4F4", ink="222222", lightblue="E6F4FB")
F_TITLE, F_PUNCH, F_BODY = "Oswald", "Anton", "Comfortaa"
W, H = 13.333, 7.5
PX = W / 1600


def px(v):
    return Inches(v * PX)


def rgb(c):
    return RGBColor.from_string(PAL.get(c, c))


def new_deck():
    p = Presentation()
    p.slide_width, p.slide_height = Inches(W), Inches(H)
    return p


def slide(prs, bg="white"):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(bg)
    return s


def _runs(par, txt, font, size, color, bold=False, upper=False):
    for part in re.split(r"(\[\[[^|\]]+\|[^\]]*\]\]|\*\*[^*]+\*\*)", txt):
        if not part:
            continue
        c, b, t = color, bold, part
        m = re.match(r"\[\[([^|\]]+)\|([^\]]*)\]\]", part)
        if m:
            c, t = m.group(1), m.group(2)
            if t.startswith('**') and t.endswith('**'):
                b, t = True, t[2:-2]
        elif part.startswith("**"):
            b, t = True, part[2:-2]
        r = par.add_run()
        r.text = t.upper() if upper else t
        r.font.name, r.font.size, r.font.bold = font, Pt(size), b
        r.font.color.rgb = rgb(c)


def text(s, x, y, w, h, lines, font=F_BODY, size=24, color="ink", align="l", anchor="t",
         bold=False, spacing=None, upper=False):
    tb = s.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = dict(t=MSO_ANCHOR.TOP, m=MSO_ANCHOR.MIDDLE, b=MSO_ANCHOR.BOTTOM)[anchor]
    for i, ln in enumerate([lines] if isinstance(lines, str) else lines):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = dict(l=PP_ALIGN.LEFT, c=PP_ALIGN.CENTER, r=PP_ALIGN.RIGHT)[align]
        if spacing:
            par.line_spacing = spacing
        _runs(par, ln, font, size, color, bold, upper)
    return tb


def box(s, x, y, w, h, fill, radius=0.25):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px(x), px(y), px(w), px(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# ---- slide types -----------------------------------------------------------------
def title_slide(prs, top, title_lines, bottom_lines):
    s = slide(prs, "black")
    text(s, 90, 50, 900, 40, top, size=16, color="white", bold=True)
    text(s, 90, 230, 1420, 480, title_lines, font=F_TITLE, size=90, color="blue", upper=True, spacing=0.95)
    text(s, 700, 740, 810, 110, bottom_lines, size=17, color="white", align="r", anchor="b")
    return s


def punch(prs, lines, bg="pink", size=78, foot=None, foot_size=16):
    """Big-statement slide on a flat colour; highlight key words with [[cyan|WORD]]."""
    fg = "black" if bg == "yellow" else "white"
    s = slide(prs, bg)
    text(s, 70, 100, 1460, 620, lines, font=F_PUNCH, size=size, color=fg, align="c", anchor="m",
         upper=True, spacing=1.05)
    if foot:
        text(s, 120, 740, 1360, 80, foot, size=foot_size, color=fg, align="c")
    return s


def content(prs, title, source=None, bg="white"):
    s = slide(prs, bg)
    text(s, 90, 50, 1000, 110, title, font=F_TITLE, size=46, color="blue", bold=True, upper=True)
    if source:
        text(s, 1000, 56, 510, 80, source, size=12, color="grey", bold=True, align="r")
    return s


def columns(s, items, y=260, gap=60, x0=90, total=1420, icon_size=84):
    """items: (icon, heading, body_lines) -> icon / bold heading / short grey text, centred."""
    n = len(items)
    w = (total - gap * (n - 1)) / n
    for i, (icon, head, body) in enumerate(items):
        x = x0 + i * (w + gap)
        if icon:
            text(s, x, y, w, 150, icon, size=icon_size, align="c")
        text(s, x, y + 170, w, 80, head, font=F_TITLE, size=30, color="ink", bold=True, align="c", upper=True)
        text(s, x, y + 260, w, 220, body, size=17, color="grey", align="c", spacing=1.3)


def cards(s, items, y=250, h=480, gap=40, x0=90, total=1420):
    """items: (fill, icon, heading, body) coloured rounded cards."""
    n = len(items)
    w = (total - gap * (n - 1)) / n
    for i, (fill, icon, head, body) in enumerate(items):
        x = x0 + i * (w + gap)
        fg = "black" if fill == "yellow" else "white"
        box(s, x, y, w, h, fill, radius=0.1)
        text(s, x, y + 40, w, 140, icon, size=70, align="c")
        text(s, x, y + 200, w, 80, head, font=F_TITLE, size=34, color=fg, bold=True, align="c", upper=True)
        text(s, x + 30, y + 300, w - 60, 140, body, size=17, color=fg, align="c")


def banners(s, items, y=230, h=120, gap=30):
    """Stacked rounded banners: (fill, heading, small description)."""
    for i, (fill, head, desc) in enumerate(items):
        yy = y + i * (h + gap)
        fg = "black" if fill == "yellow" else "white"
        box(s, 90, yy, 1420, h, fill, radius=0.5)
        text(s, 150, yy, 650, h, head, font=F_TITLE, size=32, color=fg, bold=True, anchor="m", upper=True)
        text(s, 800, yy, 650, h, desc, size=16, color=fg, align="r", anchor="m")
