# Provider API Verification Status

**Last reviewed:** 2026-11-30  
**Purpose:** Separate successful model responses from key presence, temporary outages, quota facts, and zero-spend eligibility.

## Current status

| Provider / route | Test result | Evidence | Current classification |
|---|---|---|---|
| Groq | `MODEL_RESPONSE_OK` | Model `openai/gpt-oss-20b`; response `PKIS_PROVIDER_OK`; HTTP success; latency 0.29s; rate-limit headers returned. | **Verified working Free-tier API route.** Owner confirmed account remains on Free tier. Cost was not explicitly returned by the API (`cost=None`), so do not describe this as a separate billing audit. |
| OpenRouter | `MODEL_RESPONSE_OK` | Routed model `liquid/lfm-3-1.7b:free`; route Liquid; response `PKIS_PROVIDER_OK`; reported cost 0; latency 0.38s. | **Verified zero-cost model response at test time.** This is a route through OpenRouter to a third-party model, not proof of an additional independently owned model provider. |
| Cloudflare Workers AI | With `@cf/zai-org/glm-4.7-flash`, forced function call returned exactly one tool call; the fixed temporary-file write/read succeeded. The second model response did not contain the expected final marker (`FINAL_RESPONSE_NOT_VERIFIED`, 5.62s). | **Function calling and local tool execution verified in one test; full multi-turn agent completion not yet verified.** The test's final acknowledgement criterion failed. A diagnostic update now records final content length, reasoning presence, finish reason, and extra tool calls; one controlled rerun is pending. Keep the Free-plan guard and monitor Neurons usage; no per-request cost audit is available. |
| Google Gemini | HTTP 503 | Model `gemini-3.8-flash`; server returned: “This model is currently experiencing high demand”; response received in 2.65s. Earlier attempt timed out at 30s and another at 60s. | **Not verified; temporary provider-side overload observed.** Not evidence of an invalid key. Pause retries rather than repeatedly sending requests. |
| SambaNova | Catalog-only test implemented; no inference sent. | Inference intentionally withheld because current free-plan terms may require payment method/credits. | **Not a verified inference backup.** Keep blocked from generation until zero-spend eligibility is independently established. |

## Quota and billing evidence

- **Groq:** The successful response exposed request/token rate-limit headers. The test log showed 999 remaining requests out of 1000 and 7794 remaining tokens out of 8000 at that moment. These are observed response headers for this account/model at test time, not universal limits.
- **OpenRouter:** The successful response explicitly reported `cost=0` for that request. Free-model availability and account caps can change; recheck before production use.
- **Cloudflare Workers AI:** Account dashboard showed **Workers Free — Active** and **No payment method on file**. The live smoke test returned a successful non-empty inference response in 0.37s. The script reports `cost=unknown`; no per-request billing audit or quota headers were returned. Official pricing states Workers Free includes 10,000 Neurons/day, resetting at 00:00 UTC; Workers Paid overage is billable at $0.011/1,000 Neurons. Stay within the Free allocation; do not upgrade or add payment.
- **Gemini:** The latest observed response was HTTP 503 high demand. No quota headers were returned. Do not infer quota exhaustion or authentication failure from this response.
- **SambaNova:** No inference request has been sent; no free inference entitlement is established.

## Safety rules

- Never send private PDFs, personal documents, or secrets to hosted APIs.
- OpenRouter remains pinned to `openrouter/free`; never silently use a paid model.
- Groq inference remains guarded by `GROQ_FREE_TIER_CONFIRMED=true`.
- Cloudflare inference remains guarded by `CLOUDFLARE_FREE_TIER_CONFIRMED=true`; the owner confirmed Workers Free Active and no payment method on file.
- Do not add billing, purchase credits, or enable paid fallback.
- A successful text completion does **not** establish coding-agent tool/function compatibility.
- A provider counts as an independent backup only after its ownership/underlying model route, ongoing free eligibility, quota, and tool compatibility are understood.

## Next verification work

1. Keep Groq, OpenRouter, and Cloudflare as verified generic text-response API routes, with their distinct billing qualifications above.
2. Do not repeatedly retry Gemini while it returns 503; revisit later with a single controlled request.
3. SambaNova remains unverified for inference.
4. Cloudflare compatibility probe ran on `@cf/zai-org/glm-4.7-flash`: one forced function call was returned and the fixed temporary-file roundtrip succeeded. The second model response did not include the expected final marker, so the complete multi-turn roundtrip is not yet verified. Updated the probe with a clearer system instruction, 256-token cap, and safe diagnostic fields; one controlled rerun is pending.
5. The probe is not a full coding-agent integration test. No provider has been approved as a Gemini CLI backend, and no automatic failover is implemented.

## Verification references

- Text smoke-test workflow: `.github/workflows/provider-verification.yml`
- Agent tool compatibility probe: `.github/workflows/agent-tool-compatibility.yml`
- Probe script: `scripts/agent_tool_compatibility_test.py`
- Cloudflare pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Cloudflare REST API: https://developers.cloudflare.com/workers-ai/get-started/rest-api/
- Test client: `scripts/provider_smoke_test.py`
- Run IDs and logs are retained in GitHub Actions.
