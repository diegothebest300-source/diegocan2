"""A local chat assistant powered by Ollama, with saved conversation history."""

import json
import os
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_TAGS_URL = os.environ.get("OLLAMA_TAGS_URL", OLLAMA_URL.rsplit("/api/", 1)[0] + "/api/tags")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
DATA_DIR = Path(os.environ.get("DIEGOCAN2_HOME", Path.home() / ".diegocan2"))
HISTORY_FILE = DATA_DIR / "history.json"
SYSTEM_PROMPT = (
    "You are DiegoCan2, a friendly, helpful AI assistant. "
    "Explain things clearly and be encouraging to beginners."
)
MAX_SAVED_CHATS = 20


def ask_ollama(messages, model=MODEL, url=OLLAMA_URL):
    """Send the conversation to Ollama and return the assistant's reply."""
    payload = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
    request = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))
    try:
        content = result["message"]["content"]
    except (KeyError, TypeError) as error:
        raise ValueError("Ollama returned an unexpected response.") from error
    if not isinstance(content, str):
        raise ValueError("Ollama returned a reply in an unexpected format.")
    return content


def list_ollama_models(url=OLLAMA_TAGS_URL):
    """Return the names of models installed on the configured Ollama server."""
    request = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(request, timeout=10) as response:
        result = json.loads(response.read().decode("utf-8"))
    models = result.get("models") if isinstance(result, dict) else None
    if not isinstance(models, list):
        raise ValueError("Ollama returned an unexpected model-list response.")
    names = []
    seen = set()
    for item in models:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if not isinstance(name, str):
            continue
        name = name.strip()
        if name and name not in seen:
            names.append(name)
            seen.add(name)
    return names


def _valid_messages(value):
    """Return supported user and assistant messages from a saved history entry."""
    if not isinstance(value, list):
        return []
    cleaned = []
    for item in value:
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if isinstance(role, str) and role in {"user", "assistant"} and isinstance(content, str):
            cleaned.append({"role": role, "content": content})
    return cleaned


def load_history(path=HISTORY_FILE):
    """Load valid saved conversations. A missing file is a normal first run."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError, json.JSONDecodeError):
        return []
    if not isinstance(data, list):
        return []
    history = []
    for item in data:
        if not isinstance(item, dict):
            continue
        messages = _valid_messages(item.get("messages"))
        if messages:
            history.append({
                "saved_at": str(item.get("saved_at", "Unknown date")),
                "preview": str(item.get("preview", "Conversation"))[:120],
                "messages": messages,
            })
    return history[-MAX_SAVED_CHATS:]


def delete_saved_chat(history, index):
    """Return a copy of history without the conversation at index."""
    if not isinstance(index, int) or isinstance(index, bool):
        raise TypeError("Conversation index must be an integer.")
    if index < 0 or index >= len(history):
        raise IndexError("Conversation does not exist.")
    updated = list(history)
    del updated[index]
    return updated


def save_history(history, path=HISTORY_FILE):
    """Atomically save the most recent conversations to the local history file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=target.parent,
            prefix=target.name + ".", suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            json.dump(history[-MAX_SAVED_CHATS:], temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
        os.replace(temporary_path, target)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def export_conversation(messages, path):
    """Export a conversation as a readable Markdown file."""
    lines = ["# DiegoCan2 conversation", ""]
    for item in _valid_messages(messages):
        speaker = "You" if item["role"] == "user" else "DiegoCan2"
        lines.extend([f"## {speaker}", "", item["content"], ""])
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def main():
    print("\nDiegoCan2 — Local AI Assistant")
    print(f"Model: {MODEL}")
    print("Type /help for commands or /exit to quit. Chats are saved on this computer.\n")
    history = load_history()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    current_history_index = None
    print(f"Loaded {len(history)} saved conversation(s). Use /history to browse them.\n")

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not user_text:
            continue
        command = user_text.split(maxsplit=1)[0].lower()
        if command in {"/exit", "/quit"}:
            print("Goodbye!")
            break
        if command == "/help":
            print("Commands: /help, /new, /reset, /history, /load NUMBER, /exit\n")
            continue
        if command in {"/new", "/reset"}:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            current_history_index = None
            print("Started a fresh conversation. Previous chats remain saved.\n")
            continue
        if command == "/history":
            if not history:
                print("No saved conversations yet.\n")
            else:
                for index, chat in enumerate(history, start=1):
                    print(f"{index}. {chat.get('saved_at', 'Unknown date')} — {chat.get('preview', 'Conversation')}")
                print()
            continue
        if command == "/load":
            parts = user_text.split(maxsplit=1)
            if len(parts) != 2 or not parts[1].isdigit():
                print("Usage: /load NUMBER (see /history)\n")
                continue
            index = int(parts[1]) - 1
            if index < 0 or index >= len(history):
                print("That conversation number does not exist.\n")
                continue
            messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[index]["messages"]
            current_history_index = index
            print("Conversation loaded.\n")
            continue

        messages.append({"role": "user", "content": user_text})
        try:
            answer = ask_ollama(messages)
        except urllib.error.HTTPError as error:
            messages.pop()
            print(f"\nOllama returned HTTP {error.code}. Check that the model is installed.\n")
            continue
        except (urllib.error.URLError, TimeoutError):
            messages.pop()
            print("\nI couldn't reach Ollama. Make sure it is installed and running, then try again.\n")
            continue
        except (ValueError, json.JSONDecodeError) as error:
            messages.pop()
            print(f"\nCould not read Ollama's response: {error}\n")
            continue

        messages.append({"role": "assistant", "content": answer})
        saved_messages = messages[1:]
        record = {
            "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "preview": next((item["content"][:80] for item in saved_messages if item["role"] == "user"), "Conversation"),
            "messages": saved_messages,
        }
        if current_history_index is None:
            history.append(record)
            history = history[-MAX_SAVED_CHATS:]
            current_history_index = len(history) - 1
        else:
            history[current_history_index] = record
        try:
            save_history(history)
        except OSError as error:
            print(f"\nWarning: couldn't save chat history: {error}\n")
        print(f"\nDiegoCan2: {answer}\n")


if __name__ == "__main__":
    main()
