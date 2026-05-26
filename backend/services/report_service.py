import json
import io
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from sqlalchemy.orm import Session
from models.document import Document
from models.analysis import AnalysisResult


def _get_risk_color(score: int) -> str:
    if score <= 30:
        return "#22C55E"
    elif score <= 60:
        return "#EAB308"
    else:
        return "#EF4444"


def _get_risk_label(score: int) -> str:
    if score <= 30:
        return "Low Risk"
    elif score <= 60:
        return "Medium Risk"
    else:
        return "High Risk"


def generate_report(document_id: int, db: Session) -> io.BytesIO:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise ValueError("Document not found")

    results = db.query(AnalysisResult).filter(AnalysisResult.document_id == document_id).all()
    results_map = {}
    for r in results:
        results_map[r.pass_type] = r.result_json

    buffer = io.BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=24, spaceAfter=20, alignment=TA_CENTER)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading1'], fontSize=18, spaceAfter=12, textColor=HexColor("#1E293B"))
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'], fontSize=11, spaceAfter=6, leading=14)
    small_style = ParagraphStyle('Small', parent=styles['Normal'], fontSize=9, textColor=HexColor("#666666"))
    center_style = ParagraphStyle('Center', parent=styles['Normal'], fontSize=12, alignment=TA_CENTER)

    elements = []

    # Page 1 - Title page
    elements.append(Spacer(1, 1*inch))
    elements.append(Paragraph("Legal Document Analysis Report", title_style))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"<b>Document:</b> {doc.original_filename}", center_style))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"<b>Analysis Date:</b> {doc.upload_date.strftime('%B %d, %Y')}", center_style))
    elements.append(Spacer(1, 30))

    risk_score = doc.risk_score or 0
    risk_color = _get_risk_color(risk_score)
    risk_label = _get_risk_label(risk_score)

    risk_style = ParagraphStyle('RiskScore', parent=styles['Title'], fontSize=48, textColor=HexColor(risk_color), alignment=TA_CENTER)
    elements.append(Paragraph(f"{risk_score}/100", risk_style))
    elements.append(Paragraph(f"<b>{risk_label}</b>", center_style))

    elements.append(PageBreak())

    # Page 2 - Summary
    summary_text = results_map.get("summary", "No summary available.")
    elements.append(Paragraph("Plain Language Summary", heading_style))
    elements.append(Spacer(1, 10))
    for line in summary_text.split("\n"):
        line = line.strip()
        if line:
            # Clean markdown bullet points
            if line.startswith("- ") or line.startswith("* "):
                line = "• " + line[2:]
            elif line.startswith("•"):
                pass
            elements.append(Paragraph(line, body_style))
    elements.append(PageBreak())

    # Risky Clauses
    elements.append(Paragraph("Risky Clauses Identified", heading_style))
    elements.append(Spacer(1, 10))
    try:
        risks = json.loads(results_map.get("risks", "[]"))
        if not risks:
            elements.append(Paragraph("No risky clauses detected ✓", body_style))
        else:
            for i, clause in enumerate(risks, 1):
                severity = clause.get("severity", "LOW")
                elements.append(Paragraph(f"<b>Clause {i} [{severity}]:</b>", body_style))
                elements.append(Paragraph(f"<i>\"{clause.get('clause', 'N/A')}\"</i>", body_style))
                elements.append(Paragraph(f"Risk: {clause.get('explanation', 'N/A')}", body_style))
                elements.append(Spacer(1, 10))
    except (json.JSONDecodeError, TypeError):
        elements.append(Paragraph("Could not parse risk analysis.", body_style))
    elements.append(PageBreak())

    # Obligations
    elements.append(Paragraph("Obligations by Party", heading_style))
    elements.append(Spacer(1, 10))
    try:
        obligations = json.loads(results_map.get("obligations", "[]"))
        if obligations:
            table_data = [["Party", "Obligations"]]
            for ob in obligations:
                party = ob.get("party", "Unknown")
                obs_list = ob.get("obligations", [])
                obs_text = "\n".join([f"• {o}" for o in obs_list])
                table_data.append([party, obs_text])

            t = Table(table_data, colWidths=[1.5*inch, 5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor("#1E293B")),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor("#F8FAFC")]),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(t)
        else:
            elements.append(Paragraph("No obligations extracted.", body_style))
    except (json.JSONDecodeError, TypeError):
        elements.append(Paragraph("Could not parse obligations.", body_style))
    elements.append(PageBreak())

    # Key Dates
    elements.append(Paragraph("Key Dates & Deadlines", heading_style))
    elements.append(Spacer(1, 10))
    try:
        dates = json.loads(results_map.get("dates", "[]"))
        if dates:
            table_data = [["Event", "Date/Timeframe", "Consequence if Missed"]]
            for d in dates:
                table_data.append([
                    d.get("event", "N/A"),
                    d.get("date_or_timeframe", "N/A"),
                    d.get("consequence_if_missed", "Not specified")
                ])
            t = Table(table_data, colWidths=[2*inch, 2*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor("#1E293B")),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor("#F8FAFC")]),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(t)
        else:
            elements.append(Paragraph("No dates or deadlines found.", body_style))
    except (json.JSONDecodeError, TypeError):
        elements.append(Paragraph("Could not parse dates.", body_style))
    elements.append(PageBreak())

    # Questions
    elements.append(Paragraph("Questions to Ask Before Signing", heading_style))
    elements.append(Spacer(1, 10))
    try:
        questions = json.loads(results_map.get("questions", "[]"))
        if questions:
            for i, q in enumerate(questions, 1):
                elements.append(Paragraph(f"<b>{i}.</b> {q}", body_style))
                elements.append(Spacer(1, 6))
        else:
            elements.append(Paragraph("No questions generated.", body_style))
    except (json.JSONDecodeError, TypeError):
        elements.append(Paragraph("Could not parse questions.", body_style))

    elements.append(Spacer(1, 30))
    elements.append(Paragraph("Generated by Legal Document Simplifier — This is not legal advice.", small_style))

    pdf.build(elements)
    buffer.seek(0)
    return buffer
