"""
PDF template for VidBrief reports.

Exposes: render_pdf(data: dict, output_path: str) -> None

Consumes the structured briefing_data dict from vidbrief.py's parse_briefing_data().
Produces a dense single-column letter-size PDF with banner, stat callout bar,
section separators, and footer. Content flows naturally across pages — no fragile
two-column tables that can't split.
"""

from datetime import datetime

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    PageBreak,
    Spacer,
    Flowable,
)

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = letter  # 612 x 792 pt
MARGIN = 0.5 * inch       # 36 pt

USABLE_W = PAGE_W - 2 * MARGIN

BANNER_H = 60              # title strip height (fits 2-line wrapped titles)
STAT_BAR_H = 26            # stat callout bar height
HEADER_TOTAL = BANNER_H + STAT_BAR_H + 4 + 8  # +8 clearance below stat bar

# Colors
ACCENT       = HexColor("#1a5276")
ACCENT_LIGHT = HexColor("#d4e6f1")
DARK         = HexColor("#2c3e50")
GRAY         = HexColor("#7f8c8d")
LIGHT_GRAY   = HexColor("#ecf0f1")
RULE_COLOR   = HexColor("#bdc3c7")

# Inline color strings for Paragraph HTML
GRAY_HEX = "#7f8c8d"


# ---------------------------------------------------------------------------
# Paragraph styles
# ---------------------------------------------------------------------------
def _style(name, **kw):
    defaults = dict(fontName="Helvetica", fontSize=7, leading=9.5, textColor=DARK)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)


STYLES = {
    "section": _style("section", fontName="Helvetica-Bold", fontSize=7.5,
                       leading=9.5, textColor=ACCENT, spaceBefore=6, spaceAfter=2),
    "body":    _style("body", fontSize=7, leading=9.5, alignment=TA_JUSTIFY),
    "body_sm": _style("body_sm", fontSize=6.5, leading=8.5),
    "bullet":  _style("bullet", fontSize=6.5, leading=8.5, leftIndent=8,
                       bulletIndent=2, spaceBefore=1, spaceAfter=1),
    "bullet_h": _style("bullet_h", fontName="Helvetica-Bold", fontSize=6.5,
                        leading=8.5, leftIndent=8, bulletIndent=2,
                        spaceBefore=3, spaceAfter=1),
    "quote":   _style("quote", fontSize=6.5, leading=8.5, fontName="Helvetica-Oblique",
                       leftIndent=6, textColor=GRAY),
    "footer":  _style("footer", fontSize=5.5, leading=7, textColor=GRAY,
                       alignment=TA_CENTER),
}


# ---------------------------------------------------------------------------
# Helper flowable — thin horizontal rule + section separator
# ---------------------------------------------------------------------------
class HRule(Flowable):
    """Thin horizontal rule."""
    def __init__(self, width, color=RULE_COLOR, thickness=0.5, space_after=2):
        Flowable.__init__(self)
        self.width = width
        self.color = color
        self.thickness = thickness
        self.height = thickness + space_after

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 0, self.width, 0)


def section_break():
    """Return flowables for a visual section break: spacer + rule + spacer."""
    return [Spacer(1, 4), HRule(USABLE_W, thickness=0.5, space_after=2), Spacer(1, 2)]


# ---------------------------------------------------------------------------
# Safe accessors — handle both parsed dicts and {"raw": "..."} fallbacks
# ---------------------------------------------------------------------------
def _safe_get(d, key, default=""):
    if isinstance(d, dict) and "raw" not in d:
        return d.get(key, default)
    return default


def _safe_list(d, key):
    val = _safe_get(d, key, [])
    return val if isinstance(val, list) else []


def _safe_str(d, key, default=""):
    val = _safe_get(d, key, default)
    return str(val) if val else default


def _is_raw(d):
    return isinstance(d, dict) and "raw" in d


# ---------------------------------------------------------------------------
# Section builders — each returns a list of flowables
# ---------------------------------------------------------------------------
def _build_executive_summary(data):
    summary = data.get("summary_pass", {})
    if _is_raw(summary):
        return [KeepTogether([
            Paragraph("EXECUTIVE SUMMARY", STYLES["section"]),
            Paragraph(summary["raw"][:600], STYLES["body_sm"]),
        ])]

    text = _safe_str(summary, "executive_summary", "")
    if not text:
        return []
    heading = Paragraph("EXECUTIVE SUMMARY", STYLES["section"])
    body = Paragraph(text, STYLES["body"])
    return [KeepTogether([heading, body])]


