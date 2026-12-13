"""Resume analyzer: skill matching, ATS scoring, and AI improvement suggestions."""

from __future__ import annotations

import re
from typing import Any

from data.roles_skills import LANGUAGES, ROLE_SKILLS, SKILL_SYNONYMS, get_youtube_links

SECTION_KEYWORDS = {
    "Summary": ["summary", "objective", "profile", "about me"],
    "Skills": ["skills", "technical skills", "technologies", "tech stack", "competencies"],
    "Experience": ["experience", "internship", "work history", "employment"],
    "Projects": ["projects", "academic projects", "portfolio"],
    "Education": ["education", "b.tech", "bachelor", "master", "degree", "university", "college"],
}

ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "created", "led", "optimized",
    "reduced", "increased", "improved", "automated", "deployed", "architected",
    "delivered", "analyzed", "launched", "engineered", "collaborated", "migrated",
}


def find_skill_match(skill: str, text_lower: str) -> re.Match[str] | None:
    terms = SKILL_SYNONYMS.get(skill, [skill.lower()])
    for term in terms:
        if len(term) <= 2 or any(ch in term for ch in ".+#/"):
            pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
        else:
            pattern = r"\b" + re.escape(term) + r"\b"
        match = re.search(pattern, text_lower)
        if match:
            return match
    return None


def _match_skill(skill: str, text_lower: str) -> bool:
    return find_skill_match(skill, text_lower) is not None


def _detect_sections(text_lower: str) -> tuple[list[str], list[str]]:
    found, missing = [], []
    for label, keywords in SECTION_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            found.append(label)
        else:
            missing.append(label)
    return found, missing


def _build_improvements(
    role: str,
    matched_core: list[str],
    missing_core: list[str],
    missing_bonus: list[str],
    missing_sections: list[str],
    has_email: bool,
    has_phone: bool,
    has_links: bool,
    metrics_count: int,
    verb_count: int,
    word_count: int,
) -> dict[str, Any]:
    suggestions: list[dict[str, str]] = []

    if missing_core:
        top_missing = ", ".join(missing_core[:5])
        suggestions.append(
            {
                "category": "Keywords",
                "priority": "High",
                "title": f"Add core {role} skills",
                "detail": (
                    f"Learn and showcase {top_missing} inside your Skills section and at least one project bullet."
                ),
            }
        )

    if missing_bonus:
        suggestions.append(
            {
                "category": "Keywords",
                "priority": "Medium",
                "title": "Strengthen bonus keywords",
                "detail": f"Adding familiarity with {', '.join(missing_bonus[:4])} can improve shortlist ranking.",
            }
        )

    if missing_sections:
        suggestions.append(
            {
                "category": "Formatting",
                "priority": "High",
                "title": "Add missing standard sections",
                "detail": f"ATS parsers expect clear headings. Add: {', '.join(missing_sections)}.",
            }
        )

    if metrics_count < 3:
        suggestions.append(
            {
                "category": "Content",
                "priority": "High",
                "title": "Quantify your achievements",
                "detail": (
                    f"Only {metrics_count} measurable metric(s) detected. Aim for 3–5 numbers such as "
                    "\"reduced latency by 35%\", \"served 1,000+ users\", or \"improved accuracy to 92%\"."
                ),
            }
        )

    if verb_count < 4:
        suggestions.append(
            {
                "category": "Content",
                "priority": "Medium",
                "title": "Lead bullets with strong action verbs",
                "detail": "Replace \"Worked on\" or \"Helped with\" with Built, Engineered, Optimized, Automated, or Deployed.",
            }
        )

    contact_gaps = []
    if not has_email:
        contact_gaps.append("email address")
    if not has_phone:
        contact_gaps.append("phone number")
    if not has_links:
        contact_gaps.append("LinkedIn/GitHub URL")
    if contact_gaps:
        suggestions.append(
            {
                "category": "Formatting",
                "priority": "High",
                "title": "Complete contact header",
                "detail": f"Include your {', '.join(contact_gaps)} at the top of the resume.",
            }
        )

    if word_count < 180:
        suggestions.append(
            {
                "category": "Formatting",
                "priority": "Medium",
                "title": "Expand thin descriptions",
                "detail": f"Your resume has ~{word_count} words. Target 300–600 concise, high-signal words for a 1-page student resume.",
            }
        )
    elif word_count > 850:
        suggestions.append(
            {
                "category": "Formatting",
                "priority": "Low",
                "title": "Tighten resume length",
                "detail": f"Your resume has ~{word_count} words. Trim repetitive bullets to stay crisp and scannable.",
            }
        )

    # Generate ready-to-copy improved summary & sample bullets
    focus_skills = (matched_core[:4] + missing_core[:2])[:5]
    skills_phrase = ", ".join(focus_skills) if focus_skills else role
    improved_summary = (
        f"Aspiring {role} with hands-on experience in {skills_phrase}. "
        f"Focused on building reliable, user-centered solutions with clean code and measurable impact."
    )

    sample_bullets = [
        f"Built an end-to-end {role} project using {focus_skills[0] if focus_skills else 'modern tools'}, improving task completion speed by 30%.",
        f"Implemented automated testing and structured documentation with {focus_skills[1] if len(focus_skills) > 1 else 'Git'}, reducing post-release bugs by 25%.",
        f"Collaborated in a team sprint to deliver features ahead of schedule, supporting 500+ test records with reliable performance.",
    ]

    return {
        "suggestions": suggestions,
        "improved_summary": improved_summary,
        "sample_bullets": sample_bullets,
    }


