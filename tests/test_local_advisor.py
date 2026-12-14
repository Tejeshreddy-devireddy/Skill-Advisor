import json
import unittest
from unittest.mock import patch

from tests.signed_in import sign_in
from services.chatbot import _detect_intent


class LocalAdvisorTests(unittest.TestCase):
    def setUp(self):
        sign_in(self, LOCAL_AI=True)

    @patch("services.local_advisor.available", return_value=True)
    @patch("services.local_advisor.ask", return_value="Mango")
    def test_follow_up(self, ask, available):
        history = [{"question": "My project is Mango", "answer": "Got it."}]
        response = self.client.post("/api/chat", json={"message": "What is its name?", "history": history})
        self.assertEqual(response.json["source"], "local")
        self.assertEqual(response.json["reply"], "Mango")
        self.assertEqual(ask.call_args.args[-1], history)

    def test_history_limits(self):
        for history in (1, [{}], [{"question": "test", "answer": 1}],
                        [{"question": "test", "answer": "sample"}] * 7):
            response = self.client.post("/api/chat", json={"message": "Hello", "history": history})
            self.assertEqual(response.status_code, 400)

    @patch("services.local_advisor.available", return_value=True)
    @patch("services.local_advisor.ask", side_effect=TimeoutError)
    def test_no_canned_answer_on_timeout(self, ask, available):
        response = self.client.post("/api/chat", json={"message": "Explain gravity"})
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("reply", response.json)

    def test_fallback_matches_whole_words(self):
        self.assertEqual(_detect_intent("How do I improve this resume?"), "resume")
        self.assertEqual(_detect_intent("Hi!"), "greeting")

    @patch("services.local_advisor.available", return_value=True)
    @patch("services.local_advisor.stream", return_value=iter(["First sentence.", "Next sentence."]))
    def test_streamed_reply(self, stream, available):
        response = self.client.post("/api/chat", json={"message":"Explain this", "stream":True})
        self.assertEqual(response.mimetype, "application/x-ndjson")
        self.assertEqual([json.loads(line) for line in response.response],
                         [{"text":"First sentence."}, {"text":"Next sentence."}, {"done":True}])
