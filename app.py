"""A simple terminal chat assistant powered by a local Ollama model."""

import json
import os
import urllib.error
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")


def ask_ollama(messages):
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "stream": False,
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))
        return result["message"]["content"]


def main():
    print("\nDiegoCan2 — Local AI Assistant")
    print(f"Model: {MODEL}")
    print("Type /reset to clear chat, or /exit to quit.\n")

    messages = [{
        "role": "system",
        "content": "You are DiegoCan2, a friendly, helpful AI assistant. "
                   "Explain things clearly and be encouraging to beginners.",
    }]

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
        if user_text.lower() == "/reset":
            messages = messages[:1]
            print("Chat cleared.\n")
            continue

        messages.append({"role": "user", "content": user_text})

        try:
            answer = ask_ollama(messages)
            messages.append({"role": "assistant", "content": answer})
            print(f"\nDiegoCan2: {answer}\n")
        except urllib.error.URLError:
            messages.pop()
            print(
                "\nI couldn't reach Ollama. Make sure Ollama is installed "
                "and running, then try again.\n"
            )
        except (KeyError, json.JSONDecodeError, TimeoutError) as error:
            messages.pop()
            print(f"\nSomething went wrong: {error}\n")


if __name__ == "__main__":
    main()
