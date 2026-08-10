"""Shared styles/helpers for the per-module doc-generation scripts
(generate_mod1.py, generate_mod2.py, ...). Not part of the app.
"""

import math
import textwrap

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Preformatted, SimpleDocTemplate

styles = getSampleStyleSheet()

title_style = styles["Title"]
subtitle_style = ParagraphStyle(
    "Subtitle", parent=styles["Normal"], fontSize=12, textColor=colors.grey, spaceAfter=20
)
h1 = ParagraphStyle("H1", parent=styles["Heading1"], spaceBefore=18, spaceAfter=8)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=12, spaceAfter=6)
body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.5, leading=15, spaceAfter=8)
code_style = ParagraphStyle("Code", fontName="Courier", fontSize=7.6, leading=9.5)


def wrap_long_lines(source: str, width: int = 92) -> str:
    """Preformatted doesn't wrap -- a line longer than the frame just overflows
    silently past the page margin instead of breaking. Soft-wrap anything over
    `width` chars, continuing at the line's own indent + 4 spaces, so long
    lines (e.g. long string literals) stay fully visible in the PDF."""
    out = []
    for line in source.splitlines():
        if len(line) <= width:
            out.append(line)
            continue
        stripped = line.lstrip()
        indent = line[: len(line) - len(stripped)]
        wrapped = textwrap.wrap(
            stripped,
            width=max(width - len(indent), 20),
            initial_indent=indent,
            subsequent_indent=indent + "    ",
            break_long_words=False,
            break_on_hyphens=False,
        )
        out.extend(wrapped or [line])
    return "\n".join(out)


def code_block(text: str) -> Preformatted:
    """Plain Preformatted flowable -- Table wrapping doesn't paginate a tall
    single-row cell across pages, which broke on longer code listings."""
    return Preformatted(wrap_long_lines(text), code_style)


DIAGRAM_BOX_FILL = colors.Color(0.90, 0.94, 1.0)
DIAGRAM_BOX_STROKE = colors.Color(0.25, 0.35, 0.55)
DIAGRAM_ARROW = colors.Color(0.35, 0.35, 0.35)
DIAGRAM_FONT_SIZE = 8.3


def draw_box(d: Drawing, x: float, y: float, w: float, h: float, label: str, fill=None) -> None:
    """Add a rounded box with centered, possibly multi-line ('\\n'-separated) text to
    a Drawing -- the basic node shape every diagram in these writeups is built from."""
    d.add(
        Rect(
            x, y, w, h, rx=7, ry=7,
            fillColor=fill or DIAGRAM_BOX_FILL,
            strokeColor=DIAGRAM_BOX_STROKE,
            strokeWidth=1.1,
        )
    )
    lines = label.split("\n")
    line_h = DIAGRAM_FONT_SIZE + 2.6
    top = y + h / 2 + (len(lines) - 1) * line_h / 2
    for i, line in enumerate(lines):
        d.add(
            String(
                x + w / 2, top - i * line_h - DIAGRAM_FONT_SIZE / 3, line,
                fontName="Helvetica", fontSize=DIAGRAM_FONT_SIZE,
                textAnchor="middle", fillColor=colors.black,
            )
        )


def draw_arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, label: str = None, head: bool = True) -> None:
    """Add a straight connector from (x1,y1) to (x2,y2), with a small triangular
    arrowhead at the end unless head=False (for the first leg of a multi-segment/
    elbow connector, where only the final leg should carry the head)."""
    d.add(Line(x1, y1, x2, y2, strokeColor=DIAGRAM_ARROW, strokeWidth=1.1))
    if head:
        angle = math.atan2(y2 - y1, x2 - x1)
        head_len, head_w = 6.5, 3.4
        back_x = x2 - head_len * math.cos(angle)
        back_y = y2 - head_len * math.sin(angle)
        left = (back_x + head_w * math.sin(angle), back_y - head_w * math.cos(angle))
        right = (back_x - head_w * math.sin(angle), back_y + head_w * math.cos(angle))
        d.add(
            Polygon(
                [x2, y2, left[0], left[1], right[0], right[1]],
                fillColor=DIAGRAM_ARROW, strokeColor=DIAGRAM_ARROW,
            )
        )
    if label:
        lines = label.split("\n")
        line_h = 8.5
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 5 + (len(lines) - 1) * line_h / 2
        for i, line in enumerate(lines):
            d.add(
                String(
                    mx, my - i * line_h, line,
                    fontName="Helvetica-Oblique", fontSize=7.3,
                    textAnchor="middle", fillColor=DIAGRAM_ARROW,
                )
            )


def linear_pipeline_diagram(stages: list[str], width: float = 460, height: float = 58) -> Drawing:
    """A row of labeled boxes connected left-to-right by arrows -- the
    `prompt | model | parser`-style chain shape used throughout these modules.
    Renders directly as a story flowable (Drawing is itself a Flowable)."""
    d = Drawing(width, height)
    n = len(stages)
    margin, gap = 6, 30
    box_w = (width - 2 * margin - gap * (n - 1)) / n
    box_h = height - 14
    y = 7
    x = margin
    for i, stage in enumerate(stages):
        draw_box(d, x, y, box_w, box_h, stage)
        if i < n - 1:
            draw_arrow(d, x + box_w, y + box_h / 2, x + box_w + gap, y + box_h / 2)
        x += box_w + gap
    return d


def build_doc(output_path, title: str) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.9 * inch,
        bottomMargin=0.9 * inch,
        title=title,
    )
