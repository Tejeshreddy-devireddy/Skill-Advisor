"""Generate a clean, downloadable PDF Career Report using ReportLab."""

from __future__ import annotations

import io
from html import escape
from datetime import date
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def _report_text(value, depth=0):
    """ReportLab parses paragraph markup. Only the template may supply markup."""
    if depth > 10:
        raise ValueError("Report nesting exceeds the expected structure.")
    if isinstance(value, str):
        return escape(value)
    if isinstance(value, list):
        return [_report_text(item, depth + 1) for item in value]
    if isinstance(value, dict):
        return {key: _report_text(item, depth + 1) for key, item in value.items()}
    return value


def build_career_report_pdf(payload: dict[str, Any]) -> bytes:
    """Render an executive-grade Career Report PDF and return its bytes."""
    payload = _report_text(payload)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="SkillAdvisor Career Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SATitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#163D32"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "SASubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    h2_style = ParagraphStyle(
        "SAH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#163D32"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SABody",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#334155"),
        leading=14,
        spaceAfter=4,
    )

    analysis = payload.get("analysis") or {}
    roadmap = payload.get("roadmap") or {}

    role = analysis.get("role", "Target Role")
    ats_before = analysis.get("ats_score", 0)
    ats_after = analysis.get("projected_ats_score", ats_before)
    lang_info = analysis.get("language_info") or {"name": "English"}
    matched = analysis.get("matched_skills") or []
    missing_core = analysis.get("missing_core") or []
    suggestions = (analysis.get("improvements") or {}).get("suggestions") or []

    story = [
        Paragraph("SkillAdvisor — Career Readiness Report", title_style),
        Paragraph(
            f"Target Role: <b>{role}</b> &nbsp;|&nbsp; Learning Language: <b>{lang_info.get('name', 'English')}</b> &nbsp;|&nbsp; Date: {date.today().isoformat()}",
            subtitle_style,
        ),
    ]

    # ATS Summary Table
    summary_data = [
        ["Current ATS Score", "Projected After Improvements", "Matched Skills", "Missing Core Skills"],
        [f"{ats_before} / 100", f"{ats_after} / 100 (+{max(0, ats_after - ats_before)})", str(len(matched)), str(len(missing_core))],
    ]
    summary_table = Table(summary_data, colWidths=[43 * mm, 50 * mm, 38 * mm, 42 * mm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163D32")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 11),
                ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#163D32")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 10))

    # Breakdown
    breakdown = analysis.get("score_breakdown") or {}
    if breakdown:
        story.append(Paragraph("ATS Score Breakdown", h2_style))
        bd_rows = [["Dimension", "Score"]]
        for key in ("keywords", "structure", "impact", "formatting"):
            item = breakdown.get(key)
            if item:
                bd_rows.append([item["label"], f"{item['score']} / {item['max']}"])
        bd_table = Table(bd_rows, colWidths=[125 * mm, 48 * mm])
        bd_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(bd_table)

    # Skills
    story.append(Paragraph("Skill Gap Summary", h2_style))
    story.append(Paragraph(f"<b>Matched Skills:</b> {', '.join(matched) if matched else 'None detected'}", body_style))
    story.append(Paragraph(f"<b>Missing Core Skills:</b> {', '.join(missing_core) if missing_core else 'None — great coverage!'}", body_style))

    # Resume Improvements
    if suggestions:
        story.append(Paragraph("Resume Improvement Recommendations", h2_style))
        for idx, s in enumerate(suggestions[:6], start=1):
            story.append(
                Paragraph(
                    f"{idx}. <b>[{s.get('priority', 'Medium')}] {s.get('title', '')}</b> — {s.get('detail', '')}",
                    body_style,
                )
            )

    # YouTube Links
    resources = analysis.get("learning_resources") or []
    if resources:
        story.append(Paragraph(f"Recommended YouTube Resources ({lang_info.get('name', 'English')})", h2_style))
        for res in resources[:8]:
            videos = res.get("videos") or []
            if videos:
                v = videos[0]
                if not str(v.get("url", "")).startswith("https://www.youtube.com/results?"):
                    continue
                story.append(
                    Paragraph(
                        f"&bull; <b>{res.get('skill')}:</b> <link href=\"{v.get('url')}\" color=\"#087557\">{v.get('title')}</link>",
                        body_style,
                    )
                )

    # Learning Roadmap
    schedule = roadmap.get("schedule") or []
    if schedule:
        story.append(Paragraph("Personalized Learning Roadmap", h2_style))
        story.append(
            Paragraph(
                f"{roadmap.get('weeks', len(schedule))} weeks &middot; {roadmap.get('hours_per_day', 2)} hrs/day &middot; Total ~{roadmap.get('total_hours', 0)} hrs",
                subtitle_style,
            )
        )
        if len(schedule) > 16 or sum(len(wk.get("tasks") or []) for wk in schedule) > 500:
            raise ValueError("Roadmap exceeds report limits.")
        for wk in schedule:
            story.append(Paragraph(f"<b>Week {wk.get('week')}: {wk.get('focus')}</b> ({wk.get('hours')}h)", body_style))
            for t in wk.get("tasks") or []:
                story.append(Paragraph(f"&nbsp;&nbsp;&ndash; {t}", body_style))

    doc.build(story)
    return buffer.getvalue()
