"""Compare job skills with supporting text from a resume."""

from __future__ import annotations

import re
from typing import Any

from data.roles_skills import ROLE_SKILLS
from services.analyzer import ACTION_VERBS, find_skill_match


SENTENCE_BREAK = re.compile(r"(?:\r?\n|\r|[•▪])+|(?<=[.!?])[^\S\r\n]+")
ACTION_VERB = re.compile(r"\b(?:" + "|".join(sorted(ACTION_VERBS)) + r")\b")
MAX_QUOTE_LENGTH = 180


def _quote(sentence: str, match: re.Match[str], action: re.Match[str] | None) -> str:
    if len(sentence) <= MAX_QUOTE_LENGTH:
        return sentence

    start, end = match.span()
    width = MAX_QUOTE_LENGTH - 2
    if action and max(end, action.end()) - min(start, action.start()) <= width:
        start = min(start, action.start())
        end = max(end, action.end())
    left = min(max(0, start - (width - (end - start)) // 2), len(sentence) - width)
    right = left + width
    excerpt = sentence[left:right].strip()
    return ("…" if left else "") + excerpt + ("…" if right < len(sentence) else "")


def compare_skill_evidence(role: str, resume_text: str, job_text: str) -> dict[str, Any]:
    """Classify each role skill named in the job description."""
    spec = ROLE_SKILLS[role]
    job_lower = " ".join(job_text.lower().split())
    sentences = [
        " ".join(sentence.strip(" \t-–—").split())
        for sentence in SENTENCE_BREAK.split(resume_text)
        if sentence.strip()
    ]
    evidence_candidates = []
    for sentence in sentences:
        sentence_lower = sentence.lower()
        evidence_candidates.append((sentence, sentence_lower, ACTION_VERB.search(sentence_lower)))

    # Prefer any action-linked mention over a bare listing.
    evidence_candidates.sort(key=lambda candidate: candidate[2] is None)
    skills = []
    for name in [*spec["core"], *spec["bonus"]]:
        if not find_skill_match(name, job_lower):
            continue

        status, evidence = "missing", None
        for sentence, sentence_lower, action in evidence_candidates:
            match = find_skill_match(name, sentence_lower)
            if match:
                status = "demonstrated" if action else "listed"
                evidence = _quote(sentence, match, action)
                break
        skills.append({"name": name, "status": status, "evidence": evidence})

    named = sum(skill["status"] != "missing" for skill in skills)
    return {
        "skills": skills,
        "coverage": round(100 * named / len(skills)) if skills else 0,
        "demonstrated": sum(skill["status"] == "demonstrated" for skill in skills),
    }
