# B7 Local Document Chat Foundation

This document describes the first B7 foundation for asking local documents.

## Goal

A normal Windows user should be able to upload a local document, ask a question and get an answer with source references.

This foundation provides:

- local document upload
- safe filename handling
- text extraction through existing JARVIS extraction helpers
- chunking
- simple keyword retrieval
- answer generation with source IDs
- fallback answer when the LLM provider is unavailable
- standalone `/documents.html` page
- AuditLog events

## Page

```text
/documents.html
```

Implementation:

```text
frontend/public/jarvis-documents.html
```

## Endpoints

```text
GET    /document-chat/status
POST   /document-chat/documents
GET    /document-chat/documents
POST   /document-chat/ask
DELETE /document-chat/index
```

## Runtime files

```text
data/document_chat/index.json
data/document_chat/uploads/
```

These are local runtime files and must not be committed.

## Supported input types

Initial supported suffixes:

```text
.txt .md .log .csv .json .py .ps1 .bat .ts .tsx .js .css .html .docx .pdf
```

The maximum upload size is 25 MB.

## Retrieval model

The first foundation uses simple local keyword scoring.

It is not yet a vector database. That is intentional for the first B7 step because it keeps setup simple and avoids new heavy dependencies.

The system:

1. extracts text from the document
2. splits text into overlapping chunks
3. scores chunks against the user question
4. sends the top chunks to the LLM provider
5. asks the answer to cite sources as `[S1]`, `[S2]`, etc.

## Source model

Each answer returns a `sources` list.

Example:

```json
{
  "source_id": "S1",
  "document_id": "...",
  "filename": "manual.pdf",
  "chunk_index": 3,
  "score": 4,
  "preview": "..."
}
```

## Safety notes

- files are stored locally under the JARVIS data folder
- unsupported extensions are rejected
- answers should only use provided document context
- when context is insufficient, the assistant should say so
- no protected norm text or private customer data should be committed to the repository

## AuditLog events

| Event | Purpose |
|---|---|
| `DocumentChatIngested` | document was uploaded and chunked |
| `DocumentChatAsked` | user asked a question against local documents |
| `DocumentChatIndexReset` | local document chat index was reset |

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/documents.html
```

Then:

1. Upload a `.txt` or `.pdf` document
2. Confirm chunks are created
3. Ask a question
4. Confirm the answer contains source IDs
5. Check the sources list
6. Reset the index

## Future layers

Next B7 document layers should add:

1. drag and drop document upload
2. folder indexing with WindowsAllowlist
3. vector search
4. per-document delete
5. document collections
6. richer citations with page numbers where extractors support them
7. document summaries and saved Q&A sessions
