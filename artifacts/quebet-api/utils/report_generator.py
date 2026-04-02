"""
QUEBET PDF Report Generator.
Produces a professional, print-ready circuit analysis report using reportlab.
"""

import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Brand colours
# ---------------------------------------------------------------------------
GREEN   = colors.HexColor("#0FB866")
DARK    = colors.HexColor("#0D1117")
DARK2   = colors.HexColor("#161B22")
BORDER  = colors.HexColor("#30363D")
RED     = colors.HexColor("#EF4444")
AMBER   = colors.HexColor("#F59E0B")
CYAN    = colors.HexColor("#22D3EE")
MUTED   = colors.HexColor("#8B949E")
WHITE   = colors.white
SKY     = colors.HexColor("#38BDF8")

# ---------------------------------------------------------------------------
# Grade helpers
# ---------------------------------------------------------------------------
_GRADE_COLOUR = {
    "excellent": GREEN,
    "good":      SKY,
    "risky":     AMBER,
    "poor":      RED,
}

def _grade_colour(grade: str) -> colors.Color:
    return _GRADE_COLOUR.get(grade.lower(), MUTED)

def _score_colour(score: int) -> colors.Color:
    if score > 75:  return GREEN
    if score >= 50: return AMBER
    return RED


# ---------------------------------------------------------------------------
# Style factory
# ---------------------------------------------------------------------------
def _make_styles() -> dict:
    base = getSampleStyleSheet()

    def s(name: str, **kw) -> ParagraphStyle:
        return ParagraphStyle(name, **kw)

    return {
        "title": s(
            "QTitle",
            fontName="Helvetica-Bold", fontSize=22,
            textColor=WHITE, leading=28, alignment=TA_CENTER,
        ),
        "subtitle": s(
            "QSubtitle",
            fontName="Helvetica", fontSize=10,
            textColor=MUTED, leading=14, alignment=TA_CENTER,
        ),
        "section": s(
            "QSection",
            fontName="Helvetica-Bold", fontSize=11,
            textColor=GREEN, leading=16, spaceAfter=4,
        ),
        "body": s(
            "QBody",
            fontName="Helvetica", fontSize=9,
            textColor=colors.HexColor("#C9D1D9"), leading=14,
        ),
        "bullet": s(
            "QBullet",
            fontName="Helvetica", fontSize=9,
            textColor=colors.HexColor("#C9D1D9"), leading=14,
            leftIndent=8,
        ),
        "mono": s(
            "QMono",
            fontName="Helvetica-Bold", fontSize=9,
            textColor=GREEN, leading=13,
        ),
        "label": s(
            "QLabel",
            fontName="Helvetica-Bold", fontSize=8,
            textColor=MUTED, leading=12,
        ),
        "reason": s(
            "QReason",
            fontName="Helvetica-Oblique", fontSize=8.5,
            textColor=MUTED, leading=12, leftIndent=8,
        ),
        "score_big": s(
            "QScoreBig",
            fontName="Helvetica-Bold", fontSize=40,
            textColor=WHITE, leading=48, alignment=TA_CENTER,
        ),
        "grade": s(
            "QGrade",
            fontName="Helvetica-Bold", fontSize=12,
            textColor=WHITE, leading=16, alignment=TA_CENTER,
        ),
        "score_label": s(
            "QScoreLabel",
            fontName="Helvetica", fontSize=8,
            textColor=MUTED, leading=10, alignment=TA_CENTER,
        ),
        "footer": s(
            "QFooter",
            fontName="Helvetica", fontSize=7.5,
            textColor=MUTED, alignment=TA_CENTER,
        ),
        "imp_problem": s(
            "QImpProblem",
            fontName="Helvetica-Bold", fontSize=9,
            textColor=colors.HexColor("#C9D1D9"), leading=13,
        ),
        "imp_suggest": s(
            "QImpSuggest",
            fontName="Helvetica", fontSize=9,
            textColor=colors.HexColor("#C9D1D9"), leading=13, leftIndent=8,
        ),
        "imp_replace": s(
            "QImpReplace",
            fontName="Helvetica-Bold", fontSize=9,
            textColor=GREEN, leading=13, leftIndent=8,
        ),
    }


# ---------------------------------------------------------------------------
# Section helpers
# ---------------------------------------------------------------------------
def _hr(styles: dict):
    return HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6, spaceBefore=6)


