# DiegoCan2 — Your Local AI Assistant

A beginner-friendly AI assistant that runs on your Windows PC using [Ollama](https://ollama.com/) and a local language model.

## What it does

- Lets you chat with an AI from your computer.
- Sends messages to Ollama running on your own PC.
- Keeps the first version simple: no account, password, or paid API key required.

## Requirements

1. Windows 10 or 11.
2. Python 3.10 or newer.
3. [Ollama for Windows](https://ollama.com/download).

## Set it up

1. Install and open Ollama.
2. Open PowerShell.
3. Download a model (this example uses a small model):

   ```powershell
   ollama pull qwen2.5:3b
   ```

4. Download or clone this repository, then open PowerShell in its folder.
5. Run the assistant:

   ```powershell
   python app.py
   ```

If Ollama is using a different model, set the model name before starting:

```powershell
$env:OLLAMA_MODEL="your-model-name"
python app.py
```

## Commands inside the assistant

- Type a message and press Enter to chat.
- Type `/reset` to clear the conversation.
- Type `/exit` to quit.

## Privacy and safety

The app talks to the Ollama service on your own computer at `http://localhost:11434`. Your messages are sent to that local service. This starter project does not include cloud accounts, passwords, or API keys.

Never commit passwords, private tokens, or API keys to GitHub.

## Next ideas

- Add voice input and spoken responses.
- Build a simple desktop interface.
- Add optional user accounts only if the app later needs them.
