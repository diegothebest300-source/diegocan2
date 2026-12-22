"""A simple terminal chat assistant powered by a local Ollama model."""

import json
import os
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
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
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    try:
        return result["message"]["content"]
    except (KeyError, TypeError) as error:
        raise ValueError("Ollama returned an unexpected response.") from error


def main():
    print("\nDiegoCan2 — Local AI Assistant")
    print(f"Model: {MODEL}")
    print("Type /reset to clear chat, /help for commands, or /exit to quit.\n")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_text:
            continue
        if user_text.lower() in {"/exit", "/quit"}:
            print("Goodbye!")
            break
        if user_text.lower() == "/help":
            print("Commands: /help, /reset, /exit\n")
            continue
        if user_text.lower() == "/reset":
            messages = messages[:1]
            print("Chat cleared.\n")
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
            print(
                "\nI couldn't reach Ollama. Make sure it is installed and running, "
                "then try again.\n"
            )
            continue
        except (ValueError, json.JSONDecodeError) as error:
            messages.pop()
            print(f"\nCould not read Ollama's response: {error}\n")
            continue

        messages.append({"role": "assistant", "content": answer})
        print(f"\nDiegoCan2: {answer}\n")


if __name__ == "__main__":
    main()