def _section_heading(title: str, count: int | None, styles: dict):
    label = f"{title}  ({count})" if count is not None else title
    return Paragraph(label.upper(), styles["section"])


def _numbered_list(items: list[str], styles: dict) -> ListFlowable | Paragraph:
    if not items:
        return Paragraph("No items recorded.", styles["body"])
    return ListFlowable(
        [ListItem(Paragraph(item, styles["body"]), leftIndent=12, value=i + 1)
         for i, item in enumerate(items)],
        bulletType="1",
        bulletFontName="Helvetica-Bold",
        bulletFontSize=9,
        bulletColor=GREEN,
        start=1,
    )


def _bullet_list(items: list[str], styles: dict) -> ListFlowable | Paragraph:
    if not items:
        return Paragraph("No items recorded.", styles["body"])
    return ListFlowable(
        [ListItem(Paragraph(item, styles["body"]), leftIndent=12)
         for item in items],
        bulletType="bullet",
        bulletFontName="Helvetica-Bold",
        bulletColor=AMBER,
        bulletFontSize=10,
    )


# ---------------------------------------------------------------------------
# Score table
# ---------------------------------------------------------------------------
def _score_table(score: dict, styles: dict) -> Table:
    current  = score.get("current", 0)
    improved = score.get("improved", 0)
    gain     = score.get("gain", 0)
    grade    = score.get("grade", "—")

    col = _score_colour(current)
    col_imp = _score_colour(improved)
    grade_col = _grade_colour(grade)

    # 3-column table: current | arrow | improved
    data = [
        [
            Paragraph(str(current),  ParagraphStyle("S1", fontName="Helvetica-Bold", fontSize=36,
                                                     textColor=col, leading=44, alignment=TA_CENTER)),
            Paragraph(f"→ +{gain}",  ParagraphStyle("S2", fontName="Helvetica-Bold", fontSize=14,
                                                     textColor=GREEN, leading=20, alignment=TA_CENTER)),
            Paragraph(str(improved), ParagraphStyle("S3", fontName="Helvetica-Bold", fontSize=36,
                                                     textColor=col_imp, leading=44, alignment=TA_CENTER)),
        ],
        [
            Paragraph("Current", styles["score_label"]),
            Paragraph("", styles["score_label"]),
            Paragraph("After fixes", styles["score_label"]),
        ],
    ]

    t = Table(data, colWidths=[55 * mm, 40 * mm, 55 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK2),
        ("BOX",        (0, 0), (-1, -1), 0.5, BORDER),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [DARK2, DARK2]),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    # Grade badge row
    grade_data = [[
        Paragraph(
            grade.upper(),
            ParagraphStyle("GB", fontName="Helvetica-Bold", fontSize=11,
                           textColor=WHITE, leading=14, alignment=TA_CENTER),
        )
    ]]
    grade_t = Table(grade_data, colWidths=[150 * mm])
    grade_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), grade_col),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    wrapper_data = [[t], [Spacer(1, 3 * mm)], [grade_t]]
    wrapper = Table(wrapper_data, colWidths=[150 * mm])
    wrapper.setStyle(TableStyle([
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
    ]))
    return wrapper


# ---------------------------------------------------------------------------
# Improvement card
# ---------------------------------------------------------------------------
def _improvement_card(idx: int, imp: dict, styles: dict) -> Table:
    problem    = imp.get("problem", "")
    suggestion = imp.get("suggestion", "")
    replacement = imp.get("replacement", "")
    reason     = imp.get("reason", "")

    rows = [
        [Paragraph(f"{idx}. {problem}", styles["imp_problem"])],
        [Paragraph(f"→  {suggestion}", styles["imp_suggest"])],
    ]
    if replacement:
        rows.append([Paragraph(f"Replace with:  {replacement}", styles["imp_replace"])])
    if reason:
        rows.append([Paragraph(reason, styles["reason"])])

    t = Table(rows, colWidths=[150 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), DARK2),
        ("BOX",           (0, 0), (-1, -1), 0.5, BORDER),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS",(0, 0), (-1, -1), [DARK2]),
        ("LINEABOVE",     (0, 0), (-1, 0),  0.3, GREEN),
    ]))
    return t


