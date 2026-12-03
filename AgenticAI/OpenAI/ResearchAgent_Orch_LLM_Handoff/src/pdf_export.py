"""Create a clean, printable PDF from a Markdown research report."""

from __future__ import annotations

import html
import re
import tempfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


INK = colors.HexColor("#1d2933")
MUTED = colors.HexColor("#586a76")
TEAL = colors.HexColor("#087f8c")
PALE = colors.HexColor("#eaf5f5")
LINE = colors.HexColor("#d5e2e6")


def _inline(text: str) -> str:
    """Convert common Markdown inline syntax into safe ReportLab markup."""
    tokens: dict[str, str] = {}

    def hold(markup: str) -> str:
        token = f"REPORTLABTOKEN{len(tokens)}END"
        tokens[token] = markup
        return token

    text = re.sub(
        r"`([^`]+)`",
        lambda match: hold(
            f'<font name="Courier" color="#087f8c" backColor="#eaf5f5">{html.escape(match.group(1))}</font>'
        ),
        text,
    )

    def link(match):
        label, url = match.group(1), match.group(2)
        safe_url = html.escape(url, quote=True)
        if not url.lower().startswith(("https://", "http://", "mailto:")):
            return hold(html.escape(label))
        return hold(f'<link href="{safe_url}" color="#087f8c">{html.escape(label)}</link>')

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: f"<b>{m.group(1) or m.group(2)}</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)|(?<!_)_([^_]+)_(?!_)", lambda m: f"<i>{m.group(1) or m.group(2)}</i>", text)
    for token, markup in tokens.items():
        text = text.replace(token, markup)
    return text


