# Step 61: Local Document Ingestion and Knowledge Collections

## Overview
Step 61 adds local-only knowledge collections (`project`, `workspace`, `private-user`) and a bounded, non-executing ingestion pipeline for user-approved sources.

## Security & Scope Boundaries
- **No automatic scanning**: Workspaces and repositories are never scanned automatically; local files use single-use, 5-minute UUIDv4 tokens owned by Electron main (`LocalSourceTokenStore`).
- **Active content blocked**: Macros (`.docm`, `vbaProject.bin`, OLE objects), PDF `/JS` `/JavaScript` `/Launch` `/EmbeddedFiles` `/Encrypt`, XML `DOCTYPE`/`ENTITY` (XXE), HTML `<script>`/`<iframe>`/`<object>`/`<form>`, and zip bombs are blocked.
- **No formula evaluation, OCR, embeddings, or RAG**: Spreadsheet formulas remain literal strings; no embeddings, vector indexes, or retrieval search endpoints exist until Step 62.
- **Immutable revisions & sanitized export**: Re-ingestion creates new revisions, supersedes prior revisions without overwriting them, and `.sovknowledge` exports exclude private paths and credentials.
