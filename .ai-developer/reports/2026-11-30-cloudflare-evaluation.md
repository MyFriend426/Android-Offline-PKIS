# Cloudflare Workers AI Adapter — 2026-11-30

## Research and zero-spend guard
- The owner confirmed the Cloudflare dashboard showed **Workers Free — Active** and **no payment method on file**.
- Cloudflare documents 10,000 Neurons/day on Workers Free. Do not upgrade, add a payment method, or use paid fallback.
- The original selected model, `@cf/meta/llama-3.1-8b-instruct`, was deprecated. Cloudflare returns HTTP 410 for requests to deprecated models.
- Replacement selected: `@cf/zai-org/glm-4.7-flash`. Cloudflare lists this model among those available on Workers Free and documents multi-turn tool calling.

## Changes
- Added a direct REST smoke-test adapter, explicit Free-plan guard, account-ID variable, and workflow selector.
- Added unit tests for the guard and request construction and wired them into provider-verification CI.
- Added a bounded tool-compatibility probe using one forced function call and one fixed temporary-file write/read operation in the ephemeral GitHub runner.
- After the HTTP 410, migrated both Cloudflare scripts and the smoke-test assertion to `@cf/zai-org/glm-4.7-flash`.

## Validation history
- Initial live inference on `@cf/meta/llama-3.1-8b-instruct` succeeded with a non-empty response (0.37s); the model did not return the exact requested sentinel.
- A later agent-tool compatibility attempt returned HTTP 410 because the selected Llama 3.1 model was deprecated. This was not evidence of an invalid API token or account ID.
- First GLM-4.7-Flash tool probe returned exactly one forced function call and completed the fixed temporary-file write/read, but the final model response lacked the expected marker (`FINAL_RESPONSE_NOT_VERIFIED`, 5.62s). That attempt verified tool-call generation and local execution, but not the complete roundtrip.
- Updated the probe with a clearer system instruction, 256-token output cap, and safe diagnostics for final content length, reasoning presence, finish reason, and unexpected extra tool calls.
- **Controlled rerun passed:** `AGENT_TOOL_ROUNDTRIP_OK`, model `@cf/zai-org/glm-4.7-flash`, `tool_call_count=1`, `local_temp_file_roundtrip=ok`, `final_contains_marker=True`, `final_content_chars=18`, `reasoning_present=True`, `finish_reason=stop`, `unexpected_final_tool_calls=0`, latency 4.99s.
- Conclusion: the bounded two-request function/tool roundtrip is verified for this model and test harness. This is not a full Gemini CLI compatibility test, repository-edit test, or proof that Cloudflare can yet replace the existing autonomous developer backend.
- The smoke-test API does not expose a per-request billing audit (`cost=unknown` in the earlier result). Keep the Free-plan guard and monitor the account's Neurons usage. Do not claim zero cost solely from the absence of a payment method.

## Next step
Run the existing bounded compatibility probe for Groq. If autonomous coding integration is later considered, add a separately scoped repository-edit test with explicit path limits and review controls; do not enable automatic provider failover until its safety and quota rules are implemented.
