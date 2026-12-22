import io
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

NAVY = colors.HexColor("#0f2342")
BLUE = colors.HexColor("#1d4ed8")
GOLD = colors.HexColor("#c8963e")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")


def _build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CollegeTitle",
        fontName="Helvetica-Bold",
        fontSize=16,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="CollegeSub",
        fontName="Helvetica",
        fontSize=9,
        textColor=SLATE,
        alignment=TA_CENTER,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="DocTitle",
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=NAVY,
        spaceBefore=10,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="BodyClean",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="SectionHead",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        textColor=BLUE,
        spaceBefore=10,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="SmallMeta",
        fontName="Helvetica",
        fontSize=8.5,
        textColor=SLATE,
        alignment=TA_RIGHT,
    ))
    styles.add(ParagraphStyle(
        name="FooterNote",
        fontName="Helvetica-Oblique",
        fontSize=8,
        textColor=SLATE,
        alignment=TA_CENTER,
    ))
    return styles


def _header_elements(styles, college_name, subtitle="Smart Campus – Official Information Portal"):
    return [
        Paragraph(college_name.upper(), styles["CollegeTitle"]),
        Paragraph(subtitle, styles["CollegeSub"]),
        Paragraph("42 University Avenue, Knowledge Park, Pune – 411004  |  NAAC 'A+' Accredited  |  info@crestview.edu", styles["CollegeSub"]),
        HRFlowable(width="100%", thickness=2, color=NAVY, spaceAfter=2),
        HRFlowable(width="100%", thickness=0.8, color=GOLD, spaceAfter=12),
    ]


def generate_notice_pdf(notice, college_name="Crestview College of Science & Technology") -> io.BytesIO:
    """Generate a professionally styled official PDF for a notice."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title=notice.title,
    )
    styles = _build_styles()
    story = _header_elements(styles, college_name, "OFFICIAL NOTICE BOARD CIRCULAR")

    ref_no = f"CCST/{notice.publish_date.year}/{notice.category[:3].upper()}/{notice.id:04d}"
    dept_label = notice.department.name if notice.department else "All Departments"
    meta_table = Table(
        [
            ["Ref. No.:", ref_no, "Date:", notice.publish_date.strftime("%d %B %Y")],
            ["Category:", notice.category, "Department:", dept_label],
            ["Priority:", "IMPORTANT" if notice.is_important else "Standard",
             "Valid Until:", notice.expiry_date.strftime("%d %B %Y") if notice.expiry_date else "Open"],
        ],
        colWidths=[2.3 * cm, 6.4 * cm, 2.5 * cm, 5.8 * cm],
    )
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("TEXTCOLOR", (2, 0), (2, -1), NAVY),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    story.append(Paragraph(notice.title, styles["DocTitle"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER, spaceAfter=10))

    for para in (notice.content or "").splitlines():
        if para.strip():
            safe_text = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe_text, styles["BodyClean"]))

    story.append(Spacer(1, 24))
    author_name = notice.author.full_name if notice.author else "Office of the Registrar"
    story.append(Paragraph(f"<b>Issued by:</b> {author_name}", styles["BodyClean"]))
    story.append(Paragraph("Crestview College of Science & Technology", styles["BodyClean"]))
    story.append(Spacer(1, 18))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        f"Generated digitally by Smart Campus Portal on {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
        styles["FooterNote"],
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_calendar_pdf(events, term_label="Academic Year 2026–27",
                          college_name="Crestview College of Science & Technology") -> io.BytesIO:
    """Generate a formatted PDF export of the academic calendar."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1.6 * cm, leftMargin=1.6 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title=f"Academic Calendar – {term_label}",
    )
    styles = _build_styles()
    story = _header_elements(styles, college_name, f"ACADEMIC CALENDAR — {term_label.upper()}")

    data = [["Start Date", "End Date", "Category", "Event Title", "Scope"]]
    for ev in events:
        end_str = ev.end_date.strftime("%d %b %Y") if ev.end_date and ev.end_date != ev.start_date else "—"
        dept_str = ev.department.code if ev.department else "ALL"
        data.append([
            ev.start_date.strftime("%d %b %Y"),
            end_str,
            ev.event_type,
            Paragraph(ev.title, ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.5, leading=11)),
            dept_str,
        ])

    table = Table(data, colWidths=[2.6 * cm, 2.6 * cm, 3.4 * cm, 7.6 * cm, 1.6 * cm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, 0), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        f"Total Scheduled Entries: {len(events)}  |  Generated {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
        styles["FooterNote"],
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


def write_sample_resource_pdf(filepath: str, title: str, category: str, department_name: str,
                              subject_code: str, semester: str, sections: list,
                              college_name="Crestview College of Science & Technology") -> int:
    """Write a rich, realistic PDF file to disk for seeded student resources / notices."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title=title,
    )
    styles = _build_styles()
    story = _header_elements(styles, college_name, f"STUDENT RESOURCE CENTER — {category.upper()}")

    meta = Table(
        [
            ["Department:", department_name, "Semester:", semester],
            ["Subject Code:", subject_code or "GEN-001", "Document Type:", category],
        ],
        colWidths=[2.7 * cm, 6.8 * cm, 2.7 * cm, 4.8 * cm],
    )
    meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("TEXTCOLOR", (2, 0), (2, -1), NAVY),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(meta)
    story.append(Spacer(1, 12))
    story.append(Paragraph(title, styles["DocTitle"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=GOLD, spaceAfter=10))

    for heading, body_lines in sections:
        story.append(Paragraph(heading, styles["SectionHead"]))
        for line in body_lines:
            safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, styles["BodyClean"]))

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "Crestview College of Science & Technology  |  Smart Campus Digital Repository  |  For Academic Use",
        styles["FooterNote"],
    ))
    doc.build(story)
    return os.path.getsize(filepath)
