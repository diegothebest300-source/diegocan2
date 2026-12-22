"""A local chat assistant powered by Ollama, with saved conversation history."""

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
DATA_DIR = Path(os.environ.get("DIEGOCAN2_HOME", Path.home() / ".diegocan2"))
HISTORY_FILE = DATA_DIR / "history.json"
SYSTEM_PROMPT = (
    "You are DiegoCan2, a friendly, helpful AI assistant. "
    "Explain things clearly and be encouraging to beginners."
)


def ask_ollama(messages, model=MODEL, url=OLLAMA_URL):
    """Send the conversation to Ollama and return the assistant's reply."""
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
    }).encode("utf-8")
    request = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))
    try:
        return result["message"]["content"]
    except (KeyError, TypeError) as error:
        raise ValueError("Ollama returned an unexpected response.") from error


def load_history(path=HISTORY_FILE):
    """Load saved conversations. A missing history file is a normal first run."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        return []


def save_history(history, path=HISTORY_FILE):
    """Save the most recent 20 conversations locally."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(history[-20:], ensure_ascii=False, indent=2), encoding="utf-8"
    )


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
                    print(f"{index}. {chat.get('saved_at', 'Unknown date')} — "
                          f"{chat.get('preview', 'Conversation')}")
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
            "preview": next(
                (item["content"][:80] for item in saved_messages if item["role"] == "user"),
                "Conversation",
            ),
            "messages": saved_messages,
        }
        if current_history_index is None:
            history.append(record)
            history = history[-20:]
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
