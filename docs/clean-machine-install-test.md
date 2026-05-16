# JARVIS Clean-Machine Install Test

Run this checklist on a freshly formatted Windows 11 machine (or VM with no Python/Node pre-installed) before tagging a release.

## Prerequisites

- Windows 11 Pro or Home (22H2+)
- 8 GB RAM minimum
- Internet connection for initial download

## Test Steps

### 1. Download
- Download the latest `JARVIS-setup.exe` from the GitHub Releases page
- Verify the SHA256 checksum against the published value in `CHECKSUMS.txt`

### 2. Install
- Run `JARVIS-setup.exe` as a normal user (no admin required except UAC prompt)
- Accept UAC prompt when asked
- Wait for installer to complete (~2 minutes)
- Verify JARVIS shortcut appears on Desktop and Start Menu

### 3. First Run
- Launch JARVIS from Desktop shortcut
- Confirm the first-run wizard opens automatically
- Complete all wizard steps:
  - [ ] AI provider selection (try Ollama local model)
  - [ ] Microphone test (push-to-talk)
  - [ ] Workspace selection
  - [ ] Privacy confirmation
- Confirm "Einrichtung abgeschlossen" message appears

### 4. Core Features
- [ ] Send a text message and receive a response
- [ ] Open the Today view (click "Heute" in sidebar)
- [ ] Check that the Audit Log records the startup event
- [ ] Open Skill Catalog — confirm empty list loads without errors
- [ ] Open MCP Trust Center — confirm page loads
- [ ] Open Workspace Permissions — confirm mode selector works

### 5. Voice
- [ ] Press the configured hotkey (default: Win+Shift+J)
- [ ] Confirm tray icon switches to listening state
- [ ] Speak a sentence
- [ ] Confirm transcription appears in chat

### 6. No Leftover Developer Artifacts
- [ ] No `.env` files visible in the install directory
- [ ] No `node_modules` or `__pycache__` in install directory
- [ ] Backend runs as a self-contained executable

## Known Limitations (pre-signing)

The installer is currently unsigned. Windows SmartScreen will show a warning:
- Click "More info" → "Run anyway"
- This warning disappears after a code-signing certificate is obtained

## Failures to Document

If any step fails, open a GitHub issue with:
- Windows version (`winver` output)
- Error message or screenshot
- Steps to reproduce
- Label: `clean-machine-test`
