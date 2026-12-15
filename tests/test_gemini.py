from io import BytesIO
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from tests.signed_in import sign_in


@patch.dict("os.environ", {"GEMINI_API_KEY": "test-placeholder"})
class GeminiTests(unittest.TestCase):
    def setUp(self):
        sign_in(self, LOCAL_AI=False)

    @patch("services.chatbot.urllib.request.urlopen")
    def test_history_and_language(self, send):
        send.return_value = BytesIO(b'{"candidates":[{"content":{"parts":[{"text":"Mango"}]}}]}')
        data = {"message":"What was the name?", "language":"te",
                "history":[{"question":"My project is Mango","answer":"OK"}]}
        result = self.client.post("/api/chat", json=data)
        self.assertEqual(result.json["source"], "gemini")
        request = send.call_args.args[0]
        self.assertNotIn("test-placeholder", request.full_url)
        payload = json.loads(request.data)
        self.assertIn("Telugu", payload["systemInstruction"]["parts"][0]["text"])
        self.assertEqual([x["role"] for x in payload["contents"]], ["user","model","user"])

    @patch("services.chatbot.urllib.request.urlopen")
    def test_quota_error(self, send):
        send.side_effect = HTTPError("url", 429, "Quota", {}, None)
        result = self.client.post("/api/chat", json={"message":"Explain Python"})
        self.assertEqual(result.status_code, 503)
        self.assertNotIn("reply", result.json)
