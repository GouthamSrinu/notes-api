"""Shared styles/helpers for the per-module doc-generation scripts
(generate_mod1.py, generate_mod2.py, ...). Not part of the app.
"""

import textwrap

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