def analyze_resume(resume_text: str, role: str, lang_code: str = "en") -> dict[str, Any]:
    """Perform full skill gap analysis, ATS scoring, and improvement planning."""
    if role not in ROLE_SKILLS:
        role = "Full-Stack Developer"
    lang = lang_code if lang_code in LANGUAGES else "en"

    clean_text = (resume_text or "").strip()
    text_lower = clean_text.lower()
    words = re.findall(r"\b\w+\b", clean_text)
    word_count = len(words)

    spec = ROLE_SKILLS[role]
    core_skills: list[str] = list(spec["core"])  # type: ignore[arg-type]
    bonus_skills: list[str] = list(spec["bonus"])  # type: ignore[arg-type]

    matched_core = [s for s in core_skills if _match_skill(s, text_lower)]
    missing_core = [s for s in core_skills if s not in matched_core]
    matched_bonus = [s for s in bonus_skills if _match_skill(s, text_lower)]
    missing_bonus = [s for s in bonus_skills if s not in matched_bonus]

    # Pillar 1: Keyword & Skill Match (0–45)
    core_ratio = len(matched_core) / max(len(core_skills), 1)
    bonus_ratio = len(matched_bonus) / max(len(bonus_skills), 1)
    keyword_score = round(min(45, core_ratio * 37 + bonus_ratio * 8))

    # Pillar 2: Structure & Sections (0–20)
    found_sections, missing_sections = _detect_sections(text_lower)
    structure_score = round((len(found_sections) / len(SECTION_KEYWORDS)) * 20)

    # Pillar 3: Quantified Impact & Action Verbs (0–20)
    metrics_matches = re.findall(r"\b\d+(?:\.\d+)?%|\b\d+\+|\$\d+", clean_text)
    metrics_count = len(metrics_matches)
    verb_count = sum(1 for v in ACTION_VERBS if re.search(rf"\b{v}\b", text_lower))
    impact_score = min(20, min(metrics_count * 3, 12) + min(verb_count * 2, 8))

    # Pillar 4: Formatting & Contact Details (0–15)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", clean_text))
    has_phone = bool(re.search(r"(?:\+?\d[\d\s-]{8,}\d)", clean_text))
    has_links = bool(re.search(r"(github\.com|linkedin\.com|https?://)", text_lower))
    length_ok = 180 <= word_count <= 900
    formatting_score = (
        (4 if has_email else 0)
        + (4 if has_phone else 0)
        + (4 if has_links else 0)
        + (3 if length_ok else (1 if word_count >= 100 else 0))
    )

    ats_score = max(0, min(100, keyword_score + structure_score + impact_score + formatting_score))

    # Projected improved score (Before vs After comparison)
    projected_keyword = min(45, keyword_score + min(len(missing_core) * 4, 18))
    projected_structure = 20
    projected_impact = min(20, max(impact_score + 6, 16))
    projected_formatting = 15
    projected_ats_score = max(
        ats_score,
        min(96, projected_keyword + projected_structure + projected_impact + projected_formatting),
    )

    # Multilingual YouTube recommendations for missing skills
    learning_resources = [
        {
            "skill": skill,
            "priority": "Core",
            "videos": get_youtube_links(skill, lang),
        }
        for skill in missing_core
    ] + [
        {
            "skill": skill,
            "priority": "Bonus",
            "videos": get_youtube_links(skill, lang),
        }
        for skill in missing_bonus[:3]
    ]

    improvements = _build_improvements(
        role=role,
        matched_core=matched_core,
        missing_core=missing_core,
        missing_bonus=missing_bonus,
        missing_sections=missing_sections,
        has_email=has_email,
        has_phone=has_phone,
        has_links=has_links,
        metrics_count=metrics_count,
        verb_count=verb_count,
        word_count=word_count,
    )

    return {
        "role": role,
        "role_description": spec["description"],
        "language": lang,
        "language_info": LANGUAGES[lang],
        "word_count": word_count,
        "ats_score": ats_score,
        "projected_ats_score": projected_ats_score,
        "score_breakdown": {
            "keywords": {"score": keyword_score, "max": 45, "label": "Keyword & Skill Match"},
            "structure": {"score": structure_score, "max": 20, "label": "Structure & Sections"},
            "impact": {"score": impact_score, "max": 20, "label": "Impact & Action Verbs"},
            "formatting": {"score": formatting_score, "max": 15, "label": "Formatting & Contact"},
        },
        "matched_skills": matched_core + matched_bonus,
        "matched_core": matched_core,
        "matched_bonus": matched_bonus,
        "missing_core": missing_core,
        "missing_bonus": missing_bonus,
        "found_sections": found_sections,
        "missing_sections": missing_sections,
        "learning_resources": learning_resources,
        "improvements": improvements,
        "comparison": {
            "before": ats_score,
            "after_projected": projected_ats_score,
            "gain": projected_ats_score - ats_score,
        },
    }
