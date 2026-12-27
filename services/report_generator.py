"""Professional SaaS-styled downloadable PDF report generator using ReportLab."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Brand palette matching SkillBridge SaaS UI
PRIMARY = colors.HexColor("#4F46E5")     # Soft Indigo/Blue
PURPLE = colors.HexColor("#7C3AED")      # Accent Purple
DARK = colors.HexColor("#1E293B")        # Slate Dark
MUTED = colors.HexColor("#64748B")       # Slate Muted
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#E2E8F0")
GREEN_BG = colors.HexColor("#DCFCE7")
GREEN_TXT = colors.HexColor("#166534")
AMBER_BG = colors.HexColor("#FEF3C7")
AMBER_TXT = colors.HexColor("#92400E")
RED_BG = colors.HexColor("#FEE2E2")
RED_TXT = colors.HexColor("#991B1B")


def _safe(text) -> str:
    return escape(str(text or ""))


def generate_skill_gap_pdf(report, user, resume, matches, output_path: str) -> str:
    """Create a polished PDF Skill Gap Analysis Report and save it to output_path."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.6 * cm,
        title=f"SkillBridge Report - {report.job_title}",
        author="SkillBridge AI Resume Skill Gap Analyzer",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SBTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=colors.white,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "SBSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=colors.HexColor("#E0E7FF"),
    )
    h2_style = ParagraphStyle(
        "SBH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SBBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        textColor=DARK,
        leading=14,
    )
    small_style = ParagraphStyle(
        "SBSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        textColor=MUTED,
        leading=12,
    )

    story = []

    # Branded Header Banner
    banner = Table(
        [
            [
                Paragraph("SkillBridge — Skill Gap Analysis Report", title_style),
            ],
            [
                Paragraph(
                    f"Analyze Your Skills. Discover Your Potential. Build Your Future. &nbsp;|&nbsp; "
                    f"Generated {report.created_at.strftime('%d %b %Y, %H:%M UTC')}",
                    subtitle_style,
                ),
            ],
        ],
        colWidths=[17.8 * cm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
                ("LEFTPADDING", (0, 0), (-1, -1), 16),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("TOPPADDING", (0, 0), (0, 0), 14),
                ("BOTTOMPADDING", (0, 1), (0, 1), 14),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 14))

    # Candidate & Role Summary Grid
    info_data = [
        [Paragraph("<b>Candidate</b>", small_style), Paragraph(_safe(user.full_name), body_style),
         Paragraph("<b>Target Job Role</b>", small_style), Paragraph(_safe(report.job_title), body_style)],
        [Paragraph("<b>Email</b>", small_style), Paragraph(_safe(user.email), body_style),
         Paragraph("<b>Resume File</b>", small_style), Paragraph(_safe(resume.original_filename), body_style)],
        [Paragraph("<b>Education</b>", small_style),
         Paragraph(_safe(f"{user.current_course or user.education_level}"), body_style),
         Paragraph("<b>Matching Engine</b>", small_style),
         Paragraph(_safe(report.engine_used), small_style)],
    ]
    info_table = Table(info_data, colWidths=[2.8 * cm, 6.1 * cm, 3.0 * cm, 5.9 * cm])
    info_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(info_table)
    story.append(Spacer(1, 12))

    # KPI Score Strip
    kpi_data = [
        [
            Paragraph(f"<font size='18' color='#4F46E5'><b>{report.compatibility_score:.1f}%</b></font><br/><font size='8' color='#64748B'>Compatibility Score</font>", ParagraphStyle("k1", alignment=1)),
            Paragraph(f"<font size='18' color='#1E293B'><b>{report.total_required}</b></font><br/><font size='8' color='#64748B'>Required Skills</font>", ParagraphStyle("k2", alignment=1)),
            Paragraph(f"<font size='18' color='#166534'><b>{report.matched_count}</b></font><br/><font size='8' color='#64748B'>Exact Matches</font>", ParagraphStyle("k3", alignment=1)),
            Paragraph(f"<font size='18' color='#92400E'><b>{report.partial_count}</b></font><br/><font size='8' color='#64748B'>Partial Matches</font>", ParagraphStyle("k4", alignment=1)),
            Paragraph(f"<font size='18' color='#991B1B'><b>{report.missing_count}</b></font><br/><font size='8' color='#64748B'>Missing Skills</font>", ParagraphStyle("k5", alignment=1)),
        ]
    ]
    kpi_table = Table(kpi_data, colWidths=[3.56 * cm] * 5)
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(kpi_table)

    # How the score was calculated
    story.append(Paragraph("Scoring Methodology", h2_style))
    story.append(Paragraph(_safe(report.score_explanation), body_style))

    # Resume Skills Snapshot
    resume_skill_names = [s.skill_name for s in resume.skills.order_by("skill_name")]
    story.append(Paragraph("Extracted Resume Skills", h2_style))
    skills_str = ", ".join(resume_skill_names) if resume_skill_names else "No skills recorded."
    story.append(Paragraph(_safe(skills_str), body_style))

    # Detailed Skill Comparison Table
    story.append(Paragraph("Detailed Skill Comparison", h2_style))
    table_rows = [
        [
            Paragraph("<b>Required Skill</b>", small_style),
            Paragraph("<b>Importance</b>", small_style),
            Paragraph("<b>Status</b>", small_style),
            Paragraph("<b>Matched Skill</b>", small_style),
            Paragraph("<b>Similarity</b>", small_style),
            Paragraph("<b>Notes</b>", small_style),
        ]
    ]
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF2FF")),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]

    for idx, m in enumerate(matches, start=1):
        status_label = {"exact": "Matched", "partial": "Partial", "missing": "Missing"}.get(
            m.match_status, m.match_status.title()
        )
        bg = {"exact": GREEN_BG, "partial": AMBER_BG, "missing": RED_BG}.get(m.match_status, LIGHT_BG)
        fg = {"exact": GREEN_TXT, "partial": AMBER_TXT, "missing": RED_TXT}.get(m.match_status, DARK)
        style_cmds.append(("BACKGROUND", (2, idx), (2, idx), bg))
        style_cmds.append(("TEXTCOLOR", (2, idx), (2, idx), fg))
        table_rows.append(
            [
                Paragraph(_safe(m.required_skill), small_style),
                Paragraph(_safe(m.importance), small_style),
                Paragraph(f"<b>{status_label}</b>", ParagraphStyle(f"st{idx}", parent=small_style, textColor=fg)),
                Paragraph(_safe(m.matched_resume_skill or "—"), small_style),
                Paragraph(f"{m.similarity_score * 100:.0f}%", small_style),
                Paragraph(_safe(m.reason), small_style),
            ]
        )

    cmp_table = Table(table_rows, colWidths=[3.0 * cm, 1.9 * cm, 1.9 * cm, 2.7 * cm, 1.8 * cm, 6.5 * cm], repeatRows=1)
    cmp_table.setStyle(TableStyle(style_cmds))
    story.append(cmp_table)

    # Missing Skills & Learning Recommendations
    gap_items = [m for m in matches if m.match_status in ("missing", "partial")]
    if gap_items:
        priority_rank = {"High": 0, "Medium": 1, "Low": 2}
        gap_items.sort(key=lambda x: (priority_rank.get(x.priority, 3), x.required_skill))

        story.append(Paragraph("Recommended Learning Roadmap", h2_style))
        rec_rows = [
            [
                Paragraph("<b>Skill to Build</b>", small_style),
                Paragraph("<b>Priority</b>", small_style),
                Paragraph("<b>Status</b>", small_style),
                Paragraph("<b>Recommended Resource</b>", small_style),
            ]
        ]
        for m in gap_items:
            res_text = _safe(m.recommended_resource_title or "Search official docs & build a mini-project")
            if m.recommended_resource_url:
                res_text += f"<br/><font color='#4F46E5'>{_safe(m.recommended_resource_url)}</font>"
            rec_rows.append(
                [
                    Paragraph(_safe(m.required_skill), small_style),
                    Paragraph(f"<b>{_safe(m.priority)}</b>", small_style),
                    Paragraph(_safe(m.match_status.title()), small_style),
                    Paragraph(res_text, small_style),
                ]
            )
        rec_table = Table(rec_rows, colWidths=[3.4 * cm, 2.0 * cm, 2.2 * cm, 10.2 * cm], repeatRows=1)
        rec_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3E8FF")),
                    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(rec_table)

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "Generated by SkillBridge — AI Resume Skill Gap Analyzer. "
            "Compatibility scores are computed deterministically from your extracted resume skills and the selected job requirements.",
            small_style,
        )
    )

    doc.build(story)
    return output_path
