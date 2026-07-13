"""
Generates a downloadable PDF risk report for a single supplier, built
directly from the same risk_engine output the web UI shows — not a
separate hand-maintained template that could drift out of sync with the
actual scoring logic.
"""
import io
from datetime import date
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Flowable
)


class ScoreBar(Flowable):
    """Drawn progress bar, not Unicode block characters — reportlab's base
    fonts don't reliably include block-drawing glyphs (same category of
    issue as the sub/superscript warning in the PDF skill), so draw actual
    rectangles instead of risking missing-glyph boxes in the PDF."""
    def __init__(self, pct: float, width=140, height=9, color="#3b5bdb"):
        super().__init__()
        self.pct = max(0.0, min(pct, 1.0))
        self.width = width
        self.height = height
        self.color = colors.HexColor(color)

    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.roundRect(0, 0, self.width, self.height, 2, fill=1, stroke=0)
        c.setFillColor(self.color)
        c.roundRect(0, 0, self.width * self.pct, self.height, 2, fill=1, stroke=0)

from app.models.models import Supplier
from app.services.risk_engine import compute_risk_score, _cert_status

BREAKDOWN_MAX = {"certifications": 35, "reviews": 30, "stability": 15, "capabilities": 20}


def _score_hex(score: float) -> str:
    if score >= 55:
        return "#059669"   # emerald
    if score >= 35:
        return "#d97706"   # amber
    return "#dc2626"       # red


def generate_supplier_report(supplier: Supplier) -> bytes:
    result = compute_risk_score(supplier)
    score = result["risk_score"]
    breakdown = result["breakdown"]
    notes = result["notes"]

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch, rightMargin=0.7 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ReportTitle", parent=styles["Title"], fontSize=20, spaceAfter=2)
    meta_style = ParagraphStyle("Meta", parent=styles["Normal"], textColor=colors.HexColor("#64748b"), fontSize=9)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=14, spaceAfter=6,
                         textColor=colors.HexColor("#1e293b"))
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14)
    note_style = ParagraphStyle("Note", parent=styles["Normal"], fontSize=9, leading=13,
                                 textColor=colors.HexColor("#475569"))

    story = []

    # Header
    story.append(Paragraph("SupplierIQ Risk Report", title_style))
    story.append(Paragraph(
        f"Generated {date.today().strftime('%B %d, %Y')} · "
        f"Scoring methodology: rule-based, deterministic (see breakdown below)",
        meta_style
    ))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#e2e8f0"), thickness=1))
    story.append(Spacer(1, 12))

    # Supplier identity + score
    header_table = Table(
        [[
            Paragraph(f"<b>{supplier.company_name}</b><br/>"
                      f"{supplier.industry or '—'}<br/>"
                      f"{supplier.city or '—'}, {supplier.state or '—'}", body),
            Paragraph(f"<para align='right'><font size=28 color='{_score_hex(score)}'>"
                      f"<b>{score:.0f}</b></font><font size=11>/100</font></para>", body),
        ]],
        colWidths=[3.8 * inch, 2.0 * inch],
    )
    header_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(header_table)
    story.append(Spacer(1, 6))
    story.append(Paragraph(supplier.description or "", body))
    story.append(Spacer(1, 14))

    # Key facts
    story.append(Paragraph("Company Facts", h2))
    facts = [
        ["Employees", str(supplier.employee_size) if supplier.employee_size else "Not confirmed"],
        ["Founded", str(supplier.year_founded) if supplier.year_founded else "Not confirmed"],
        ["Lead Time", f"{supplier.lead_time_days} days" if supplier.lead_time_days else "Not confirmed"],
        ["International Shipping", "Yes" if supplier.international_shipping else "No"],
    ]
    facts_table = Table(facts, colWidths=[2.2 * inch, 3.6 * inch])
    facts_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#64748b")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#f1f5f9")),
    ]))
    story.append(facts_table)

    # Risk breakdown
    story.append(Paragraph("Risk Score Breakdown", h2))
    breakdown_rows = [["Category", "Score", "Max", ""]]
    for key, val in breakdown.items():
        maxval = BREAKDOWN_MAX[key]
        pct = val / maxval if maxval else 0
        bar_color = "#059669" if pct >= 0.7 else "#d97706" if pct >= 0.4 else "#dc2626"
        breakdown_rows.append([key.capitalize(), f"{val:.1f}", f"{maxval}", ScoreBar(pct, color=bar_color)])
    breakdown_table = Table(breakdown_rows, colWidths=[1.3 * inch, 0.7 * inch, 0.6 * inch, 2.2 * inch])
    breakdown_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#64748b")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, 0), 1, colors.HexColor("#cbd5e1")),
    ]))
    story.append(breakdown_table)

    # Certifications
    story.append(Paragraph("Certifications", h2))
    if not supplier.certifications:
        story.append(Paragraph("None on file.", body))
    else:
        cert_rows = [["Certification", "Status", "Expiration"]]
        for c in supplier.certifications:
            status = _cert_status(c)
            label = {"active": "Active (verified)", "expired": "EXPIRED (verified)",
                     "unverified": "Self-reported, unverified"}[status]
            cert_rows.append([c.name, label, str(c.expiration_date) if c.expiration_date else "—"])
        cert_table = Table(cert_rows, colWidths=[1.8 * inch, 2.4 * inch, 1.6 * inch])
        cert_table.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#64748b")),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LINEBELOW", (0, 0), (-1, 0), 1, colors.HexColor("#cbd5e1")),
        ]))
        story.append(cert_table)

    # Capabilities
    story.append(Paragraph("Capabilities", h2))
    caps = ", ".join(c.capability for c in supplier.capabilities) if supplier.capabilities else "None on file"
    story.append(Paragraph(caps, body))

    # Analyst notes (the actual explainability payoff)
    if notes:
        story.append(Paragraph("Scoring Notes", h2))
        for n in notes:
            story.append(Paragraph(f"• {n}", note_style))

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#e2e8f0"), thickness=1))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Generated by SupplierIQ. Risk score is computed from a deterministic, rule-based model — "
        "not an AI-generated estimate. See scoring notes above for exactly which factors drove this score.",
        meta_style
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()
