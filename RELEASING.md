# Release checklist

Use this checklist before publishing a numbered DiegoCan2 release.

## Before release

- [ ] Run `python -m unittest discover -s tests -v` on a supported Python version.
- [ ] Test the terminal app with Ollama running.
- [ ] Test the desktop app on Windows 10 or Windows 11.
- [ ] Test the Windows launcher from a freshly extracted ZIP.
- [ ] Confirm the README installation steps match the actual experience.
- [ ] Review privacy and security notes, especially local conversation history.
- [ ] Update `CHANGELOG.md` with user-visible changes.
- [ ] Check that no credentials, personal data, or local history files are committed.

## Publishing

- [ ] For a Windows executable, run the **Windows desktop build** workflow from the Actions page and inspect the generated ZIP. The workflow also publishes the EXE and ZIP when a version tag is pushed.
- [ ] Test the EXE and ZIP on a clean Windows computer with Ollama installed separately before calling the package verified.

1. Choose a version number using semantic versioning (for example, `0.1.0` for an initial preview).
2. Create a Git tag such as `v0.1.0`.
3. Create a GitHub Release from that tag.
4. Include setup instructions and known limitations in the release notes.
5. Attach a packaged build only if it has actually been built and tested. Do not describe the source ZIP as a tested installer.

## After release

- [ ] Test the published download on a clean Windows setup.
- [ ] Watch for bug reports and respond constructively.
- [ ] Fix confirmed issues and document follow-up changes.