def _table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _is_table_separator(line: str) -> bool:
    cells = _table_cells(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("ReportTitle", parent=base["Title"], fontName="Helvetica-Bold", fontSize=21, leading=26, textColor=INK, alignment=TA_LEFT, spaceAfter=16),
        "h1": ParagraphStyle("ReportH1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=23, textColor=TEAL, spaceBefore=15, spaceAfter=8, keepWithNext=True),
        "h2": ParagraphStyle("ReportH2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=TEAL, spaceBefore=12, spaceAfter=6, keepWithNext=True),
        "h3": ParagraphStyle("ReportH3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=INK, spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "body": ParagraphStyle("ReportBody", parent=base["BodyText"], fontName="Helvetica", fontSize=9.5, leading=14, textColor=INK, spaceAfter=7, splitLongWords=True),
        "bullet": ParagraphStyle("ReportBullet", parent=base["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=INK, leftIndent=16, firstLineIndent=-12, spaceAfter=3),
        "quote": ParagraphStyle("ReportQuote", parent=base["BodyText"], fontName="Helvetica-Oblique", fontSize=9.5, leading=14, textColor=MUTED, leftIndent=10, borderColor=TEAL, borderWidth=2, borderPadding=6, spaceBefore=4, spaceAfter=8),
        "code": ParagraphStyle("ReportCode", parent=base["Code"], fontName="Courier", fontSize=7.5, leading=10, textColor=INK, backColor=PALE, borderColor=LINE, borderWidth=0.5, borderPadding=7, spaceBefore=4, spaceAfter=8),
        "cell": ParagraphStyle("ReportCell", parent=base["BodyText"], fontName="Helvetica", fontSize=8, leading=10, textColor=INK, spaceAfter=0),
        "cell_header": ParagraphStyle("ReportCellHeader", parent=base["BodyText"], fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=INK, spaceAfter=0),
    }


def _story(markdown: str):
    styles = _styles()
    lines = markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    story = []
    paragraph: list[str] = []
    first_heading = True
    index = 0

    def flush_paragraph():
        nonlocal first_heading
        if paragraph:
            text = " ".join(part.strip() for part in paragraph)
            story.append(Paragraph(_inline(text), styles["body"]))
            paragraph.clear()
            first_heading = False

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            index += 1
            continue

        if stripped.startswith("```") or stripped.startswith("~~~"):
            flush_paragraph()
            fence = stripped[:3]
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith(fence):
                code_lines.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            code_text = html.escape("\n".join(code_lines)).replace("\n", "<br/>")
            story.append(Paragraph(code_text or " ", styles["code"]))
            continue

        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            style_key = "title" if level == 1 and first_heading else f"h{level}"
            story.append(Paragraph(_inline(heading.group(2)), styles[style_key]))
            first_heading = False
            index += 1
            continue

        if stripped.startswith("|") and index + 1 < len(lines) and _is_table_separator(lines[index + 1]):
            flush_paragraph()
            rows = [_table_cells(stripped)]
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append(_table_cells(lines[index]))
                index += 1
            width = max(len(row) for row in rows)
            normalized = [row + [""] * (width - len(row)) for row in rows]
            table_data = []
            for row_idx, row in enumerate(normalized):
                style = styles["cell_header"] if row_idx == 0 else styles["cell"]
                table_data.append([Paragraph(_inline(cell), style) for cell in row])
            table = Table(table_data, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), PALE),
                ("TEXTCOLOR", (0, 0), (-1, -1), INK),
                ("GRID", (0, 0), (-1, -1), 0.45, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([table, Spacer(1, 8)])
            continue

        if re.fullmatch(r"[-*_]{3,}", stripped):
            flush_paragraph()
            story.extend([Spacer(1, 4), HRFlowable(width="100%", thickness=0.7, color=LINE), Spacer(1, 8)])
            index += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote_lines.append(lines[index].strip()[1:].strip())
                index += 1
            story.append(Paragraph(_inline(" ".join(quote_lines)), styles["quote"]))
            continue

        bullet_match = re.match(r"^\s*[-*+]\s+(.+)$", line)
        number_match = re.match(r"^\s*\d+[.)]\s+(.+)$", line)
        if bullet_match or number_match:
            flush_paragraph()
            numbered = bool(number_match)
            item_index = 1
            while index < len(lines):
                item_match = re.match(r"^\s*[-*+]\s+(.+)$", lines[index]) if not numbered else re.match(r"^\s*\d+[.)]\s+(.+)$", lines[index])
                if not item_match:
                    break
                marker = f"{item_index}." if numbered else "&#8226;"
                story.append(Paragraph(f'<font color="#087f8c">{marker}</font> {_inline(item_match.group(1))}', styles["bullet"]))
                item_index += 1
                index += 1
            story.append(Spacer(1, 4))
            first_heading = False
            continue

        paragraph.append(stripped)
        index += 1

    flush_paragraph()
    return story


def create_report_pdf(markdown: str) -> str:
    """Build a PDF in a temporary directory and return its path for Gradio."""
    if not markdown or not markdown.strip():
        raise ValueError("There is no completed report to download.")

    output_dir = Path(tempfile.mkdtemp(prefix="deep-research-pdf-"))
    output_path = output_dir / "deep-research-report.pdf"
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=0.72 * inch,
        leftMargin=0.72 * inch,
        topMargin=0.78 * inch,
        bottomMargin=0.68 * inch,
        title="Deep Research Report",
        author="Deep Research",
        subject="Generated research report",
    )

    def page_chrome(canvas, doc):
        canvas.saveState()
        page_width, page_height = letter
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.6)
        canvas.line(doc.leftMargin, page_height - 0.48 * inch, page_width - doc.rightMargin, page_height - 0.48 * inch)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(TEAL)
        canvas.drawString(doc.leftMargin, page_height - 0.37 * inch, "DEEP RESEARCH")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(page_width - doc.rightMargin, 0.38 * inch, f"Page {doc.page}")
        canvas.restoreState()

    document.build(_story(markdown), onFirstPage=page_chrome, onLaterPages=page_chrome)
    return str(output_path)
