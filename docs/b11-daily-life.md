# B11 Daily Life Layer

Features that make JARVIS useful for any person, every day.

## Subtracks

### B11.1 — Email Integration
**Status:** Foundation complete

Delivered:
- `backend/services/email_service.py` — IMAP fetch (SSL), SMTP send (STARTTLS), message parsing, digest
- `backend/routes/email.py` — full replacement of stub
- `GET /email/status` — connection check + config hint
- `GET /email/inbox` — fetch latest N messages (subject, from, date, snippet, body capped 2000 chars)
- `GET /email/inbox/{seq}` — full message by sequence number
- `POST /email/send` — send email with optional In-Reply-To threading
- `GET /email/digest` — summarized inbox for briefing integration

Config via `.env`: `EMAIL_IMAP_HOST`, `EMAIL_IMAP_PORT`, `EMAIL_SMTP_HOST`, `EMAIL_SMTP_PORT`, `EMAIL_USER`, `EMAIL_PASSWORD`

Remaining:
- [ ] OAuth2 (Gmail / Outlook) — app passwords work for now
- [ ] Mark as read / delete
- [ ] Attachment handling
- [ ] AI-generated reply suggestions

---

### B11.2 — Smart Daily Briefing
**Status:** Foundation complete

Delivered:
- `backend/services/smart_briefing.py` — assembles from all sources with per-source graceful failure
- `backend/routes/briefing.py` — 2 endpoints
- `GET /api/briefing/today` — full briefing: greeting, tasks, reminders, email digest, follow-ups, proactive notifications, open loops, focus summary, plain-text summary
- `GET /api/briefing/history` — last N briefings from `data/briefing_history.json`

Sources integrated: tasks.json · reminders.json · email_service · contacts · proactive_agent · open_loops.json · focus_mode

Remaining:
- [ ] Calendar events for today (when calendar sync is active)
- [ ] Weather integration
- [ ] Push to mobile on schedule

---

### B11.3 — Contact Memory
**Status:** Foundation complete

Delivered:
- `backend/services/contacts.py` — CRUD, interaction log (last 50 per contact), follow-up tracking, fuzzy who-is search
- `backend/routes/contacts.py` — full REST API at `/contacts/`
- `GET /contacts/` — list all, with optional `?search=` query
- `POST /contacts/` — add contact (name, email, phone, role, company, notes, follow_up_date, tags)
- `GET /contacts/follow-ups` — contacts with follow-up date today or past
- `GET /contacts/who-is/{name}` — fuzzy name lookup
- `GET /contacts/{id}` — detail
- `PATCH /contacts/{id}` — update fields
- `DELETE /contacts/{id}` — remove
- `POST /contacts/{id}/interactions` — log an interaction (note + channel)

Storage: `data/contacts.json`

Remaining:
- [ ] Import from vCard / CSV
- [ ] Auto-link contacts to emails (match from: address)
- [ ] Contact timeline view in frontend

---

### B11.4 — Quick Capture
**Status:** Foundation complete

Delivered:
- `backend/services/capture.py` — keyword-based classifier (task / note / reminder / calendar), time hint extraction (morgen, um X Uhr, nächste Woche), auto-routes to correct store
- `backend/routes/capture.py` — 2 endpoints at `/capture/`
- `POST /capture/` — capture text, auto-classify, store, return category + created object
- `GET /capture/recent` — last N capture log entries
- `frontend/public/jarvis-capture.html` — fullscreen minimal capture page (Enter to save, Esc to close, shows last 5 captures)

Storage: writes to `tasks.json` / `notes.json` / `reminders.json` + `data/capture_log.json`

Remaining:
- [ ] Global hotkey (AutoHotkey or Windows shortcut) to open jarvis-capture.html in a popup
- [ ] Voice input on the capture page (Web Speech API)
- [ ] AI classification fallback for ambiguous input

---

### B11.5 — Focus Mode
**Status:** Foundation complete

Delivered:
- `backend/services/focus_mode.py` — session state machine, DND flag, Pomodoro counter, session log, today summary
- `backend/routes/focus.py` — 7 endpoints at `/focus/`
- `GET /focus/status` — active session + elapsed/remaining minutes
- `POST /focus/start` — start session (goal, mode: focus/short_break/long_break, custom duration)
- `POST /focus/end` — end session with accomplishment note → stored in log
- `GET /focus/dnd` — current DND state (other services can check this)
- `POST /focus/dnd` — manually toggle DND
- `GET /focus/log` — session history
- `GET /focus/today` — today's summary: total focus minutes, pomodoros completed, accomplishments
- `FocusMode.tsx` — React component with active/idle states, timer display, 30s polling

Storage: `data/focus_state.json` + `data/focus_log.json`

Remaining:
- [ ] Auto-end session when timer expires (background task / WebSocket push)
- [ ] Integrate DND flag into notification routing (suppress non-critical nudges during focus)
- [ ] Tray icon state change during focus

---

### B11.6 — Daily Review
**Status:** Foundation complete

Delivered:
- `backend/services/daily_review.py` — aggregates completed tasks, open tasks, open loops, focus summary, today's captures, generates plan for tomorrow
- `backend/routes/daily_review.py` — 3 endpoints at `/api/review/`
- `GET /api/review/today` — today's review if already generated
- `POST /api/review/close-day` — generate (or regenerate) today's review with optional notes
- `GET /api/review/history` — last N reviews from `data/daily_reviews.json`

Review includes: completed_count · open_tasks · open_loops · focus summary · captures_today · plan_tomorrow · headline

Storage: `data/daily_reviews.json` (last 60 days)

Remaining:
- [ ] Proactive trigger: auto-run at 18:00 via proactive_agent time trigger
- [ ] Frontend review page
- [ ] Email/push delivery of daily review summary
