# Provider API Verification Status

**Last reviewed:** 2026-11-30  
**Purpose:** Track API-key presence, real inference tests, provider-specific quota facts, and zero-spend eligibility separately.

## Current status

| Provider | Secret reported present | Test implementation | Model-response verified | Zero-spend position |
|---|---:|---|---|---|
| Google Gemini | Yes | One tiny text generation request using `gemini-3.8-flash` | Not yet tested in this workflow | Official pricing lists a free tier for this model; account/project free-tier eligibility must still be confirmed. |
| Groq | Yes | One tiny text generation request using `openai/gpt-oss-20b` | Not yet tested in this workflow | Script blocks inference unless GitHub repository variable `GROQ_FREE_TIER_CONFIRMED=true`. Confirm account is on Free tier and has not upgraded/added billing first. |
| OpenRouter | Yes | One tiny text generation request using `openrouter/free` | Not yet tested in this workflow | Uses the free-only router, not a paid model ID. Provider docs say free variants have $0 model pricing and 20 RPM / 50 RPD limits; failed attempts count toward daily cap. |
| SambaNova | Yes | Authenticated `GET /v1/models` only | **Not run** | Official plan page says Free plan requires adding a payment method and purchasing credits before inference. No generation request is sent, to avoid possible charges. Not counted as a working free inference backup. |

"Secret reported present" is based on the owner's confirmation. GitHub does not reveal secret values, and this repository workflow never prints them.

## Quota inventory (published vs account-specific)

| Provider | Published quota facts | Account-specific values still required |
|---|---|---|
| Gemini | Previous failed run log reported 20 free-tier generation requests/day for the model/project at that time. | Current RPM/TPM/RPD, reset time, free-tier eligibility and any project restrictions in AI Studio. |
| Groq | Free-tier limits are model- and organization-specific; limits are visible in the Groq console. The API returns rate-limit headers such as remaining requests/tokens and reset values. | Exact current Free-tier RPM/RPD/TPM/TPD for this organization. Do not substitute Developer-plan limits. |
| OpenRouter | Free variants: 20 requests/minute and 50 requests/day; daily limit rises only after a qualifying credit purchase. | Any account-specific restrictions and current available free model routing. Do not purchase credits for this project. |
| SambaNova | Free plan is described as pay-as-you-go credits and requires a payment method plus purchased credits to run first requests. | No spend-approved inference tier currently confirmed. |

## Safe verification workflow

Run manually from GitHub Actions: **PKIS Provider Verification**.

- Select one provider or `all`.
- Each inference provider receives exactly one small generic prompt; no private documents are sent.
- The OpenRouter test uses `openrouter/free` only.
- Groq inference is skipped unless the repository variable `GROQ_FREE_TIER_CONFIRMED` is set to `true` after the owner verifies the account is still on the Free tier and has no paid billing enabled.
- SambaNova only receives a model-catalog GET request. No paid inference request is made.
- Logs show status, latency, and allowlisted quota headers. API keys and authorization headers are never printed.
- This workflow is diagnostic only. It does not yet implement automatic fallback or change the autonomous developer's Gemini-only execution path.

## Official references

- Gemini pricing and free-tier model availability: https://ai.google.dev/gemini-api/docs/pricing
- Groq model list: https://console.groq.com/docs/models
- Groq rate limits and response headers: https://console.groq.com/docs/rate-limits
- Groq free-tier billing clarification: https://community.groq.com/t/free-tier/419
- OpenRouter free models and limits: https://openrouter.ai/collections/free-models
- SambaNova plan and billing: https://cloud.sambanova.ai/plans
- SambaNova API quickstart: https://cloud.sambanova.ai/dashboard

## Definition of a verified free backup

A provider counts only after all are true:
1. Authentication succeeds.
2. A model returns a valid response.
3. Account-specific free quota and reset are recorded.
4. No payment method, paid plan, credit purchase, or automatic paid fallback is required for that test.
5. Tool/function-calling compatibility is separately tested before it is used as a coding-agent backend.
