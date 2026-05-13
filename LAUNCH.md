# LAUNCH.md

# JARVIS 90-Day Launch Plan

This launch plan prioritizes B7 Everyday Operator as the mass-adoption layer. B8 SkillCompat and B9 IndustrialPlugin remain important, but they support the broader story instead of leading it.

## Launch Positioning

Primary message:

> JARVIS is a local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, automate safe actions and keep your data private.

Secondary message:

> Built with industrial-grade safety: RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

## 90-Day Goals

| Metric | Target |
|---|---:|
| GitHub stars | +500 |
| Forks | +75 |
| Release downloads | 2,500 |
| First-run completion rate | >70% |
| Discord / GitHub Discussion comments | 200 |
| External contributors | 10 |
| Critical security incidents | 0 |

## Phase 1: Pre-Launch, Days 1 to 30

Goal: make the product understandable and testable.

### Week 1

- Finalize README around Everyday Operator.
- Publish B7 architecture doc.
- Add screenshots or short GIF placeholders for the future onboarding flow.
- Create GitHub issues for B7 M1.
- Pin the product North Star in GitHub Discussions.

### Week 2

- Draft landing copy for GitHub Pages.
- Prepare first-run wizard wireframe.
- Prepare dictation demo script.
- Prepare local document chat demo script.
- Identify 10 local AI communities for launch.

### Week 3

- Build internal alpha checklist.
- Run installer smoke test on clean Windows VM.
- Prepare privacy and security explanation page.
- Record short demo if a working build exists.

### Week 4

- Publish pre-launch GitHub Discussion.
- Invite 5 to 10 technical testers.
- Collect first-run friction points.
- Freeze B7 M1 scope.

## Phase 2: Soft Launch, Days 31 to 60

Goal: validate real user value before broad posting.

### Week 5

- Release alpha build to limited testers.
- Measure installer failures.
- Measure first-run completion.
- Collect dictation and document-chat issues.

### Week 6

- Fix top 5 onboarding blockers.
- Improve plain-language diagnostics.
- Add known-issues section.
- Prepare public beta release notes.

### Week 7

- Publish beta release.
- Open GitHub Discussion for feedback.
- Add bug and feature issue triage labels.
- Start daily triage rhythm.

### Week 8

- Collect community questions.
- Improve README based on user confusion.
- Prepare public launch posts.
- Prepare comparison page updates.

## Phase 3: Public Launch, Days 61 to 90

Goal: drive broad attention and convert it into contributors.

### Week 9

- Publish public release.
- Post on LinkedIn in German.
- Post on Reddit r/selfhosted.
- Post on Reddit r/LocalLLaMA.

### Week 10

- Post Hacker News Show HN.
- Open OpenJarvis ecosystem discussion focused on compatibility, not competition.
- Share short demo clips.
- Respond to feedback daily.

### Week 11

- Convert feedback into issues.
- Label good first issues.
- Publish contributor guide for B7.
- Invite first external PRs.

### Week 12

- Publish 90-day retrospective.
- Share metrics.
- Announce B8 SkillCompat as next expansion.
- Keep B9 IndustrialPlugin positioned as specialist skill pack.

## LinkedIn Post, German

```text
Ich baue JARVIS gerade strategisch um.

Nicht mehr nur als spezialisierten Assistenten für technische Arbeitsplanung, sondern als lokalen Windows AI Operator für den Alltag.

Ziel:
Du installierst JARVIS, sprichst mit deinem PC, diktierst in jede Anwendung, lässt lokale Dokumente erklären, recherchierst mit Quellen und gibst sichere Aktionen bewusst frei.

Wichtig dabei:
Keine versteckte Cloud Pflicht.
Kein dauerhaft aktives Mikrofon.
Keine Aktion ohne Freigabe, wenn etwas verändert wird.

Der technische Kern bleibt bewusst streng:
RiskLevels, ConfirmationFlow, AuditLog, DiagCenter und WindowsAllowlist.

Ich glaube, genau hier fehlt vielen lokalen AI Projekten noch der letzte Schritt: Nicht nur mächtig für Entwickler, sondern verständlich und sicher für normale Windows Nutzer.

Repo: https://github.com/xpozer/jarvis-windows-standalone
```

