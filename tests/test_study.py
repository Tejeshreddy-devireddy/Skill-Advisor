import re
import unittest
from io import BytesIO

from pypdf import PdfReader

from data.quiz_bank import GENERAL_QUESTIONS, QUIZ_BANK, build_quiz
from services.pdf_report import build_career_report_pdf
from services.roadmap import generate_roadmap


class StudyTests(unittest.TestCase):
    def test_weekly_budget(self):
        for count in (1, 5, 10, 100):
            skills = [f"Skill {i}" for i in range(count)]
            for weeks in range(1, 13):
                schedule = generate_roadmap("Full-Stack Developer", skills + skills[:1],
                                            0.5, weeks)["schedule"]
                self.assertEqual(len(schedule), weeks)
                self.assertEqual([s for w in schedule for s in w["skills"]], skills)
                self.assertEqual(len({w["focus"] for w in schedule}), weeks)
                for week in schedule:
                    if week["skills"]:
                        times = re.findall(r"\((\d+) min\)", " ".join(week["tasks"]))
                        self.assertEqual(sum(map(int, times)), 180)

    def test_quiz_uses_all_available_questions(self):
        available = {q["question"] for bank in [*QUIZ_BANK.values(), GENERAL_QUESTIONS] for q in bank}
        quiz = build_quiz([], 30)
        self.assertEqual(len(quiz), min(len(available), 30))
        self.assertEqual(len(quiz), len({q["question"] for q in quiz}))

    def test_pdf_includes_last_task(self):
        plan = generate_roadmap("Full-Stack Developer", ["Python", "SQL"], weeks=1)
        plan["schedule"][0]["tasks"][-1] = "Final SQL checkpoint"
        report = build_career_report_pdf({"analysis": {"role": plan["role"]}, "roadmap": plan})
        text = " ".join(page.extract_text() for page in PdfReader(BytesIO(report)).pages)
        self.assertIn("Final SQL checkpoint", text)
