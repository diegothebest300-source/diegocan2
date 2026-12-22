# DiegoCan2 — Your Local AI Assistant

[![Tests](https://github.com/diegothebest300-source/diegocan2/actions/workflows/tests.yml/badge.svg)](https://github.com/diegothebest300-source/diegocan2/actions/workflows/tests.yml)
[![Windows build](https://github.com/diegothebest300-source/diegocan2/actions/workflows/windows-build.yml/badge.svg)](https://github.com/diegothebest300-source/diegocan2/actions/workflows/windows-build.yml)
[![Latest release](https://img.shields.io/github/v/release/diegothebest300-source/diegocan2)](https://github.com/diegothebest300-source/diegocan2/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A beginner-friendly desktop and terminal AI assistant for Windows, powered by [Ollama](https://ollama.com/) and an AI model running locally on your computer.

## Why DiegoCan2?

Local AI tools can be confusing when you're getting started. DiegoCan2 aims to make chatting with a locally hosted model approachable: install Ollama, download a model, and launch a simple desktop app. Your prompts go to the Ollama endpoint you configure instead of a paid cloud AI API.

## Features

- Chat with a locally hosted Ollama model in a desktop window or terminal.
- Use the built-in Windows launcher to open the desktop app.
- Keep conversation context while the program is running.
- Automatically save up to 20 conversations locally between runs.
- Browse, reopen, and delete saved chats in the desktop app; use `/history` and `/load NUMBER` in the terminal.
- Copy the latest assistant reply to your clipboard with one click.
- Export desktop conversations as portable Markdown files.
- Start a fresh chat with the New Chat button or `/new` / `/reset`.
- Configure the model with the `OLLAMA_MODEL` environment variable.
- Configure the Ollama endpoint with `OLLAMA_URL`.
- Discover installed Ollama models and switch models directly from the desktop app.
- No cloud account, paid API key, or third-party Python package is required.

## Requirements

- Windows 10 or 11 (other platforms may work, but Windows is the primary target).
- Python 3.10 or newer.
- [Ollama](https://ollama.com/download).

## Install and run

1. Install Ollama from [ollama.com/download](https://ollama.com/download).
2. Open PowerShell and download the default model:

   ```powershell
   ollama pull qwen2.5:3b
   ```

3. Download the project using Git, or use GitHub's **Code → Download ZIP** option and extract the folder.
4. To install it into your Windows user account, double-click `Install-DiegoCan2.bat`. This creates a DiegoCan2 folder under your local Programs directory and adds Desktop and Start Menu shortcuts. It does not require administrator permission.
5. To run it without installing, double-click `Start-DiegoCan2.bat` in the extracted project folder.

You can also open PowerShell in the project folder and run:

```powershell
py gui.py
```

To use the terminal version:

```powershell
py app.py
```

### Choose a different model

First download the model with Ollama, then set its name before launching DiegoCan2:

```powershell
ollama pull llama3.2:3b
$env:OLLAMA_MODEL="llama3.2:3b"
py gui.py
```

### Configure the Ollama address

The default endpoint is `http://localhost:11434/api/chat`. If your Ollama server uses another compatible chat endpoint, set:

```powershell
$env:OLLAMA_URL="http://localhost:11434/api/chat"
py gui.py
```

## Desktop app

The Windows installer checks that Python 3.10 or newer is available, copies the app into your local Programs folder, and creates Desktop and Start Menu shortcuts. It does not silently download AI models or install software. If Ollama is missing, it opens the official Ollama download page. The desktop window includes a message area, Send button, saved-chat list, New Chat button, Copy last reply, and Export chat options. Use **Setup help** for first-time Ollama instructions. Use **Refresh models** to find models already installed in Ollama, then select one from the model list before sending a message. Startup checks do not interrupt you with pop-up errors; use Refresh models for a detailed warning when troubleshooting. Exported Markdown files can be opened in any text editor. Press Ctrl+Enter to send a message. The interface uses Python's built-in Tkinter library, so no extra Python package is required.

### Portable Windows executable

A Windows desktop build can be created automatically by the **Windows desktop build** workflow. Open its [Actions page](https://github.com/diegothebest300-source/diegocan2/actions/workflows/windows-build.yml), choose **Run workflow**, and download the `DiegoCan2-Windows` artifact when the run succeeds. Version tags beginning with `v` also publish the executable and ZIP package to a GitHub Release.

The portable build removes the need to install Python separately. **Ollama and an AI model are still required**; they are not bundled in the executable. Read `START-HERE.txt` in the ZIP before launching it. The first build must pass GitHub Actions and be tested on a clean Windows computer before being described as a verified release.

## Terminal commands

| Command | Action |
| --- | --- |
| `/help` | Show available commands |
| `/new` or `/reset` | Start a fresh conversation (saved chats remain available) |
| `/history` | List saved conversations |
| `/load NUMBER` | Load a conversation from the history list |
| `/exit` or `/quit` | Exit the assistant |

## Troubleshooting

If the app cannot connect, first make sure Ollama is installed and running. Confirm that your model is available with `ollama list`; if it is missing, run `ollama pull qwen2.5:3b`. More help is in [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Run tests

The test suite uses Python's built-in `unittest` library. Ollama does not need to be running to execute the tests.

```powershell
py -m unittest discover -s tests -v
```

GitHub Actions runs Python syntax checks and unit tests on Windows and Ubuntu for pushes to `main` and pull requests. On Windows, CI also checks the PowerShell installer for syntax errors.

## Privacy and safety

DiegoCan2 sends prompts to the Ollama service configured by `OLLAMA_URL`. With the default configuration, that service runs on your own computer at `localhost`. If you change the endpoint, your messages will be sent to that endpoint; only use an endpoint you trust.

Conversation history is stored in a local JSON file at `~/.diegocan2/history.json` (or the path set by `DIEGOCAN2_HOME`). It is not encrypted, so use this feature only on a computer account you trust. The app keeps up to 20 conversations. Delete that file to erase saved chats.

This starter app does not ask for passwords or API keys. Never commit credentials, private tokens, or personal data to GitHub. See [SECURITY.md](SECURITY.md).

## Contributing

Bug reports, documentation improvements, and tested code contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Use the GitHub templates for [bug reports](https://github.com/diegothebest300-source/diegocan2/issues/new?template=bug_report.md) and [feature requests](https://github.com/diegothebest300-source/diegocan2/issues/new?template=feature_request.md).

## Help improve DiegoCan2

The project is actively seeking practical feedback from people who try it. If you use DiegoCan2, consider reporting what worked, what confused you, and which Ollama model and Windows/Python versions you tested. Please share only information you have permission to share.

- [Suggest an improvement](https://github.com/diegothebest300-source/diegocan2/issues/new?template=feature_request.md)
- [Report a reproducible bug](https://github.com/diegothebest300-source/diegocan2/issues/new?template=bug_report.md)
- [Read the project roadmap](ROADMAP.md)
- [Contribute code or documentation](CONTRIBUTING.md)

Small contributions count: clear setup feedback, documentation corrections, and focused tests are valuable.

## Project links

- [Latest release](https://github.com/diegothebest300-source/diegocan2/releases/latest)
- [All releases](https://github.com/diegothebest300-source/diegocan2/releases)
- [Changelog](CHANGELOG.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Troubleshooting guide](TROUBLESHOOTING.md)

## Project status and impact

DiegoCan2 is an early-stage open-source project. Version 1.0.0 is the first published GitHub release. The developer has tested the desktop app on a Windows PC and reports that friends have installed it and provided positive informal feedback. These early tests are not a measure of broad adoption; reliable download and usage statistics are not yet available. The project is seeking more users, feedback, and community contributions.

The goal is to make local AI easier to try for people who want a straightforward Windows desktop interface without needing to write code or configure a paid API service.
