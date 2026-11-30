# Cloudflare Workers AI Adapter — 2026-11-30

## Research and zero-spend guard
- The owner confirmed the Cloudflare dashboard showed **Workers Free — Active** and **no payment method on file**.
- Official Cloudflare pricing lists 10,000 Neurons/day on Workers Free. Workers Paid usage above the included allocation is billable; do not upgrade or add a payment method for this project.
- Selected model: `@cf/meta/llama-3.1-8b-instruct`.
- The smoke-test workflow requires the explicit repository variable `CLOUDFLARE_FREE_TIER_CONFIRMED=true`, the account ID variable, and the API token secret. The guard is fail-closed.

## Changes
- Added a direct REST smoke-test adapter, explicit Free-plan guard, account-ID variable, and workflow selector.
- Added unit tests for the guard and request construction and wired them into provider-verification CI.
- Updated provider/project status and changelog.

## Validation
- Owner configured `CLOUDFLARE_API_TOKEN` as an Actions secret and `CLOUDFLARE_ACCOUNT_ID` plus `CLOUDFLARE_FREE_TIER_CONFIRMED=true` as Actions variables.
- First attempts safely skipped because the guard variable and then account ID were missing. After correction, the live smoke test completed:
  ```
  RESULT provider=cloudflare status=MODEL_RESPONSE_OK model=@cf/meta/llama-3.1-8b-instruct cost=unknown latency_s=0.37 quota={} response='return PKIS_PROVIDER_OK ...'
  SUMMARY passed=1 failed=0 skipped=0 selected=1
  ```
- Unit tests passed:
  ```
  test_builds_account_scoped_request_and_parses_response ... ok
  test_requires_explicit_free_plan_guard ... ok
  Ran 2 tests in 0.001s
  OK
  ```
- This verifies API authentication, request/response handling, and a non-empty model response. The model did **not** return the exact requested sentinel; strict instruction following is therefore not verified.
- Response headers did not expose quota data and the test reports `cost=unknown`. Do not describe this as a per-request zero-cost audit. The no-payment-method + Workers Free dashboard confirmation and explicit guard are the current zero-spend controls.
- **Not verified:** tool/function calling, coding-agent compatibility, reliable file read/write, or autonomous development.

## Next step
Run an isolated, low-token coding-agent compatibility evaluation (strict output and tool-call/file-operation tests) before wiring Cloudflare into autonomous development or any failover chain. Keep it separate from production changes, with no paid fallback and no private documents.
