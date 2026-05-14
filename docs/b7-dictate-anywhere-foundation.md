# B7 Dictate Anywhere Foundation

This document describes the safe foundation for B7 Dictate Anywhere.

## Goal

Dictate Anywhere should eventually let a normal Windows user press a hotkey, speak and insert text into the active app.

This foundation now provides the state and browser capture model without enabling risky direct Windows automation yet:

- push-to-talk session state
- browser microphone recording through explicit button press
- audio upload transcription through Whisper
- transcript draft creation
- review-first insert policy
- planned hotkey settings
- insert plans for later native execution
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
POST   /dictation/hotkey
POST   /dictation/transcribe
GET    /dictation/drafts
POST   /dictation/drafts
POST   /dictation/drafts/{draft_id}/insert-plan
POST   /dictation/drafts/{draft_id}/inserted
GET    /dictation/insert-plans
DELETE /dictation/drafts
```

## Browser recording

The `/dictate.html` page can use the browser `MediaRecorder` API.

Flow:

1. User presses `Start browser recording`.
2. Browser asks for microphone permission.
3. User speaks.
4. User presses `Stop and transcribe`.
5. Recorded audio is sent to `/dictation/transcribe`.
6. Whisper returns text.
7. JARVIS creates a review draft.

The microphone is not always-on. Recording only starts after a visible user action.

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

## Hotkey plan

`POST /dictation/hotkey` saves planned hotkey settings.

Example:

```json
{
  "enabled": true,
  "combo": "Ctrl+Alt+Space",
  "scope": "planned_global"
}
```

This does not register a native Windows global hotkey yet. It stores the preferred configuration for the future native layer.

## Insert plan

`POST /dictation/drafts/{draft_id}/insert-plan` creates a plan for later controlled insertion.

Example:

```json
{
  "target_app": "notepad",
  "method": "planned_direct_insert"
}
```

Current behavior:

- creates plan only
- marks `requires_confirmation: true`
- keeps `direct_insert_enabled: false`
- does not type into another application

## Runtime files

```text
data/dictation_state.json
data/dictation_drafts.json
data/dictation_insert_plans.json
```

These are runtime files and must not be committed.

## Safety defaults

```json
{
  "mic_default_off": true,
  "push_to_talk_required": true,
  "direct_insert_enabled": false,
  "default_insert_policy": "clipboard_review",
  "global_hotkey_registered": false
}
```

## AuditLog events

| Event | Purpose |
|---|---|
| `DictationStarted` | push-to-talk session started |
| `DictationStopped` | push-to-talk session stopped |
| `DictationHotkeyUpdated` | planned hotkey settings updated |
| `DictationDraftCreated` | transcript draft created |
| `DictationInsertPlanCreated` | later direct insert plan created |
| `DictationInserted` | user marked a draft as inserted or copied after review |
| `DictationDraftsCleared` | draft history cleared |

## Current insert policy

The active safe policy is:

```text
clipboard_review
```

This means JARVIS prepares text for review and clipboard use. It does not directly type into another application yet.

## Future layers

Next layers should add:

1. native Windows tray hotkey registration
2. active target app detection
3. controlled Windows text insertion
4. ConfirmationFlow for direct insert into active app
5. AuditLog target app context
6. visual microphone state in the main UI

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/dictate.html
```

Then:

1. Start browser recording
2. Stop and transcribe
3. Confirm the transcript appears in the textarea
4. Confirm a draft is created
5. Save hotkey plan
6. Create insert plan
7. Copy transcript
8. Confirm draft status changes to inserted
9. Clear drafts
