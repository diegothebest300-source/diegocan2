# Changelog

All notable changes to DiegoCan2 are documented here.

## Unreleased

- Added a GitHub Actions workflow to package the desktop app as a Windows executable and ZIP, with optional automatic attachment to version-tagged releases.
- Improved installer preflight checks: installation now stops with clear guidance when Python 3.10 or newer is unavailable.
- Added a Windows CI check that parses the PowerShell installer, catching installer syntax errors before changes are merged.
- Added a Setup help button with first-run Ollama installation and model-download steps; startup connection checks now avoid interrupting users with pop-up warnings.
- Added a confirmation-protected option to delete a selected saved conversation from the desktop app.
- Added tests for saved conversation deletion, including invalid indexes.
- Restore a message in the desktop input when Ollama fails, and keep the visible transcript consistent with the actual conversation context.
- Added a Copy last reply button to the desktop app. It is enabled when the current conversation has an assistant reply and copies that reply to the clipboard.

## [1.0.0] — 2026-12-22

First public release.

- Added a Tkinter desktop chat interface and Windows launcher.
- Added terminal chat with `/help`, `/new`, `/reset`, `/history`, `/load`, and `/exit` commands.
- Added local conversation history with a 20-conversation retention limit.
- Added Markdown conversation export in the desktop app.
- Added configurable Ollama model and endpoint settings.
- Added defensive history loading and atomic history-file saves.
- Added automated tests on Windows and Ubuntu with GitHub Actions.
- Added contribution, security, release, and issue-reporting guidance.

The developer tested the desktop app on Windows and reports positive informal feedback from friends who installed it. Broader adoption and independent usage statistics are not yet established.

[1.0.0]: https://github.com/diegothebest300-source/diegocan2/releases/tag/v1.0.0
