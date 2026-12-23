import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, HRFlowable, Table, TableStyle

def build_ats_resume_pdf(data):
    buf = io.BytesIO()
    PRIMARY = colors.HexColor("#1E3A5F")
    DARK = colors.HexColor("#111827")
    BODY = colors.HexColor("#1F2937")
    MUTED = colors.HexColor("#4B5563")
    BORDER = colors.HexColor("#CBD5E1")

    page_w, page_h = A4
    lm = rm = 18 * mm
    tm = bm = 16 * mm
    cw = page_w - lm - rm

    doc = BaseDocTemplate(buf, pagesize=A4, leftMargin=lm, rightMargin=rm, topMargin=tm, bottomMargin=bm)
    frame = Frame(lm, bm, cw, page_h - tm - bm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame])])

    s_name = ParagraphStyle("Name", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=4)
    s_contact = ParagraphStyle("Contact", fontName="Helvetica", fontSize=9.6, leading=13, textColor=MUTED, alignment=TA_CENTER, spaceAfter=1.5)
    s_sec = ParagraphStyle("Sec", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=PRIMARY, spaceBefore=14, spaceAfter=3)
    s_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=10.2, leading=14.8, textColor=BODY, spaceAfter=4)
    s_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=DARK)
    s_date = ParagraphStyle("Date", fontName="Helvetica-Bold", fontSize=9.6, leading=14, textColor=MUTED, alignment=TA_RIGHT)
    s_sub = ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.6, leading=13, textColor=MUTED, spaceAfter=5)
    s_bul = ParagraphStyle("Bul", fontName="Helvetica", fontSize=10.1, leading=14.6, textColor=BODY, leftIndent=14, bulletIndent=4, spaceAfter=4)

    def sec(title):
        return [Paragraph(title.upper(), s_sec), HRFlowable(width="100%", thickness=0.9, color=BORDER, spaceBefore=0, spaceAfter=6)]

    def row2(left, right):
        t = Table([[Paragraph(left, s_title), Paragraph(right, s_date)]], colWidths=[cw * 0.72, cw * 0.28])
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),1)]))
        return t

    story = [Paragraph(data.get("name", "Your Name"), s_name)]
    if data.get("location"):
        story.append(Paragraph(data["location"], s_contact))
    contact = " | ".join(x for x in [data.get("phone",""), data.get("email","")] if x)
    if contact:
        story.append(Paragraph(contact, s_contact))
    links = " | ".join(x for x in [data.get("linkedin",""), data.get("github","")] if x)
    if links:
        story.append(Paragraph(links, s_contact))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=4, spaceAfter=6))

    if data.get("summary"):
        story.extend(sec("Professional Summary"))
        story.append(Paragraph(data["summary"], s_body))

    if data.get("skills"):
        story.extend(sec("Skills"))
        story.append(Paragraph(data["skills"], s_body))

    if data.get("exp_title"):
        story.extend(sec("Project / Experience"))
        story.append(row2(data["exp_title"], data.get("exp_date", "")))
        if data.get("exp_loc"):
            story.append(Paragraph(data["exp_loc"], s_sub))
        for line in data.get("exp_bullets", "").splitlines():
            line = line.strip().lstrip("-•").strip()
            if line:
                story.append(Paragraph(line, s_bul, bulletText="•"))

    if data.get("degree"):
        story.extend(sec("Education"))
        story.append(row2(data["degree"], data.get("grad_year", "")))
        if data.get("college"):
            story.append(Paragraph(data["college"], s_sub))

    if data.get("activities"):
        story.extend(sec("Activities & Interests"))
        for line in data["activities"].splitlines():
            line = line.strip().lstrip("-•").strip()
            if line:
                story.append(Paragraph(line, s_bul, bulletText="•"))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()
