"""Tests for DiegoCan2's Ollama integration, history, and desktop entry point."""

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


class OllamaModelTests(unittest.TestCase):
    @patch("app.urllib.request.urlopen")
    def test_lists_installed_model_names(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "models": [{"name": "qwen2.5:3b"}, {"name": "llama3.2:3b"}]
        }).encode("utf-8")
        mock_urlopen.return_value = response
        self.assertEqual(
            app.list_ollama_models("http://localhost:11434/api/tags"),
            ["qwen2.5:3b", "llama3.2:3b"],
        )
        self.assertEqual(mock_urlopen.call_args.args[0].get_method(), "GET")

    @patch("app.urllib.request.urlopen")
    def test_ignores_empty_and_duplicate_model_names(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "models": [
                {"name": "qwen2.5:3b"},
                {"name": ""},
                {"name": "   "},
                {"name": "qwen2.5:3b"},
                {"name": 123},
                None,
                {"name": "llama3.2:3b"},
            ]
        }).encode("utf-8")
        mock_urlopen.return_value = response
        self.assertEqual(
            app.list_ollama_models("http://localhost:11434/api/tags"),
            ["qwen2.5:3b", "llama3.2:3b"],
        )

    @patch("app.urllib.request.urlopen")
    def test_rejects_unexpected_model_list(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'{"unexpected": true}'
        mock_urlopen.return_value = response
        with self.assertRaises(ValueError):
            app.list_ollama_models()


class HistoryTests(unittest.TestCase):
    def test_missing_history_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(app.load_history(Path(folder) / "missing.json"), [])

    def test_save_and_load_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "nested" / "history.json"
            history = [{"saved_at": "2026-12-22T00:00:00+00:00", "preview": "Hello", "messages": [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi"},
            ]}]
            app.save_history(history, path)
            self.assertEqual(app.load_history(path), history)

    def test_delete_saved_chat_removes_only_selected_conversation(self):
        history = [
            {"preview": "First", "messages": [{"role": "user", "content": "1"}]},
            {"preview": "Second", "messages": [{"role": "user", "content": "2"}]},
            {"preview": "Third", "messages": [{"role": "user", "content": "3"}]},
        ]
        updated = app.delete_saved_chat(history, 1)
        self.assertEqual([item["preview"] for item in updated], ["First", "Third"])
        self.assertEqual(len(history), 3)

    def test_delete_saved_chat_rejects_invalid_index(self):
        history = [{"messages": [{"role": "user", "content": "Hello"}]}]
        with self.assertRaises(IndexError):
            app.delete_saved_chat(history, 1)
        with self.assertRaises(IndexError):
            app.delete_saved_chat(history, -1)
        with self.assertRaises(TypeError):
            app.delete_saved_chat(history, True)

    def test_history_is_limited_to_twenty_conversations(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            app.save_history([
                {"preview": str(i), "messages": [{"role": "user", "content": str(i)}]}
                for i in range(25)
            ], path)
            self.assertEqual(len(app.load_history(path)), 20)

    def test_invalid_history_entries_are_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            path.write_text(json.dumps([
                None,
                {"messages": "not a list"},
                {"preview": "Good chat", "messages": [
                    {"role": "user", "content": "Hello"},
                    {"role": "system", "content": "Ignore this role"},
                    {"role": "assistant", "content": "Hi"},
                ]},
            ]), encoding="utf-8")
            loaded = app.load_history(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual([m["role"] for m in loaded[0]["messages"]], ["user", "assistant"])

    def test_unhashable_message_roles_are_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            path.write_text(json.dumps([
                {"preview": "Bad role", "messages": [
                    {"role": ["user"], "content": "This should be ignored"},
                    {"role": "user", "content": "Keep this"},
                ]}
            ]), encoding="utf-8")
            loaded = app.load_history(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["messages"], [
                {"role": "user", "content": "Keep this"}
            ])

    def test_invalid_utf8_history_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            path.write_bytes(b"\xff\xfe\xfa")
            self.assertEqual(app.load_history(path), [])

    def test_export_conversation_writes_markdown(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "chat.md"
            app.export_conversation([
                {"role": "user", "content": "How are you?"},
                {"role": "assistant", "content": "I'm doing well."},
            ], path)
            exported = path.read_text(encoding="utf-8")
            self.assertIn("## You", exported)
            self.assertIn("How are you?", exported)
            self.assertIn("## DiegoCan2", exported)
            self.assertIn("I'm doing well.", exported)


class DesktopAppTests(unittest.TestCase):
    def test_desktop_module_imports_without_opening_a_window(self):
        import gui
        self.assertTrue(callable(gui.main))


if __name__ == "__main__":
    unittest.main()
