# Troubleshooting DiegoCan2

This guide covers common first-run problems on Windows.

## 1. The app says it cannot reach Ollama

1. Make sure Ollama is installed.
2. Start Ollama from the Start menu. Ollama normally runs in the background.
3. Open PowerShell and run:

   ```powershell
   ollama list
   ```

4. If the model is not listed, download it:

   ```powershell
   ollama pull qwen2.5:3b
   ```

5. Try launching DiegoCan2 again.

The default chat endpoint is `http://localhost:11434/api/chat`. If you changed your Ollama setup, check the `OLLAMA_URL` environment variable.

## 2. PowerShell says `ollama` is not recognized

Ollama may not be installed, or Windows may not have refreshed its PATH yet.

- Confirm Ollama is installed from [the official download page](https://ollama.com/download).
- Close and reopen PowerShell after installation.
- If it still fails, restart Windows and try `ollama list` again.

Do not download Ollama installers from unofficial download sites.

## 3. The model is missing

Download the default model with:

```powershell
ollama pull qwen2.5:3b
```

To use a different model, pull it first and set `OLLAMA_MODEL` in the same PowerShell window before starting DiegoCan2.

## 4. The desktop window does not open

Check that Python 3.10 or newer is installed:

```powershell
py --version
```

Then run the app from PowerShell so you can see any error:

```powershell
py gui.py
```

Tkinter is included with most standard Windows Python installations. If Python was installed without Tcl/Tk support, reinstall Python from the official [Python website](https://www.python.org/downloads/windows/) and include the standard Tcl/Tk components.

## 5. Run the tests

You can check the project without running Ollama:

```powershell
py -m unittest discover -s tests -v
```

## 6. Where are conversations stored?

By default, saved chats are in:

```text
%USERPROFILE%\.diegocan2\history.json
```

The file is ordinary, unencrypted JSON. Keep it private if your conversations contain personal information. Delete the file to remove saved conversations.

## Still stuck?

[Open a bug report](https://github.com/diegothebest300-source/diegocan2/issues/new?template=bug_report.md). Include your Windows version, Python version, the steps you tried, and the exact error message. Remove usernames, private paths, and personal information before posting.
