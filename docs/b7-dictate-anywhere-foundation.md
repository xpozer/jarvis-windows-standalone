# B7 Dictate Anywhere Foundation

This document describes the first safe foundation for B7 Dictate Anywhere.

## Goal

Dictate Anywhere should eventually let a normal Windows user press a hotkey, speak and insert text into the active app.

This foundation does not register a global hotkey yet and does not inject text into other applications directly. It creates the safe state and capture model first:

- push-to-talk session state
- audio upload transcription through Whisper
- transcript draft creation
- review-first insert policy
- draft history
- AuditLog events
- standalone `/dictate.html` UI

## Page

```text
/dictate.html
```

Implementation:

```text
frontend/public/jarvis-dictate.html
```

## Endpoints

```text
GET    /dictation/status
POST   /dictation/start
POST   /dictation/stop
POST   /dictation/transcribe
GET    /dictation/drafts
POST   /dictation/drafts
POST   /dictation/drafts/{draft_id}/inserted
DELETE /dictation/drafts
```

## Whisper capture

`POST /dictation/transcribe` accepts an uploaded audio file and forwards it to the existing Whisper STT service.

Example form fields:

```text
audio: sample.wav
language: de
target: clipboard
```

The endpoint returns:

- Whisper transcript result
- created dictation draft
- dictation state
- review policy

If `faster-whisper` is not installed, the endpoint returns `503` with a clear hint and keeps the manual draft flow available.

## Runtime files

```text
data/dictation_state.json
data/dictation_drafts.json
```

These are runtime files and must not be committed.

## Safety defaults

```json
{
  "mic_default_off": true,
  "push_to_talk_required": true,
  "direct_insert_enabled": false,
  "default_insert_policy": "clipboard_review"
}
```

## AuditLog events

| Event | Purpose |
|---|---|
| `DictationStarted` | push-to-talk session started |
| `DictationStopped` | push-to-talk session stopped |
| `DictationDraftCreated` | transcript draft created |
| `DictationInserted` | user marked a draft as inserted or copied after review |
| `DictationDraftsCleared` | draft history cleared |

## Current insert policy

The first step uses:

```text
clipboard_review
```

This means JARVIS prepares text for review and clipboard use. It does not directly type into another application yet.

## Future layers

Next layers should add:

1. browser microphone recording or native audio capture
2. global push-to-talk hotkey registration
3. controlled Windows text insertion
4. ConfirmationFlow for direct insert into active app
5. target-app detection and AuditLog context
6. visual microphone state in the main UI

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/dictate.html
```

Then:

1. Upload a short audio file
2. Run transcription
3. Confirm the transcript appears in the textarea
4. Confirm a draft is created
5. Copy transcript
6. Confirm draft status changes to inserted
7. Clear drafts
