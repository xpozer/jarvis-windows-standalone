# Frontend

The `frontend/` directory contains the React and TypeScript user interface for JARVIS.

It is responsible for:

- the Windows operator UI
- Everyday Operator dashboard surfaces
- voice and dictation controls
- document, research and approval views
- memory control screens
- diagnostic and security status views
- HUD and orb interface components

## Start locally

```powershell
cd frontend
npm install
npm run dev
```

The Vite development server usually runs on:

```text
http://127.0.0.1:5173
```

## Build and check

```powershell
cd frontend
npm run typecheck
npm run build
```

Run linting if configured:

```powershell
npm run lint
```

## Main areas

| Path | Purpose |
|---|---|
| `src/` | React application source |
| `src/components/` | reusable UI components |
| `src/pages/` | page-level UI surfaces if present |
| `src/hooks/` | React hooks |
| `src/services/` | frontend API and runtime service clients |
| `public/` | public static assets |

## UI principles

The B7 Everyday Operator direction should guide frontend work:

- lead with normal-user language
- keep actions visible and reversible where possible
- show source references for document and research answers
- show approval status for medium/high-risk actions
- never make the microphone feel hidden or always-on
- prefer clear task cards over internal technical terms

## Safety rules

Frontend must not hide risky actions behind decorative UI.

The UI should clearly distinguish:

| User wording | Internal model |
|---|---|
| Read | low risk |
| Draft | medium risk |
| Execute | high risk |

Approval Center screens must show what will happen before the user approves it.