## Reddit r/selfhosted Post

```text
Title: Building a local-first Windows AI operator with dictation, document chat and safe actions

I am building JARVIS, a local-first Windows AI operator.

The goal is not another cloud assistant. The goal is a Windows app that helps with everyday PC work:

- push-to-talk dictation into any active app
- local document chat for PDFs, DOCX, Excel and folders
- browser research with sources
- draft emails, notes and summaries
- approval before any side-effect action
- visible memory controls
- local diagnostics and repair hints

The safety model is inspired by industrial workflows: RiskLevels, ConfirmationFlow, AuditLog, DiagCenter and a Windows filesystem allowlist.

I am currently reshaping the roadmap around a mass-user layer called B7 Everyday Operator.

Repo: https://github.com/xpozer/jarvis-windows-standalone

Feedback welcome, especially on what a self-hosted Windows assistant must do before you would actually use it daily.
```

## Reddit r/LocalLLaMA Post

```text
Title: What is missing from local AI assistants on Windows? I am building JARVIS as an Everyday Operator

I am working on JARVIS, a local-first Windows AI operator.

After looking at local AI assistant projects, I think the missing piece for many normal users is not another agent framework. It is a practical everyday layer:

- dictate anywhere with a hotkey
- chat with local documents and folders
- research with citations
- draft text safely
- approve actions before anything changes
- manage memory explicitly
- avoid setup hell

The roadmap is now centered on B7 Everyday Operator before adding skill ecosystem compatibility.

Repo: https://github.com/xpozer/jarvis-windows-standalone

I would appreciate feedback from local model users: what would make a Windows local assistant worth running every day?
```

## Hacker News Show Post

```text
Title: Show HN: JARVIS, a local-first Windows AI operator for everyday PC work

JARVIS is a local-first Windows AI operator I am building.

The roadmap is focused on making local AI useful for normal Windows users:

- push-to-talk dictation into active apps
- local document chat with source references
- browser research with citations
- draft writing for emails and notes
- safe actions through approvals
- visible memory controls
- local diagnostics

The project started with industrial workflow ideas, but the roadmap has shifted toward a broader Everyday Operator layer. The industrial-grade parts remain as the safety model: RiskLevels, ConfirmationFlow, AuditLog, DiagCenter and WindowsAllowlist.

Repo: https://github.com/xpozer/jarvis-windows-standalone
```

## OpenJarvis Discussion Draft

```text
Title: Exploring interface compatibility between JARVIS and OpenJarvis-style skill ecosystems

Hi OpenJarvis community,

I am building JARVIS, a local-first Windows AI operator. The project has its own runtime and safety model, but I am interested in ecosystem compatibility rather than competing in isolation.

The current roadmap has three layers:

1. B7 Everyday Operator: dictation, local documents, research, safe actions and memory control for normal Windows users.
2. B8 SkillCompat: agentskills.io-style manifest compatibility through an independent implementation.
3. B9 IndustrialPlugin: a separate industrial skill pack that could be distributed as an OpenJarvis-compatible skill pack and as a JARVIS-native plugin.

Important: I am not copying OpenJarvis code. The goal is interface compatibility and respecting licenses.

I would appreciate feedback on what a clean, respectful compatibility layer should look like.

Repo: https://github.com/xpozer/jarvis-windows-standalone
```

## Discord Announcement

```text
JARVIS roadmap update:

The project is shifting from an industrial-first assistant to a broader local-first Windows AI operator.

New priority:
B7 Everyday Operator
- dictate anywhere
- chat with local documents
- research with sources
- draft everyday text
- approve safe actions
- control memory
- keep data private

After that:
B8 SkillCompat for community skills
B9 IndustrialPlugin for specialist industrial workflows

Repo: https://github.com/xpozer/jarvis-windows-standalone
```
