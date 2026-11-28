# Android Offline PKIS

An Android-first, privacy-focused Personal Knowledge Intelligence System (PKIS).

## Goal
Build a practical system to store, search, retrieve, and explain information from personal documents, with an eventual offline-first experience on an Android phone.

## Target environment
- Android 11
- Realme RMX3268
- 4 GB RAM
- Non-root
- Termux + Ubuntu proot
- Small local language and embedding models where feasible

## Development principles
1. Build one small, testable feature at a time.
2. Prefer lightweight dependencies and low-memory designs.
3. Keep document sources and page references traceable.
4. Do not assume cloud connectivity for the final offline workflow.
5. Record verified facts separately from assumptions.
6. Save a Git commit after each meaningful, tested milestone.
7. Never commit private documents, API keys, passwords, or model weights.

## Planned milestones
- [ ] M0: Project foundation and checkpoint system
- [ ] M1: Choose and verify the smallest runnable architecture
- [ ] M2: Document ingestion and PDF text extraction
- [ ] M3: Chunking with page/source metadata
- [ ] M4: Lightweight embeddings and local index
- [ ] M5: Semantic/hybrid search with evidence references
- [ ] M6: Minimal chat/search interface
- [ ] M7: Local LLM integration
- [ ] M8: Android deployment and offline validation

## Current status
See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the authoritative checkpoint and next action.

## Important
This repository is the source of truth for project files and committed checkpoints. A GitHub Codespace may be used for development/testing, but it is not the final offline runtime. The final target is the Android device.
