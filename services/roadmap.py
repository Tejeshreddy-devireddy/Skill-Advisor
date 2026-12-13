"""Personalized learning roadmap generator."""

from __future__ import annotations

import math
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
    total_weeks = max(1, min(int(weeks or 4), 16))

    skills = [s.strip() for s in missing_skills if s and s.strip()]
    if not skills:
        # Fall back to refreshing core skills if user already matched everything
        skills = list(ROLE_SKILLS[role]["bonus"])[:4]  # type: ignore[arg-type]

    days_per_week = 6
    total_hours = round(hours * days_per_week * total_weeks, 1)
    hours_per_skill = round(total_hours / len(skills), 1)

    roadmap_weeks: list[dict[str, Any]] = []
    skill_idx = 0

    for w in range(1, total_weeks + 1):
        # Assign 1–2 skills per week cleanly
        week_skills: list[str] = []
        slots = max(1, math.ceil(len(skills) / total_weeks))
        while len(week_skills) < slots and skill_idx < len(skills):
            week_skills.append(skills[skill_idx])
            skill_idx += 1

        if not week_skills:
            # Final polish / capstone week
            tasks = [
                f"Build a portfolio mini-project combining key {role} skills.",
                "Update your resume with quantified bullet points from your project.",
                "Take the Skill Assessment Quiz to validate readiness.",
                "Do a mock interview Q&A session using the Voice Advisor Chatbot.",
            ]
            roadmap_weeks.append(
                {
                    "week": w,
                    "focus": "Capstone Project & Resume Polish",
                    "skills": [],
                    "hours": round(hours * days_per_week, 1),
                    "tasks": tasks,
                    "resources": [],
                }
            )
            continue

        tasks: list[str] = []
        resources: list[dict[str, str]] = []
        for sk in week_skills:
            tasks.append(f"Watch core {sk} tutorial in {LANGUAGES[lang]['name']} (~{round(hours_per_skill * 0.45, 1)}h).")
            tasks.append(f"Practice {sk} with a small hands-on exercise (~{round(hours_per_skill * 0.35, 1)}h).")
            tasks.append(f"Summarize notes & test yourself on {sk} (~{round(hours_per_skill * 0.2, 1)}h).")
            links = get_youtube_links(sk, lang)
            if links:
                resources.append({"skill": sk, "title": links[0]["title"], "url": links[0]["url"]})

        roadmap_weeks.append(
            {
                "week": w,
                "focus": " + ".join(week_skills),
                "skills": week_skills,
                "hours": round(hours * days_per_week, 1),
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
