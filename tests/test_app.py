"""Comprehensive automated tests for Smart Skill and Career Advisor."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from app import create_app


SAMPLE_RESUME = """
Ravi Kumar
ravi@example.com | +91 9876543210 | github.com/ravikumar
Summary: Final-year CS student building web applications.
Skills: HTML, CSS, JavaScript, Python, SQL, Git
Projects: Built a Flask app that reduced manual effort by 40% for 150+ users.
Education: B.Tech Computer Science
"""


class SkillAdvisorFullTest(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_homepage_and_health(self) -> None:
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("SkillAdvisor", r.get_data(as_text=True))

        h = self.client.get("/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.get_json()["status"], "ok")

    def test_analyze_and_multilingual_youtube(self) -> None:
        for lang in ("en", "te", "hi", "ta", "ml", "kn"):
            resp = self.client.post(
                "/api/analyze",
                json={"resume_text": SAMPLE_RESUME, "role": "Full-Stack Developer", "language": lang},
            )
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertGreaterEqual(data["ats_score"], 0)
            self.assertLessEqual(data["ats_score"], 100)
            self.assertIn("Python", data["matched_skills"])
            self.assertTrue(len(data["missing_core"]) > 0)
            self.assertTrue(len(data["learning_resources"]) > 0)
            self.assertIn("youtube.com", data["learning_resources"][0]["videos"][0]["url"])
            self.assertIn("improvements", data)

    def test_before_after_comparison(self) -> None:
        improved = SAMPLE_RESUME + "\nReact, Node.js, TypeScript, REST API, Docker, AWS. Optimized queries by 55%."
        resp = self.client.post(
            "/api/compare",
            json={
                "role": "Full-Stack Developer",
                "language": "en",
                "before_score": 55,
                "after_text": improved,
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertGreater(data["after"], 55)

    def test_roadmap_and_quiz(self) -> None:
        rm = self.client.post(
            "/api/roadmap",
            json={
                "role": "Full-Stack Developer",
                "missing_skills": ["React", "Node.js", "TypeScript"],
                "hours_per_day": 2,
                "weeks": 3,
                "language": "te",
            },
        )
        self.assertEqual(rm.status_code, 200)
        self.assertEqual(len(rm.get_json()["schedule"]), 3)

        qz = self.client.post("/api/quiz", json={"skills": ["Python", "SQL", "React"], "limit": 5})
        self.assertEqual(qz.status_code, 200)
        self.assertEqual(len(qz.get_json()["questions"]), 5)

    def test_multilingual_chat(self) -> None:
        for lang in ("en", "te", "hi", "ta", "ml", "kn"):
            resp = self.client.post(
                "/api/chat",
                json={
                    "message": "How can I improve my ATS score?",
                    "language": lang,
                    "context": {"role": "Full-Stack Developer", "ats_score": 68, "missing_skills": ["React", "Docker"]},
                },
            )
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertEqual(data["language"], lang)
            self.assertTrue(len(data["reply"]) > 10)

    @patch("services.chatbot._try_gemini", return_value=None)
    def test_spoken_ats_reply_distinguishes_missing_and_zero_scores(self, _gemini) -> None:
        for lang in ("en", "te", "hi", "ta", "ml", "kn"):
            query = {"message": "Improve my ATS score", "language": lang}
            intro = self.client.post("/api/chat", json=query).get_json()["reply"]
            self.assertNotIn("/100", intro)
            query["context"] = {"ats_score": 0}
            scored = self.client.post("/api/chat", json=query).get_json()["reply"]
            self.assertIn("0/100", scored)

    def test_input_errors_and_private_responses(self):
        for path, payload in [
            ("compare", {"before_score": "no score"}),
            ("roadmap", {"weeks": 1.5}),
            ("roadmap", {"hours_per_day": 0}),
            ("quiz", {"skills": [None]}),
            ("chat", {"context": []}),
            ("report/pdf", {"analysis": []}),
        ]:
            with self.subTest(path=path):
                response = self.client.post("/api/" + path, json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json)
                self.assertIn("no-store", response.headers["Cache-Control"])

    def test_pdf_report_export(self) -> None:
        analysis = self.client.post(
            "/api/analyze",
            json={"resume_text": SAMPLE_RESUME, "role": "Full-Stack Developer", "language": "en"},
        ).get_json()
        roadmap = self.client.post(
            "/api/roadmap",
            json={"role": "Full-Stack Developer", "missing_skills": analysis["missing_core"], "weeks": 3, "hours_per_day": 2},
        ).get_json()
        pdf_resp = self.client.post("/api/report/pdf", json={"analysis": analysis, "roadmap": roadmap})
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp.mimetype, "application/pdf")
        self.assertTrue(pdf_resp.data.startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
