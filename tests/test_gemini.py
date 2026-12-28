import os
import sys
import unittest
from pathlib import Path
from unittest import mock

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gemini


def reply(status=200, body=None, text=""):
    response = mock.Mock(status_code=status, text=text)
    response.json.return_value = body
    return response


GOOD_BODY = {"choices": [{"message": {"content": "Trade for a RB."}}]}


class AskGeminiTests(unittest.TestCase):
    def ask(self, response=None, error=None, **env):
        env = {"GEMINI_API_KEY": "test-key", **env}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch(
            "gemini.requests.post", return_value=response, side_effect=error
        ) as post:
            try:
                return gemini.ask_gemini("How is my team?")
            finally:
                self.post = post

    def test_returns_reply_and_uses_default_model(self):
        self.assertEqual(self.ask(reply(body=GOOD_BODY)), "Trade for a RB.")
        sent = self.post.call_args.kwargs
        self.assertEqual(sent["json"]["model"], gemini.DEFAULT_MODEL)
        self.assertEqual(sent["headers"]["Authorization"], "Bearer test-key")

    def test_does_not_send_sampling_settings(self):
        # Gemini 3.6 ignores these, and Google says later models will reject them.
        self.ask(reply(body=GOOD_BODY))
        self.assertEqual(set(self.post.call_args.kwargs["json"]), {"model", "messages"})

    def test_model_can_be_overridden(self):
        self.ask(reply(body=GOOD_BODY), GEMINI_MODEL="some-newer-model")
        self.assertEqual(self.post.call_args.kwargs["json"]["model"], "some-newer-model")

    def test_blank_override_falls_back_to_default(self):
        self.ask(reply(body=GOOD_BODY), GEMINI_MODEL=" ")
        self.assertEqual(self.post.call_args.kwargs["json"]["model"], gemini.DEFAULT_MODEL)

    def test_missing_key_fails_without_a_request(self):
        with self.assertRaisesRegex(gemini.GeminiError, "GEMINI_API_KEY"):
            self.ask(GEMINI_API_KEY="")
        self.post.assert_not_called()

    def test_retired_model_names_the_model_and_the_fix(self):
        with self.assertRaisesRegex(gemini.GeminiError, "gemini-2.0-flash.*GEMINI_MODEL"):
            self.ask(reply(404), GEMINI_MODEL="gemini-2.0-flash")

    def test_other_errors_keep_the_status_and_text(self):
        with self.assertRaisesRegex(gemini.GeminiError, "429: quota"):
            self.ask(reply(429, text="quota"))

    def test_connection_failure(self):
        with self.assertRaisesRegex(gemini.GeminiError, "Could not reach"):
            self.ask(error=requests.Timeout("timed out"))

    def test_unreadable_or_empty_replies(self):
        for body in ({}, {"choices": []}, {"choices": [{"message": {"content": None}}]}):
            with self.subTest(body=body), self.assertRaises(gemini.GeminiError):
                self.ask(reply(body=body))


if __name__ == "__main__":
    unittest.main()