def _build_surprise_section(data):
    surprise = data.get("surprise_pass", {})
    if _is_raw(surprise):
        return [KeepTogether([
            Paragraph("SURPRISING INSIGHTS", STYLES["section"]),
            Paragraph(surprise["raw"][:600], STYLES["body_sm"]),
        ])]

    insights = _safe_list(surprise, "insights")
    if not insights:
        return []

    heading = Paragraph("SURPRISING INSIGHTS", STYLES["section"])
    all_paras = []

    for i, ins in enumerate(insights):
        title = _safe_str(ins, "title", f"Insight {i+1}")
        narrative = _safe_str(ins, "narrative", "")
        all_paras.append(Paragraph(
            f"<b>{i+1}. {title}</b>", STYLES["bullet_h"]))
        all_paras.append(Paragraph(narrative, STYLES["body_sm"]))
        quote = _safe_str(ins, "quote", "")
        if quote and len(quote) > 10:
            all_paras.append(Paragraph(
                f'<font color="{GRAY_HEX}">\u201c{quote}\u201d</font>',
                STYLES["quote"]))

    # Keep section heading with first insight (title + narrative)
    if len(all_paras) >= 2:
        return [KeepTogether([heading] + all_paras[:2])] + all_paras[2:]
    return [heading] + all_paras


def _build_summary_sections(data):
    summary = data.get("summary_pass", {})
    if _is_raw(summary):
        return [KeepTogether([
            Paragraph("TECHNICAL SUMMARY", STYLES["section"]),
            Paragraph(summary["raw"][:800], STYLES["body_sm"]),
        ])]

    sections = _safe_list(summary, "sections")
    # Skip last 2 sections (quotes and open questions — rendered separately)
    sections = sections[:-2] if len(sections) > 2 else sections
    if not sections:
        return []

    elements = [Paragraph("TECHNICAL SUMMARY", STYLES["section"])]
    for sec in sections:
        heading = _safe_str(sec, "heading", "")
        bullets = _safe_list(sec, "bullets")
        if not heading:
            continue
        elements.append(Paragraph(heading, STYLES["section"]))
        for b in bullets:
            b_text = str(b).strip()
            if not b_text:
                continue
            elements.append(Paragraph(f"\u2022  {b_text}", STYLES["bullet"]))
    return elements


def _build_notable_quotes(data):
    summary = data.get("summary_pass", {})
    quotes = _safe_list(summary, "quotes")
    if not quotes:
        return []

    heading = Paragraph("NOTABLE QUOTES", STYLES["section"])
    elements = []

    for i, q in enumerate(quotes):
        q_text = str(q).strip()
        if not q_text:
            continue
        para = Paragraph(
            f'<font color="{GRAY_HEX}">\u201c{q_text}\u201d</font>',
            STYLES["quote"])
        # Keep heading with first quote
        if i == 0:
            elements.append(KeepTogether([heading, para]))
        else:
            elements.append(para)

    return elements


def _build_review_section(data):
    review = data.get("review_pass", {})
    if _is_raw(review):
        return [KeepTogether([
            Paragraph("CRITICAL REVIEW", STYLES["section"]),
            Paragraph(review["raw"][:600], STYLES["body_sm"]),
        ])]

    findings = _safe_list(review, "findings")
    well_pct = _safe_get(review, "well_supported_pct", "?")
    weak_pct = _safe_get(review, "weakly_supported_pct", "?")
    assessment = _safe_str(review, "overall_assessment", "")

    elements = [Paragraph("CRITICAL REVIEW", STYLES["section"])]

    # Stats line — keep with heading
    stats_para = Paragraph(
        f'<b>Well-supported:</b> {well_pct}% &nbsp;|&nbsp; '
        f'<b>Weakly-supported:</b> {weak_pct}% &nbsp;|&nbsp; '
        f'<b>{len(findings)} findings</b>',
        STYLES["body_sm"])
    elements.append(KeepTogether([stats_para]))

    if assessment:
        elements.append(Paragraph(
            f'<font color="{GRAY_HEX}"><i>"{assessment}"</i></font>',
            STYLES["quote"]))

    # Findings
    if findings:
        elements.append(Paragraph("<b>Key findings:</b>", STYLES["bullet_h"]))
        for f in findings:
            claim = _safe_str(f, "claim", "")
            category = _safe_str(f, "category", "")
            elements.append(Paragraph(
                f'\u2022  [{category}] {claim}', STYLES["bullet"]))
    return elements


