"""Tests for DiegoCan2's Ollama integration."""

import json
import unittest
from unittest.mock import MagicMock, patch

import app


class AskOllamaTests(unittest.TestCase):
    @patch("app.urllib.request.urlopen")
    def test_sends_messages_and_returns_reply(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "message": {"content": "Hello from the test model!"}
        }).encode("utf-8")
        mock_urlopen.return_value = response

        messages = [{"role": "user", "content": "Hello"}]
        answer = app.ask_ollama(messages, model="test-model")

        self.assertEqual(answer, "Hello from the test model!")
        request = mock_urlopen.call_args.args[0]
        sent = json.loads(request.data.decode("utf-8"))
        self.assertEqual(sent["model"], "test-model")
        self.assertEqual(sent["messages"], messages)
        self.assertFalse(sent["stream"])
        self.assertEqual(request.get_method(), "POST")

    @patch("app.urllib.request.urlopen")
    def test_rejects_unexpected_response(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'{"unexpected": true}'
        mock_urlopen.return_value = response

        with self.assertRaises(ValueError):
            app.ask_ollama([])


if __name__ == "__main__":
    unittest.main()
