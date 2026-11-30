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
- A later agent-tool compatibility attempt returned:
  ```
  RESULT provider=cloudflare status=HTTP_ERROR http=410 latency_s=0.10
  ```
- Root cause: the selected Llama 3.1 model is deprecated. This is not evidence of an invalid API token or account ID.
- The replacement model is documented as Free-plan accessible and tool-calling capable, but its live inference and tool round trip are **not yet verified**.
- The smoke-test API does not expose a per-request billing audit in the prior result (`cost=unknown`). Keep the Free-plan guard and monitor the account's Neurons usage. Do not claim zero cost solely from the absence of a payment method.

## Next step
Run the manual compatibility workflow again with provider `cloudflare`. If it succeeds, record the exact output and only then assess whether Cloudflare can be integrated into a bounded coding-agent adapter. A successful function-call round trip is necessary but not sufficient proof of Gemini CLI compatibility.
