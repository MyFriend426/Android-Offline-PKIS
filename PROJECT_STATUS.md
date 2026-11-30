# Project Status & Checkpoints

**Project:** Android Offline PKIS  
**Application milestone:** M0 — foundation initialized; application implementation has not started.  
**Development-infrastructure milestone:** Provider smoke-test and compatibility tooling exist. Groq and Cloudflare have passed both bounded multi-turn tool roundtrip and isolated repository-edit compatibility probes.  
**Last verified:** 2026-11-30  
**Next action:** Verify OpenRouter tool-calling compatibility under the free-only route; do not enable automatic failover yet.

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
- Groq: `openai/gpt-oss-20b` passed the bounded repository-edit compatibility probe in PR #3 / Actions run `46467073591`. Two sequential tool calls created and replaced only the allowlisted fixture; exact content, changed-path restriction, and final marker verified. Owner-confirmed Free tier; cost was not separately audited.
- OpenRouter: successful generic response via `openrouter/free`, routed to `liquid/lfm-3-1.7b:free`; reported request cost 0. This is a router route, not an additional independent model provider. Tool compatibility has not been tested.
- Cloudflare Workers AI: `@cf/zai-org/glm-4.7-flash` passed the bounded repository-edit compatibility probe in PR #3 / Actions run `46467073591`. Two sequential tool calls created and replaced only the allowlisted fixture; exact content, changed-path restriction, and final marker verified (6.55s). This is not full Gemini CLI or autonomous-agent compatibility. Keep Free-plan guard; no per-request cost audit.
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
- [x] Groq and Cloudflare bounded repository-edit compatibility verified in isolated PR #3 workflow (run `46467073591`).

## In progress
- [x] Assess safe, narrowly scoped repository-edit compatibility for Groq and Cloudflare in an isolated fixture-only workflow.
- [ ] Test OpenRouter tool-calling compatibility while pinned to the free-only route.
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

## Last checkpoint — CP-005 (2026-11-30)
- Groq `openai/gpt-oss-20b` agent-tool probe: `AGENT_TOOL_ROUNDTRIP_OK`; exactly 1 tool call; fixed temporary-file write/read `ok`; final marker found; 18 final-content characters; reasoning present; finish reason `stop`; 0 unexpected final tool calls; latency 0.99s.
- Cloudflare `@cf/zai-org/glm-4.7-flash` previously passed the same bounded roundtrip in 4.99s.
- PR #3 was merged to `main` after both Groq and Cloudflare jobs passed. Merge commit: `8d0c887d713ff5f253c55f71c68cedd8a83d631e`.
- Repository-edit probe performed two sequential tool calls against only `tests/fixtures/agent_edit_probe.txt`; exact content, allowlisted-only change, final marker, and zero unexpected final tool calls were verified.
- This verifies a constrained fixture-only repository-edit workflow, not Gemini CLI protocol compatibility or a complete autonomous developer agent.
- Cloudflare account remains owner-confirmed Workers Free Active with no payment method on file; no per-request billing audit. Keep Free guard and monitor usage. Groq Free tier was owner-confirmed; cost not separately audited.
- OpenRouter free route returned reported cost 0, but tool compatibility and independence as a provider are not established.
- Gemini remains unverified after HTTP 503/high-demand and prior timeouts. SambaNova inference remains deliberately untested.
- No automatic failover or PKIS application implementation yet.
- Next provider task: OpenRouter tool-call compatibility; keep `openrouter/free` pinned and do not permit paid routing.
