# Provider API Verification Status

**Last reviewed:** 2026-11-30  
**Purpose:** Separate successful model responses from key presence, temporary outages, quota facts, and zero-spend eligibility.

## Current status

| Provider / route | Test result | Evidence | Current classification |
|---|---|---|---|
| Groq | `MODEL_RESPONSE_OK` | Model `openai/gpt-oss-20b`; response `PKIS_PROVIDER_OK`; HTTP success; latency 0.29s; rate-limit headers returned. | **Verified working Free-tier API route.** Owner confirmed account remains on Free tier. Cost was not explicitly returned by the API (`cost=None`), so do not describe this as a separate billing audit. |
| OpenRouter | `MODEL_RESPONSE_OK` | Routed model `liquid/lfm-3-1.7b:free`; route Liquid; response `PKIS_PROVIDER_OK`; reported cost 0; latency 0.38s. | **Verified zero-cost model response at test time.** This is a route through OpenRouter to a third-party model, not proof of an additional independently owned model provider. |
| Google Gemini | HTTP 503 | Model `gemini-3.8-flash`; server returned: “This model is currently experiencing high demand”; response received in 2.65s. Earlier attempt timed out at 30s and another at 60s. | **Not verified; temporary provider-side overload observed.** Not evidence of an invalid key. Pause retries rather than repeatedly sending requests. |
| SambaNova | Catalog-only test implemented; no inference sent. | Inference intentionally withheld because current free-plan terms may require payment method/credits. | **Not a verified inference backup.** Keep blocked from generation until zero-spend eligibility is independently established. |
| Cloudflare Workers AI | Guarded smoke-test adapter added; account credentials/plan not configured or tested. | Workers Free includes 10,000 Neurons/day; Workers Paid overage is billed. | **Candidate only, not verified.** Requires explicit Free-plan confirmation. |

## Quota and billing evidence

- **Groq:** The successful response exposed request/token rate-limit headers. The test log showed 999 remaining requests out of 1000 and 7794 remaining tokens out of 8000 at that moment. These are observed response headers for this account/model at test time, not universal limits.
- **OpenRouter:** The successful response explicitly reported `cost=0` for that request. Free-model availability and account caps can change; recheck before production use.
- **Gemini:** The latest observed response was HTTP 503 high demand. No quota headers were returned. Do not infer quota exhaustion or authentication failure from this response.
- **SambaNova:** No inference request has been sent; no free inference entitlement is established.
- **Cloudflare Workers AI:** Official pricing states Workers Free includes 10,000 Neurons/day, resetting at 00:00 UTC. Workers Paid usage above that allocation is billed at $0.011/1,000 Neurons. The smoke test requires `CLOUDFLARE_FREE_TIER_CONFIRMED=true`; account-specific plan and eligibility remain unverified.

## Safety rules

- Never send private PDFs, personal documents, or secrets to hosted APIs.
- OpenRouter remains pinned to `openrouter/free`; never silently use a paid model.
- Groq inference remains guarded by `GROQ_FREE_TIER_CONFIRMED=true`.
- Do not add billing, purchase credits, or enable paid fallback.
- A successful text completion does **not** establish coding-agent tool/function compatibility.
- A provider counts as an independent backup only after its ownership/underlying model route, ongoing free eligibility, quota, and tool compatibility are understood.

## Next verification work

1. Keep Groq and OpenRouter as the two currently usable API routes.
2. Do not repeatedly retry Gemini while it returns 503; revisit later with a single controlled request.
3. Cloudflare adapter is ready but untested. Only run it after confirming the account is on Workers Free (not Workers Paid), then add its token/account ID and explicit guard.
4. Before any provider is used by the autonomous coding workflow, separately test file-reading/editing tool calls and bounded completion.
5. No automatic failover is implemented yet.

## Verification references

- Workflow: `.github/workflows/provider-verification.yml`
- Cloudflare pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Cloudflare REST API: https://developers.cloudflare.com/workers-ai/get-started/rest-api/
- Test client: `scripts/provider_smoke_test.py`
- Run IDs and logs are retained in GitHub Actions.
