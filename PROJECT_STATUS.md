# Project Status & Checkpoints

**Project:** Android Offline PKIS  
**Application milestone:** M0 — foundation initialized; application implementation has not started.  
**Development-infrastructure milestone:** Provider smoke-test tooling exists; three API routes have successful generic text-response tests.  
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
- Cloudflare Workers AI: `@cf/zai-org/glm-4.7-flash` returned one forced function call and the test runner successfully wrote/read the fixed temporary file. The final model response did not contain the expected marker, so full multi-turn completion remains unverified. Probe now includes a clearer system instruction, 256-token cap, and diagnostics for finish reason/reasoning/content length; controlled rerun pending.
- Gemini: latest request returned HTTP 503 high-demand response; earlier attempts timed out. Not currently verified.
- SambaNova: no inference request sent; free inference entitlement not established.
- Automatic provider failover and coding-agent tool compatibility are not implemented.
- See `PROVIDER_STATUS.md` for evidence and qualifications.

## Completed
- [x] Repository foundation and project scope documented.
- [x] Initial architecture and milestone plan documented.
- [x] Autonomous developer bootstrap workflow added (Gemini CLI only).
- [x] Provider smoke-test script and manual workflow added.
- [x] Groq and OpenRouter generic text-response routes verified.
- [x] Cloudflare Workers AI generic text-response route verified under Workers Free account guard.

## In progress
- [ ] Complete Cloudflare multi-turn tool-call test; first run verified function-call generation and local temporary-file execution, but not final model acknowledgement.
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

## Last checkpoint — CP-002 (2026-11-30)
- Cloudflare unit tests: 2 passed.
- Cloudflare live inference: `MODEL_RESPONSE_OK`, model `@cf/meta/llama-3.1-8b-instruct`, latency 0.37s, non-empty response; summary `passed=1 failed=0 skipped=0 selected=1`.
- Cloudflare response did not exactly match requested sentinel; this test confirms successful non-empty inference, not strict instruction-following.
- Account plan confirmed by owner: Workers Free Active; no payment method on file.
- Cost remains `unknown` in test output; do not call this a per-request zero-cost audit.
- Next: separately test tool/function calling and bounded code-edit workflow. Do not yet add Cloudflare to autonomous coding-agent failover.
- Gemini: HTTP 503 high-demand response; retry paused.
- SambaNova: inference deliberately not tested.
- Application runtime tests: not run; application code is not yet present.
