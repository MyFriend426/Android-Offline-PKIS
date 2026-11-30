# Cloudflare Workers AI Adapter — 2026-11-30

## Research
- Official Cloudflare pricing states Workers Free includes 10,000 Neurons/day, resetting at 00:00 UTC.
- Workers Paid charges $0.011 per 1,000 Neurons above the included daily allocation.
- The smoke test is therefore blocked unless the owner confirms the account is on Workers Free.
- Selected documented model: `@cf/meta/llama-3.1-8b-instruct`.

## Changes
- Added a direct REST smoke-test adapter, explicit Free-plan guard, account-ID variable, and workflow selector.
- Added unit tests for the guard and request construction and wired them into provider-verification CI.
- Updated provider/project status and changelog.

## Validation
- Live inference deliberately not run: account token, account ID and Free-plan confirmation are not configured.
- Unit tests are committed for CI execution; no live provider success is claimed.
- This verifies only request construction and response parsing, not tool/function calling.

## Next step
Only if the Cloudflare dashboard confirms Workers Free: add `CLOUDFLARE_API_TOKEN` as an Actions secret, `CLOUDFLARE_ACCOUNT_ID` as an Actions variable, and `CLOUDFLARE_FREE_TIER_CONFIRMED=true` as an Actions variable. Then run provider `cloudflare` once.
