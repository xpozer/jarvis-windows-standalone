# B7 Browser Research Source Capture

This document describes the B7 foundation for browser research with captured sources.

## Goal

A normal Windows user should be able to ask a research question, get a grounded answer and see the sources used.

This foundation provides:

- research request endpoint
- web result capture through the existing research search logic
- normalized source IDs
- generated answer with inline source IDs
- local research history
- standalone `/research.html` page
- AuditLog events

## Page

```text
/research.html
```

Implementation:

```text
frontend/public/jarvis-research.html
```

## Endpoints

```text
GET    /research/status
POST   /research/ask
GET    /research/history
GET    /research/history/{research_id}
DELETE /research/history
```

## Runtime files

```text
data/research/history.json
```

This is local runtime data and must not be committed.

## Source model

Each research result stores sources like this:

```json
{
  "source_id": "R1",
  "title": "Example title",
  "url": "https://example.com",
  "snippet": "Example source snippet",
  "rank": 1
}
```

The answer prompt requires inline citations like:

```text
[R1]
[R2]
```

## Safety and trust rules

- The assistant must answer using only captured source snippets.
- If the sources are insufficient, the assistant must say so.
- Source IDs are generated from actual captured result URLs.
- Duplicate URLs are removed.
- The full research item is stored locally in history.

## AuditLog events

| Event | Purpose |
|---|---|
| `ResearchAsked` | user asked a browser research question |
| `ResearchHistoryCleared` | local research history was cleared |

## Current limitations

This foundation uses the existing lightweight web search scraper logic.

Limitations:

- search result quality depends on reachable public search pages
- snippets can be sparse
- no full webpage fetch and extraction yet
- no multi page browsing agent yet

## Future layers

Next B7 research layers should add:

1. full page fetch for selected sources
2. content extraction per source URL
3. source quality scoring
4. richer citation viewer
5. saved research collections
6. export to markdown
7. optional browser extension or local browser helper

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/research.html
```

Then:

1. Ask a research question
2. Confirm answer is generated
3. Confirm source IDs are visible
4. Refresh history
5. Clear history