# ---------------------------------------------------------------------------
# Page callback — adds header/footer stripe on every page
# ---------------------------------------------------------------------------
def _page_chrome(canvas, doc):
    W, H = A4
    canvas.saveState()

    # Top stripe
    canvas.setFillColor(DARK2)
    canvas.rect(0, H - 28, W, 28, fill=1, stroke=0)
    canvas.setFillColor(GREEN)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(18 * mm, H - 17, "QUEBET")
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm + 42, H - 17, "AI Electronics Engineer")
    canvas.setFillColor(MUTED)
    canvas.drawRightString(W - 18 * mm, H - 17, f"Page {doc.page}")

    # Bottom stripe
    canvas.setFillColor(DARK2)
    canvas.rect(0, 0, W, 20, fill=1, stroke=0)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(W / 2, 7, "Generated by QUEBET AI Electronics Engineer  ·  quebet.replit.app")

    canvas.restoreState()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def generate_report(data: dict) -> bytes:
    """
    Build a professional PDF circuit analysis report.

    Args:
        data: The full /analyze-smart response data dict, containing:
              issues, risks, suggestions, improvements, score, confidence

    Returns:
        PDF bytes ready to send as an HTTP response.
    """
    buf = io.BytesIO()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=36 * mm,
        bottomMargin=24 * mm,
        title="QUEBET AI Circuit Analysis Report",
        author="QUEBET AI Electronics Engineer",
    )

    styles = _make_styles()
    now = datetime.now().strftime("%d %B %Y  %H:%M UTC")

    issues      = data.get("issues", [])
    risks       = data.get("risks", [])
    suggestions = data.get("suggestions", [])
    improvements = data.get("improvements", [])
    score       = data.get("score", {})
    confidence  = data.get("confidence", "")

    story = []

    # ── Cover block ──────────────────────────────────────────────────────────
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("QUEBET AI Circuit Analysis Report", styles["title"]))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(f"Generated on  {now}", styles["subtitle"]))
    if confidence:
        story.append(Paragraph(f"Confidence:  {confidence}", styles["subtitle"]))
    story.append(Spacer(1, 5 * mm))
    story.append(_hr(styles))

    # ── Design Score ─────────────────────────────────────────────────────────
    if score:
        story.append(Spacer(1, 3 * mm))
        story.append(_section_heading("Design Score", None, styles))
        story.append(Spacer(1, 3 * mm))
        story.append(_score_table(score, styles))
        story.append(Spacer(1, 6 * mm))
        story.append(_hr(styles))

    # ── Issues ───────────────────────────────────────────────────────────────
    story.append(Spacer(1, 3 * mm))
    story.append(_section_heading("Issues Identified", len(issues), styles))
    story.append(Spacer(1, 2 * mm))
    story.append(_numbered_list(issues, styles))
    story.append(Spacer(1, 5 * mm))
    story.append(_hr(styles))

    # ── Risks ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 3 * mm))
    story.append(_section_heading("Risk Factors", len(risks), styles))
    story.append(Spacer(1, 2 * mm))
    story.append(_bullet_list(risks, styles))
    story.append(Spacer(1, 5 * mm))
    story.append(_hr(styles))

    # ── Suggestions ──────────────────────────────────────────────────────────
    if suggestions:
        story.append(Spacer(1, 3 * mm))
        story.append(_section_heading("Suggestions", len(suggestions), styles))
        story.append(Spacer(1, 2 * mm))
        story.append(_numbered_list(suggestions, styles))
        story.append(Spacer(1, 5 * mm))
        story.append(_hr(styles))

    # ── Improvements ─────────────────────────────────────────────────────────
    if improvements:
        story.append(Spacer(1, 3 * mm))
        story.append(_section_heading("Component Improvements", len(improvements), styles))
        story.append(Spacer(1, 3 * mm))
        for i, imp in enumerate(improvements):
            story.append(_improvement_card(i + 1, imp, styles))
            story.append(Spacer(1, 3 * mm))
        story.append(_hr(styles))

    # ── Footer note ──────────────────────────────────────────────────────────
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "This report was automatically generated by QUEBET AI Electronics Engineer. "
        "Always verify AI recommendations with a qualified engineer before implementing changes.",
        styles["footer"],
    ))

    doc.build(story, onFirstPage=_page_chrome, onLaterPages=_page_chrome)
    return buf.getvalue()
