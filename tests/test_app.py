"""Tests for DiegoCan2's Ollama integration and local history."""

import json
import tempfile
import unittest
from pathlib import Path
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


class HistoryTests(unittest.TestCase):
    def test_missing_history_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(app.load_history(Path(folder) / "missing.json"), [])

    def test_save_and_load_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "nested" / "history.json"
            history = [{"preview": "Hello", "messages": [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi"},
            ]}]
            app.save_history(history, path)
            self.assertEqual(app.load_history(path), history)

    def test_history_is_limited_to_twenty_conversations(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            app.save_history([{"preview": str(i)} for i in range(25)], path)
            self.assertEqual(len(app.load_history(path)), 20)


if __name__ == "__main__":
    unittest.main()
\n\nclass DesktopAppTests(unittest.TestCase):
    def test_desktop_module_can_be_imported_without_starting_window(self):
        import gui
        self.assertTrue(callable(gui.main))


if __name__ == "__main__":\n    unittest.main()\n