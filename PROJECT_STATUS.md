# Project Status & Checkpoints

**Project:** Android Offline PKIS  
**Application milestone:** M0 — foundation initialized; application implementation has not started.  
**Development-infrastructure milestone:** Provider smoke-test tooling exists; two API routes have successful text-response tests.  
**Last verified:** 2026-11-30  
**Next action:** Establish a safe multi-provider coding-agent compatibility test before implementing automatic failover.

## Verified project facts
- Repository: `MyFriend426/Android-Offline-PKIS`, default branch `main`.
- Target device: Realme RMX3268, Android 11, 4 GB RAM, non-root.
- Intended final environment: Android + Termux/Ubuntu proot.
- Product goal: Android-first, offline-first personal document search and retrieval.
- README and provisional architecture define PDF ingestion, page-aware chunking, local embeddings/indexing, retrieval, and optional local answering.
- No PKIS application feature is yet claimed as implemented.

## Provider/development infrastructure checkpoint
- Provider smoke-test script: `scripts/provider_smoke_test.py`.
- Manual verification workflow: `.github/workflows/provider-verification.yml`.
- Groq: successful generic text response from `openai/gpt-oss-20b`; owner-confirmed Free tier; rate-limit headers observed.
- OpenRouter: successful generic response via `openrouter/free`, routed to `liquid/lfm-3-1.7b:free`; reported request cost 0.
- Gemini: latest request returned HTTP 503 high-demand response; earlier attempts timed out. Not currently verified.
- SambaNova: no inference request sent; free inference entitlement not established.
- Cloudflare Workers AI: guarded direct REST smoke-test adapter and unit tests added; not run pending account token, account ID, and Workers Free-plan confirmation. Free allocation is 10,000 Neurons/day; Workers Paid overage is billable.
- Automatic provider failover and coding-agent tool compatibility are not implemented.
- See `PROVIDER_STATUS.md` for evidence and qualifications.

## Completed
- [x] Repository foundation and project scope documented.
- [x] Initial architecture and milestone plan documented.
- [x] Autonomous developer bootstrap workflow added (Gemini CLI only).
- [x] Provider smoke-test script and manual workflow added.
- [x] Groq and OpenRouter generic text-response routes verified.

## In progress
- [ ] Verify Cloudflare Workers AI only if account is confirmed on Workers Free; guarded adapter is present.
- [ ] Test coding-agent tool/file-operation compatibility independently from simple text generation.
- [ ] Design bounded, quota-aware, zero-spend failover only after compatibility checks.

## Pending application milestones
- [ ] M1: Minimal runnable foundation, selected using actual Android constraints.
- [ ] M2: PDF ingestion and extraction.
- [ ] M3: Page-aware chunking.
- [ ] M4: Local embeddings and index.
- [ ] M5: Search and evidence display.
- [ ] M6: Basic mobile-friendly interface.
- [ ] M7: Local model integration.
- [ ] M8: Android offline validation.

## Constraints
- No paid API usage, billing activation, credit purchases, or silent paid fallback.
- Never send private PDFs, personal documents, or secrets to hosted models.
- Never commit secrets, private datasets, model weights, or generated personal data.
- A provider is not considered a coding-agent backend until tool calls and repository edits are tested.
- Keep development incremental and preserve exact test outcomes.

## Last checkpoint — CP-001 (2026-11-30)
- Result: Provider verification infrastructure is present; Groq and OpenRouter returned valid generic model responses.
- Gemini: HTTP 503 high-demand response; retry paused.
- SambaNova: inference deliberately not tested.
- Application runtime tests: not run; application code is not yet present.
- Next: investigate one additional no-payment provider and validate tool-calling compatibility before designing failover.