def _build_open_questions(data):
    summary = data.get("summary_pass", {})
    questions = _safe_list(summary, "open_questions")
    if not questions:
        return []

    heading = Paragraph("OPEN QUESTIONS", STYLES["section"])
    elements = []

    for i, q in enumerate(questions):
        q_text = str(q).strip()
        if not q_text:
            continue
        para = Paragraph(f"\u2022  {q_text}", STYLES["bullet"])
        if i == 0:
            elements.append(KeepTogether([heading, para]))
        else:
            elements.append(para)

    return elements


# ---------------------------------------------------------------------------
# Stat bar helpers
# ---------------------------------------------------------------------------
def _fmt(num, suffix=""):
    """Format a number to a human-readable string like '34K'."""
    try:
        n = int(num)
    except (ValueError, TypeError):
        return "?"
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M{suffix}"
    if n >= 1_000:
        return f"{n/1_000:.0f}K{suffix}"
    return f"{n}{suffix}"


def _extract_stats(data):
    """Pull stat values from briefing_data + metadata."""
    meta = data.get("_meta", {})
    surprise = data.get("surprise_pass", {})
    review = data.get("review_pass", {})

    n_insights = len(_safe_list(surprise, "insights"))
    n_findings = len(_safe_list(review, "findings"))
    well_pct = _safe_get(review, "well_supported_pct", "?")

    transcript_chars = meta.get("transcript_chars", "?")
    est_tokens = meta.get("estimated_tokens", "?")

    return [
        (_fmt(transcript_chars), "Transcript"),
        (str(n_insights), "Insights"),
        (str(n_findings), "Findings"),
        (f"{well_pct}%", "Well-Supported"),
        (_fmt(est_tokens), "Est. Tokens"),
    ]


