from unittest.mock import patch
from tests import test_accounts
import unittest


class VoiceTests(unittest.TestCase):
    setUp = test_accounts.AccountsTest.setUp
    signup = test_accounts.AccountsTest.signup
    csrf_token = test_accounts.AccountsTest.csrf_token

    def post(self, **overrides):
        payload = {"source": "hi", "language": "te", "text": "नमस्ते", "voice": "natural", **overrides}
        return self.client.post("/api/voice", json=payload, headers={"X-CSRF-Token": self.token})

    @patch("services.voice.synthesize", return_value=b"audio")
    @patch("services.voice.translate", return_value="నమస్కారం")
    def test_selected_voice_and_translation(self, translate, synth):
        self.signup()
        self.token = self.csrf_token("/workspace")
        self.assertEqual(self.post().data, b"audio")
        translate.assert_called_once_with("नमस्ते", "hi", "te")
        synth.assert_called_once_with("నమస్కారం", "te-IN-ShrutiNeural", 1)
        self.assertEqual(self.post(voice="device").json["text"], "నమస్కారం")
        self.assertEqual(synth.call_count, 1)
        self.assertEqual(self.post(language="zz").status_code, 400)
        self.token = "bad"
        self.assertEqual(self.post().status_code, 403)
