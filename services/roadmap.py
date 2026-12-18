"""Personalized learning roadmap generator."""

from __future__ import annotations

from typing import Any

from data.roles_skills import LANGUAGES, ROLE_SKILLS, get_youtube_links


def generate_roadmap(
    role: str,
    missing_skills: list[str],
    hours_per_day: float = 2.0,
    weeks: int = 4,
    lang_code: str = "en",
) -> dict[str, Any]:
    """Generate a structured week-by-week learning schedule."""
    if role not in ROLE_SKILLS:
        role = "Full-Stack Developer"
    lang = lang_code if lang_code in LANGUAGES else "en"
    hours = max(0.5, min(float(hours_per_day or 2.0), 8.0))
    total_weeks = max(1, min(int(weeks or 4), 12))

    skills = list(dict.fromkeys(s.strip() for s in missing_skills if s.strip()))
    if not skills:
        # Fall back to refreshing core skills if user already matched everything
        skills = list(ROLE_SKILLS[role]["bonus"])[:4]  # type: ignore[arg-type]

    days_per_week = 6
    weekly_minutes = round(hours * days_per_week * 60)
    total_hours = round(weekly_minutes * total_weeks / 60, 1)
    roadmap_weeks: list[dict[str, Any]] = []
    milestones = [
        "Define a project and write acceptance criteria",
        "Design the first working prototype",
        "Implement the core workflow",
        "Handle edge cases and invalid input",
        "Write automated tests",
        "Measure and improve performance",
        "Review accessibility and usability",
        "Document setup and usage",
        "Collect feedback and address issues",
        "Prepare a portfolio demo",
        "Practice explaining your design decisions",
    ]
    study_weeks = min(len(skills), total_weeks)
    for w in range(1, total_weeks + 1):
        if w > study_weeks:
            step = w - study_weeks - 1
            final = w == total_weeks
            focus = "Portfolio and interview practice" if final else milestones[step]
            tasks = [
                f"Build or finish a {role} project using {', '.join(skills[:3])}.",
                "Add a resume bullet describing the result.",
                "Practice explaining the project in a mock interview.",
            ] if final else [
                f"{focus} for your {role} project.",
                f"Record a project example demonstrating {skills[step % len(skills)]}.",
            ]
            roadmap_weeks.append(dict(week=w, focus=focus, skills=[], tasks=tasks,
                                      hours=weekly_minutes / 60, resources=[]))
            continue

        # Split uneven skill counts across weeks, then distribute leftover minutes.
        count, extra = divmod(len(skills), study_weeks)
        start = (w - 1) * count + min(w - 1, extra)
        week_skills = skills[start:start + count + int(w <= extra)]
        minutes, remainder = divmod(weekly_minutes, len(week_skills))
        tasks: list[str] = []
        resources: list[dict[str, str]] = []
        for i, sk in enumerate(week_skills):
            budget = minutes + int(i < remainder)
            if budget < 5:
                tasks.append(f"Review the key ideas of {sk} ({budget} min).")
            else:
                watch, practice = round(budget * 0.45), round(budget * 0.35)
                tasks.append(f"Watch a {sk} tutorial in {LANGUAGES[lang]['name']} ({watch} min).")
                tasks.append(f"Practice {sk} with a hands-on exercise ({practice} min).")
                tasks.append(f"Summarize and test yourself on {sk} ({budget - watch - practice} min).")
            links = get_youtube_links(sk, lang)
            if links:
                resources.append({"skill": sk, "title": links[0]["title"], "url": links[0]["url"]})

        roadmap_weeks.append(
            {
                "week": w,
                "focus": " + ".join(week_skills),
                "skills": week_skills,
                "hours": weekly_minutes / 60,
                "tasks": tasks,
                "resources": resources,
            }
        )

    return {
        "role": role,
        "language": lang,
        "language_name": LANGUAGES[lang]["name"],
        "hours_per_day": hours,
        "weeks": total_weeks,
        "total_hours": total_hours,
        "schedule": roadmap_weeks,
    }
