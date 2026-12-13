"""Tests for matching job skills against resume evidence."""

import unittest

from app import create_app


class SkillEvidenceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = create_app().test_client()
        self.payload = {
            "role": "Full-Stack Developer",
            "resume_text": (
                "Skills: React, PostgreSQL, Git\n"
                "Built a dashboard using React.js. Docker fundamentals."
            ),
            "job_text": "Experience with ReactJS, SQL, Docker, and TypeScript.",
        }

    def test_classifies_mentions_and_prefers_action_evidence(self) -> None:
        response = self.client.post("/api/evidence", json=self.payload)
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result["coverage"], 75)
        self.assertEqual(result["demonstrated"], 1)
        self.assertEqual(
            {skill["name"]: (skill["status"], skill["evidence"]) for skill in result["skills"]},
            {
                "React": ("demonstrated", "Built a dashboard using React.js."),
                "SQL": ("listed", "Skills: React, PostgreSQL, Git"),
                "Docker": ("listed", "Docker fundamentals."),
                "TypeScript": ("missing", None),
            },
        )

    def test_returns_zero_when_job_names_no_role_skills(self) -> None:
        response = self.client.post(
            "/api/evidence", json={**self.payload, "job_text": "Strong communication skills."}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"skills": [], "coverage": 0, "demonstrated": 0})

    def test_rejects_invalid_input(self) -> None:
        for payload in (
            [],
            {},
            {**self.payload, "role": "Unknown"},
            {**self.payload, "role": []},
            {**self.payload, "resume_text": " "},
            {**self.payload, "job_text": 123},
            {**self.payload, "job_text": "a" * 30_001},
        ):
            with self.subTest(payload=payload):
                response = self.client.post("/api/evidence", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_long_quote_keeps_the_skill(self) -> None:
        response = self.client.post(
            "/api/evidence",
            json={
                **self.payload,
                "resume_text": "Built " + "workflows with " * 30 + "React.js.",
                "job_text": "React",
            },
        )
        skill = response.get_json()["skills"][0]
        self.assertEqual(skill["status"], "demonstrated")
        self.assertIn("React.js", skill["evidence"])
        self.assertLessEqual(len(skill["evidence"]), 180)
