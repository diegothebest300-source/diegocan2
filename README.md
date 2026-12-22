# DiegoCan2 — Your Local AI Assistant

A beginner-friendly desktop and terminal AI assistant for Windows, powered by [Ollama](https://ollama.com/) and a model running locally on your computer.

## Features

- Chat with a locally hosted Ollama model in a desktop window or terminal.
- Use the built-in Windows launcher to open the desktop app.
- Keep conversation context while the program is running.
- Automatically save up to 20 conversations locally between runs.
- Browse saved chats with `/history` and reopen one with `/load NUMBER`.
- Export desktop conversations as portable Markdown files.
- Save chat history safely using an atomic file replacement, and ignore malformed history entries.
- Start a fresh chat with `/new` or `/reset`.
- Use `/help` and `/exit` commands.
- Configure the model with the `OLLAMA_MODEL` environment variable.
- Configure the Ollama endpoint with `OLLAMA_URL`.
- No cloud account, paid API key, or third-party Python package is required.

## Requirements

- Windows 10 or 11 (other platforms may work).
- Python 3.10 or newer.
- [Ollama](https://ollama.com/download).

## Install and run

1. Install and start Ollama.
2. Open PowerShell and download a model:

   ```powershell
   ollama pull qwen2.5:3b
   ```

3. Download or clone this repository and open its folder.
4. Double-click `Start-DiegoCan2.bat` to open the desktop app.

You can also run `py gui.py` in PowerShell. To use the terminal version, run `py app.py`.

To use another model:

```powershell
$env:OLLAMA_MODEL="your-model-name"
python app.py
```

If Ollama uses a different local address:

```powershell
$env:OLLAMA_URL="http://localhost:11434/api/chat"
python app.py
```

## Desktop app

The desktop window includes a message area, send button, saved-chat list, a new-chat button, and an Export chat option. Exported Markdown files can be opened in any text editor. Press Ctrl+Enter to send a message. It uses Python's built-in Tkinter library, so no extra Python package is required.

## Terminal commands

| Command | Action |
| --- | --- |
| `/help` | Show available commands |
| `/new` or `/reset` | Start a fresh conversation (saved chats remain available) |
| `/history` | List saved conversations |
| `/load NUMBER` | Load a conversation from the history list |
| `/exit` or `/quit` | Exit the assistant |

## Run tests

The test suite uses Python's built-in `unittest` library. Ollama does not need to be running to execute the tests.

```powershell
python -m unittest discover -s tests -v
```

GitHub Actions runs these tests automatically on pushes to `main` and pull requests.

## Privacy and safety

DiegoCan2 sends prompts to the Ollama service configured by `OLLAMA_URL`. With the default configuration, that service runs on your own computer at `localhost`. If you change the endpoint, your messages will be sent to that endpoint.

Conversation history is stored in a local JSON file at `~/.diegocan2/history.json` (or the path set by `DIEGOCAN2_HOME`). It is not encrypted, so use this feature only on a computer account you trust. The app keeps up to 20 conversations. Delete that file to erase saved chats.

This starter app does not ask for passwords or API keys. Never commit credentials, private tokens, or personal data to GitHub. See [SECURITY.md](SECURITY.md).

## Contributing

Bug reports, documentation improvements, and tested code contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. GitHub also provides templates for [bug reports](https://github.com/diegothebest300-source/diegocan2/issues/new?template=bug_report.md), [feature requests](https://github.com/diegothebest300-source/diegocan2/issues/new?template=feature_request.md), and pull requests.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a record of project changes.

## Project status

DiegoCan2 is publicly available as an open-source repository. The developer has tested the desktop app on a Windows PC, and the developer reports that friends have installed it and provided positive feedback. This is early, informal user feedback; the project is still seeking broader adoption and ongoing community contributions. No numbered GitHub Release is currently published. Please report issues with clear reproduction steps.

## Early tester feedback

The developer reports that friends have installed DiegoCan2 and said it works well. This feedback is informal and has not been independently verified. If you try DiegoCan2, please share bugs and suggestions through the GitHub issue templates.
