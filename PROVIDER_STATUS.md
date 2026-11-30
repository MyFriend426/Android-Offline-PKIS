# Provider API Verification Status

**Last reviewed:** 2026-11-30  
**Purpose:** Separate successful model responses from key presence, temporary outages, quota facts, and zero-spend eligibility.

## Current status

| Provider / route | Test result | Evidence | Current classification |
|---|---|---|---|
| Groq | `AGENT_TOOL_ROUNDTRIP_OK` on `openai/gpt-oss-20b`. | Exactly one forced function call; fixed temporary-file write/read succeeded; follow-up response contained the required marker. Diagnostics: `tool_call_count=1`, `local_temp_file_roundtrip=ok`, `final_contains_marker=True`, `final_content_chars=18`, `reasoning_present=True`, `finish_reason=stop`, `unexpected_final_tool_calls=0`, latency 0.99s. | **Bounded multi-turn function/tool roundtrip verified.** Owner confirmed Free tier. Earlier successful text request exposed rate-limit headers. Cost was not separately audited; this is not full Gemini CLI or repository-edit integration. |
| OpenRouter | `MODEL_RESPONSE_OK` | Routed model `liquid/lfm-3-1.7b:free`; route Liquid; response `PKIS_PROVIDER_OK`; reported cost 0; latency 0.38s. | **Verified zero-cost model response at test time.** This is a router route through OpenRouter to a third-party model, not proof of an additional independently owned model provider. Tool-call compatibility remains untested. |
| Cloudflare Workers AI | `AGENT_TOOL_ROUNDTRIP_OK` on `@cf/zai-org/glm-4.7-flash`. | Exactly one forced function call; fixed temporary-file write/read succeeded; follow-up response contained the required marker. Diagnostics: `tool_call_count=1`, `local_temp_file_roundtrip=ok`, `final_contains_marker=True`, `final_content_chars=18`, `reasoning_present=True`, `finish_reason=stop`, `unexpected_final_tool_calls=0`, latency 4.99s. | **Bounded multi-turn function/tool roundtrip verified.** This is not a full Gemini CLI or repository-edit integration test. Keep Free-plan guard and monitor Neurons usage; no per-request cost audit is available. |
| Google Gemini | HTTP 503 | Model `gemini-3.8-flash`; server returned: “This model is currently experiencing high demand”; response received in 2.65s. Earlier attempt timed out at 30s and another at 60s. | **Not verified; temporary provider-side overload observed.** Not evidence of an invalid key. Pause retries rather than repeatedly sending requests. |
| SambaNova | Catalog-only test implemented; no inference sent. | Inference intentionally withheld because current free-plan terms may require payment method/credits. | **Not a verified inference backup.** Keep blocked from generation until zero-spend eligibility is independently established. |

## Quota and billing evidence

- **Groq:** Owner confirmed the account is on Free tier. A previous successful response exposed request/token rate-limit headers: 999 remaining requests out of 1000 and 7794 remaining tokens out of 8000 at that moment. These are observed headers for this account/model at test time, not universal limits. The tool probe did not provide a separate cost/billing audit.
- **OpenRouter:** The successful response explicitly reported `cost=0` for that request. Free-model availability and account caps can change; recheck before production use.
- **Cloudflare Workers AI:** Account dashboard showed **Workers Free — Active** and **No payment method on file**. The tool-compatibility probe completed the bounded multi-turn function/tool roundtrip in 4.99s. The scripts do not provide a per-request billing audit; no per-request zero-cost claim is made. Stay within the Free allocation; do not upgrade or add payment.
- **Gemini:** The latest observed response was HTTP 503 high demand. No quota headers were returned. Do not infer quota exhaustion or authentication failure from this response.
- **SambaNova:** No inference request has been sent; no free inference entitlement is established.

## Safety rules

- Never send private PDFs, personal documents, or secrets to hosted APIs.
- OpenRouter remains pinned to `openrouter/free`; never silently use a paid model.
- Groq inference remains guarded by `GROQ_FREE_TIER_CONFIRMED=true`.
- Cloudflare inference remains guarded by `CLOUDFLARE_FREE_TIER_CONFIRMED=true`; the owner confirmed Workers Free Active and no payment method on file.
- Do not add billing, purchase credits, or enable paid fallback.
- A successful text completion does **not** establish coding-agent tool/function compatibility.
- A successful bounded tool roundtrip is necessary evidence, but does not prove compatibility with a separate agent CLI protocol or a full repository-edit workflow.
- A provider counts as an independent backup only after its ownership/underlying model route, ongoing free eligibility, quota, and tool compatibility are understood.

## Next verification work

1. Assess a narrowly scoped repository-edit compatibility test for Groq and Cloudflare, using an isolated disposable branch/worktree and strict path allowlists; do not test against real project files yet.
2. Keep Gemini paused after HTTP 503; revisit later with a single controlled request.
3. SambaNova remains unverified for inference.
4. OpenRouter tool compatibility remains untested; it is not currently counted as an independent provider.
5. No provider has yet been approved as a Gemini CLI backend, and no automatic failover is implemented.

## Verification references

- Text smoke-test workflow: `.github/workflows/provider-verification.yml`
- Agent tool compatibility probe: `.github/workflows/agent-tool-compatibility.yml`
- Probe script: `scripts/agent_tool_compatibility_test.py`
- Cloudflare pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Cloudflare REST API: https://developers.cloudflare.com/workers-ai/get-started/rest-api/
- Test client: `scripts/provider_smoke_test.py`
- Run IDs and logs are retained in GitHub Actions.
