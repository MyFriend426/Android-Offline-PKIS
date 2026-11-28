# Project Status & Checkpoints

**Project:** Android Offline PKIS  
**Status:** M0 — foundation initialized  
**Last verified:** 2026-11-28  
**Current milestone:** M0 — repository and development protocol  
**Next action:** M1 — inspect development/runtime constraints and choose a minimal runnable foundation.

## Verified facts
- Repository exists: `MyFriend426/Android-Offline-PKIS`
- Default branch: `main`
- Repository was initialized with a short README.
- Target device: Realme RMX3268, Android 11, 4 GB RAM, non-root.
- Intended final environment: Android + Termux/Ubuntu proot.
- User prefers beginner-friendly, low-code steps and one test at a time.

## Assumptions (not yet verified)
- A lightweight Python prototype may be the fastest first test.
- Codespaces may be available within the account's included usage quota.
- Final mobile runtime may require a different packaging approach from the prototype.

## Completed
- [x] Repository created.
- [x] Project scope and milestone plan documented.
- [x] Checkpoint and privacy rules defined.

## In progress
- [ ] Confirm browser-based development environment can open this repository.
- [ ] Select a minimal architecture after checking device/runtime constraints.

## Pending milestones
- [ ] M1: Minimal runnable foundation
- [ ] M2: PDF ingestion/extraction
- [ ] M3: Page-aware chunking
- [ ] M4: Local embeddings/index
- [ ] M5: Search and evidence display
- [ ] M6: Basic user interface
- [ ] M7: Local model integration
- [ ] M8: Android offline validation

## Checkpoint protocol
At every meaningful milestone:
1. Record the exact change.
2. Run the smallest relevant test.
3. Record test command and observed result.
4. Mark claims as **verified**, **failed**, or **not tested**.
5. Commit successful changes to GitHub.
6. Update this file with current milestone and next action.

Do not mark a feature complete merely because code was written.

## Working rules
- One small task at a time; avoid unrelated project expansion.
- Inspect working code before modifying it.
- Do not add large models or datasets to Git.
- Never store secrets, personal PDFs, or private data in this public repository.
- Keep model files outside Git; document expected paths/configuration.
- If a test cannot run in the available environment, state that clearly.

## Last checkpoint
**CP-000 — Repository foundation**
- Result: Project scope and checkpoint protocol documented.
- Runtime test: Not run (application code does not exist yet).
- Next: Open the repository in Codespaces or choose an available development route, then create the smallest runnable prototype.