def _wrap_text(text, font_name, font_size, max_width):
    """Word-wrap text into lines that fit within max_width at the given font size."""
    from reportlab.pdfbase.pdfmetrics import stringWidth
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if stringWidth(test, font_name, font_size) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# Page decoration — banner, stat bar, footer
# ---------------------------------------------------------------------------
def _on_page(canvas, doc, data):
    """Draw header banner, stat bar, and footer on every page."""
    canvas.saveState()

    # --- Banner (page 1 only) ---
    if canvas.getPageNumber() == 1:
        canvas.setFillColor(ACCENT)
        canvas.rect(MARGIN, PAGE_H - MARGIN - BANNER_H, USABLE_W, BANNER_H,
                    fill=1, stroke=0)

        canvas.setFillColor(white)

        # Video title -- word-wrapped to fit banner width
        video_title = data.get("_meta", {}).get("video_title", "YouTube Video")
        max_title_width = USABLE_W - 20  # 10pt padding each side
        title_lines = _wrap_text(video_title, "Helvetica-Bold", 12, max_title_width)
        title_lines = title_lines[:2]  # max 2 lines in banner

        title_y = PAGE_H - MARGIN - BANNER_H + 42
        for line in title_lines:
            canvas.setFont("Helvetica-Bold", 12)
            canvas.drawString(MARGIN + 10, title_y, line)
            title_y -= 14  # line height

        # Subheader
        sub_y = title_y + 2
        canvas.setFont("Helvetica-Oblique", 7)
        canvas.setFillColor(HexColor("#aed6f1"))
        canvas.drawString(MARGIN + 10,
                          sub_y,
                          "Youtube Video Summary (WIP)")

        # Timestamp line
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        canvas.setFont("Helvetica-Oblique", 6.5)
        canvas.drawString(MARGIN + 10,
                          sub_y - 10,
                          f"Generated {ts}  |  AI-Generated Briefing  "
                          f"|  Page {canvas.getPageNumber()}")

    # --- Stat callout bar (page 1 only) ---
    if canvas.getPageNumber() == 1:
        bar_y = PAGE_H - MARGIN - BANNER_H - 4 - STAT_BAR_H
        stats = _extract_stats(data)
        n_stats = len(stats)
        seg_w = USABLE_W / n_stats

        canvas.setFillColor(ACCENT_LIGHT)
        canvas.setStrokeColor(ACCENT)
        canvas.setLineWidth(0.3)
        canvas.roundRect(MARGIN, bar_y, USABLE_W, STAT_BAR_H, 3, fill=1, stroke=1)

        canvas.setStrokeColor(ACCENT)
        canvas.setLineWidth(0.3)
        for i in range(1, n_stats):
            x = MARGIN + i * seg_w
            canvas.line(x, bar_y + 3, x, bar_y + STAT_BAR_H - 3)

        canvas.setFillColor(GRAY)
        canvas.setFont("Helvetica", 5.5)
        for i, (_, label) in enumerate(stats):
            x = MARGIN + i * seg_w + seg_w / 2
            canvas.drawCentredString(x, bar_y + 3.5, label)

        canvas.setFillColor(ACCENT)
        canvas.setFont("Helvetica-Bold", 9)
        for i, (value, _) in enumerate(stats):
            x = MARGIN + i * seg_w + seg_w / 2
            canvas.drawCentredString(x, bar_y + STAT_BAR_H - 10.5, value)

    # --- Footer ---
    canvas.setFillColor(GRAY)
    canvas.setFont("Helvetica", 5.5)
    canvas.drawString(MARGIN, MARGIN - 10,
                      "VidBrief  |  youtube-transcript-api  |  DeepSeek  |  ReportLab")
    canvas.drawRightString(MARGIN + USABLE_W, MARGIN - 10,
                           "For personal use only")

    canvas.restoreState()


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def render_pdf(data: dict, output_path: str) -> None:
    """Render structured briefing data to a dense PDF.

    Single-column sequential layout — content flows naturally across pages.
    Banner and stat bar appear on page 1; footer on every page.

    Args:
        data: Structured briefing_data dict. Expected keys:
              surprise_pass  — dict with "insights" list or {"raw": "..."}
              summary_pass   — dict with "executive_summary", "sections",
                               "quotes", "open_questions" or {"raw": "..."}
              review_pass    — dict with "findings", "well_supported_pct",
                               "weakly_supported_pct", "overall_assessment"
                               or {"raw": "..."}
              _meta          — optional dict with "transcript_chars",
                               "estimated_tokens" for the stat bar
        output_path: Filesystem path for the output PDF.
    """
    story = []

    # --- Executive Summary ---
    story.extend(_build_executive_summary(data))

    # --- Surprising Insights ---
    story.extend(section_break())
    story.extend(_build_surprise_section(data))

    # --- Technical Summary ---
    story.append(PageBreak())
    story.extend(_build_summary_sections(data))

    # --- Notable Quotes ---
    story.extend(section_break())
    story.extend(_build_notable_quotes(data))

    # --- Critical Review ---
    story.extend(section_break())
    story.extend(_build_review_section(data))

    # --- Open Questions ---
    story.extend(section_break())
    story.extend(_build_open_questions(data))

    # ------------------------------------------------------------------
    # Build document — two page templates: page 1 has a shorter frame
    # to accommodate the banner + stat bar; later pages use the full page.
    # ------------------------------------------------------------------
    page1_frame = Frame(
        MARGIN, MARGIN,
        USABLE_W, PAGE_H - 2 * MARGIN - HEADER_TOTAL,
        id="main",
    )
    later_frame = Frame(
        MARGIN, MARGIN,
        USABLE_W, PAGE_H - 2 * MARGIN,
        id="main",
    )

    doc = BaseDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0,
        bottomMargin=MARGIN,
        title="VidBrief Report",
        author="VidBrief",
    )

    def on_page(canvas, doc):
        _on_page(canvas, doc, data)

    doc.addPageTemplates([
        PageTemplate(id="first", frames=[page1_frame], onPage=on_page,
                     autoNextPageTemplate="later"),
        PageTemplate(id="later", frames=[later_frame], onPage=on_page),
    ])

    doc.build(story)
