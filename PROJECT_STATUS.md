# Project Status & Checkpoints

**Project:** Android Offline PKIS  
**Application milestone:** M0 — foundation initialized; application implementation has not started.  
**Development-infrastructure milestone:** Provider smoke-test tooling exists; three API routes have successful generic text-response tests. Both Groq and Cloudflare have passed the bounded multi-turn tool roundtrip probe.  
**Last verified:** 2026-11-30  
**Next action:** Evaluate whether the verified provider tool APIs can support a safely scoped repository-edit adapter; do not enable automatic failover yet.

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
- Groq: `openai/gpt-oss-20b` returned a successful generic text response and passed the bounded function/tool roundtrip. Latest tool result: `AGENT_TOOL_ROUNDTRIP_OK`, exactly one tool call, temporary-file roundtrip successful, final marker found, no unexpected extra calls, 0.99s. Owner-confirmed Free tier; rate-limit headers observed. Cost was not separately audited.
- OpenRouter: successful generic response via `openrouter/free`, routed to `liquid/lfm-3-1.7b:free`; reported request cost 0. This is a router route, not an additional independent model provider. Tool compatibility has not been tested.
- Cloudflare Workers AI: `@cf/zai-org/glm-4.7-flash` passed the bounded function/tool roundtrip: exactly one forced function call, temporary-file write/read successful, final marker found, no unexpected extra calls, 4.99s. This is not full Gemini CLI or autonomous repository-edit compatibility.
- Gemini: latest request returned HTTP 503 high-demand response; earlier attempts timed out. Not currently verified.
- SambaNova: no inference request sent; free inference entitlement not established.
- Automatic provider failover and coding-agent integration are not implemented.
- See `PROVIDER_STATUS.md` for evidence and qualifications.

## Completed
- [x] Repository foundation and project scope documented.
- [x] Initial architecture and milestone plan documented.
- [x] Autonomous developer bootstrap workflow added (Gemini CLI only).
- [x] Provider smoke-test script and manual workflow added.
- [x] Groq and OpenRouter generic text-response routes verified.
- [x] Cloudflare Workers AI generic text-response route verified under Workers Free account guard.
- [x] Cloudflare GLM-4.7-Flash bounded multi-turn function/tool roundtrip verified.
- [x] Groq GPT-OSS-20B bounded multi-turn function/tool roundtrip verified.

## In progress
- [ ] Assess safe, narrowly scoped repository-edit compatibility for Groq and Cloudflare before any agent integration.
- [ ] Design bounded, quota-aware, zero-spend provider orchestration only after adapter compatibility and safety checks.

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
- A successful bounded tool roundtrip does not by itself establish compatibility with Gemini CLI or a full autonomous coding agent.
- Keep development incremental and preserve exact test outcomes.

## Last checkpoint — CP-004 (2026-11-30)
- Groq `openai/gpt-oss-20b` agent-tool probe: `AGENT_TOOL_ROUNDTRIP_OK`; exactly 1 tool call; fixed temporary-file write/read `ok`; final marker found; 18 final-content characters; reasoning present; finish reason `stop`; 0 unexpected final tool calls; latency 0.99s.
- Cloudflare `@cf/zai-org/glm-4.7-flash` previously passed the same bounded roundtrip in 4.99s.
- These verify the specific two-request function/tool probe only. They do not test repository modifications, Gemini CLI protocol compatibility, or autonomous developer integration.
- Cloudflare account remains owner-confirmed Workers Free Active with no payment method on file; no per-request billing audit. Keep Free guard and monitor usage. Groq Free tier was owner-confirmed; cost not separately audited.
- OpenRouter free route returned reported cost 0, but tool compatibility and independence as a provider are not established.
- Gemini remains unverified after HTTP 503/high-demand and prior timeouts. SambaNova inference remains deliberately untested.
- No automatic failover or PKIS application implementation yet.
