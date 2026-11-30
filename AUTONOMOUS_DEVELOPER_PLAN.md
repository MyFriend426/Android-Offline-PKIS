# Autonomous AI Developer — Bootstrap Plan

**Status:** Bootstrap and provider smoke-test tooling are merged into `main`; Gemini-only autonomous execution is currently blocked by provider availability. Groq, OpenRouter, and Cloudflare have successful generic text-response smoke tests. A separate bounded tool-call/file-round-trip compatibility probe is now implemented for Groq and Cloudflare, but it has not yet been run. Automatic failover is not implemented.
**Target:** Daily cloud-based development of Android Offline PKIS with weekly progress reports and monthly architecture reviews.
**Owner involvement:** No daily approvals. Weekly short review and monthly architecture review only.

## 1. Existing project facts

- Repository: `MyFriend426/Android-Offline-PKIS`
- Default branch: `main`
- Target runtime: Android 11, Realme RMX3268, 4 GB RAM, non-root
- Development environment already used: Termux + Ubuntu proot
- Product goal: Android-first, offline-first personal document search and retrieval
- Current project milestone: M0 foundation; application implementation has not started.

## 2. Selected bootstrap architecture

1. **Scheduler/runner:** GitHub Actions on a hosted Ubuntu runner.
2. **Coding agent:** Google Gemini CLI GitHub Action (`google-github-actions/run-gemini-cli`).
3. **Model access:** Gemini API through a Google AI Studio API key stored as GitHub Actions secret `GEMINI_API_KEY`.
4. **Workspace:** Ephemeral cloud runner; Android phone does not need to remain on.
5. **Project instructions:** `GEMINI.md`.
6. **Version control:** Workflow commits verified changes to `main` after validation. Git history provides recovery points.
7. **Quality gate:** `git diff --check`; Python tests are run when tests exist. Python source changes without discoverable tests are rejected.
8. **Reporting:** Dated run reports; weekly summary on Sundays; monthly architecture review on the first day of each month.

## 3. Why this route

- ChatGPT Free does not include Codex Cloud. Codex CLI is available for local work, but the Codex GitHub Action requires an OpenAI API key, which is separately billed.
- GitHub Copilot Free has limited coding/agent usage, but GitHub's plan comparison does not include Copilot in the cloud on Free.
- GitHub Models was retired on July 30, 2026, so it must not be used.
- Google AI Studio currently offers a limited free Gemini API tier, and Pakistan is listed as a supported region. Free-tier limits and model availability can change. Google states free-tier content may be used to improve its products; do not send private documents or sensitive data.

## 4. Autonomy policy

The agent should:
- Read the roadmap, project status, recent commits, and repository files before each run.
- Select one small, highest-priority, testable task from the approved PKIS roadmap.
- Research only when needed and record sources/assumptions.
- Work independently without daily owner approval.
- Run relevant tests and inspect its own diff.
- Update project status and create a dated report.
- Commit successful changes only after workflow validation.
- Stop safely when blocked, rate-limited, or tests fail; do not silently switch to paid usage.
- Include a weekly summary on Sunday and a monthly architecture review on the first day of the month.

## 5. Boundaries

The agent must not:
- Change repository visibility, GitHub permissions, branch protection, billing, or external account settings.
- Add paid services, create paid resources, or trigger charges.
- Commit credentials, personal documents, private datasets, model weights, or generated personal data.
- Delete history, force-push, or rewrite existing commits.
- Make broad architectural migrations without an incremental test path.
- Claim a feature is complete unless it has been tested.

The scheduled workflow currently invokes Gemini CLI only. It skips without `GEMINI_API_KEY`, runs once daily, has a 25-minute limit, and prevents overlapping runs. Recent Gemini provider-side 503 overload means autonomous runs may fail until Gemini service availability recovers; Groq/OpenRouter have not yet been wired in as coding-agent backends. The current bootstrap workflow commits validated changes to `main` because the owner requested no daily approval. If repository protection prevents this, the run will fail safely and require a workflow adjustment.

## 6. One-time activation steps

1. Create a Gemini API key in Google AI Studio.
2. Add it to this repository as an Actions secret named exactly `GEMINI_API_KEY`.
3. (Completed) Bootstrap branch merged into `main` via PR #2.
4. Run the workflow manually once and inspect the Actions log.
5. If the dry run succeeds, leave the daily schedule enabled.

Never paste the API key into ChatGPT, an issue, or a repository file. Add it only through GitHub's encrypted Actions Secrets interface.

## 8. Multi-provider backup strategy (approved direction; implementation pending)

The Gemini-only bootstrap is a single point of failure. The target is at least **five distinct AI API providers**, each with its own independently tracked quota and fallback state. Candidate shortlist for verification (not yet integrated):

1. Google Gemini API — current primary; free limits are per project/model and visible in AI Studio. Free-tier data may be used to improve Google products.
2. Groq — published model-specific RPM/RPD/TPM/TPD limits; inspect organization limits and response headers.
3. OpenRouter — free-model routing; current free-variant limits include a shared daily cap and per-minute cap; model availability can change.
4. Cloudflare Workers AI — free daily allocation measured in Neurons, not requests/tokens; some models require paid billing.
5. Cohere — trial quota is monthly API calls plus endpoint/model-specific per-minute limits; may be better as a specialist adapter than a general coding-agent backend.
6. Mistral / SambaNova / NVIDIA NIM — evaluate only after confirming current free access, card requirements, and coding-agent tool compatibility.

### Required quota inventory

For every provider and model, record its quota unit and scope separately: RPM, RPD, TPM, TPD, monthly calls/credits, compute units (e.g. Neurons), concurrency, reset time/timezone, and any account-specific overrides. Mark unpublished values as "unknown"; do not estimate. Capture source URL and last_verified_utc.

### Failover requirements

- At least five genuinely independent providers must be verified before calling the backup layer complete.
- Prefer zero-cost ongoing tiers; trial credits are labelled temporary and are not counted as permanent backups.
- Provider/model adapter must support the coding agent's actual tool use, not just a successful text completion.
- Use bounded retry/backoff, Retry-After, quota-aware circuit breakers, and per-provider budgets. On 429 quota exhaustion, stop using that provider until its reset; on 503, back off and then move to the next eligible provider.
- No paid fallback, no automatic billing activation, and no model with uncertain price. Fail closed at zero spend.
- API keys remain separate encrypted GitHub Actions secrets; absent keys disable only that provider. Never ask the owner to paste keys into chat or repository files.
- Do not send private user files or sensitive content to hosted APIs.

**Implementation status:** Requirements recorded only. No backup API has been connected or tested yet. Exact free quotas and provider compatibility must be re-verified against official docs and account dashboards immediately before integration.

## 10. Provider verification checkpoint (2026-11-30)

- Owner reports four secrets configured: GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY, SAMBANOVA_API_KEY. Secret values are not readable by the assistant and must never be printed.
- Added `scripts/provider_smoke_test.py` and manual-only workflow `.github/workflows/provider-verification.yml`.
- Added `PROVIDER_STATUS.md` to distinguish key presence, authentication, model-response verification, free quota, and zero-spend eligibility.
- The smoke test sends at most one short generic prompt to Gemini, Groq, OpenRouter, or Cloudflare Workers AI. OpenRouter is pinned to `openrouter/free`. Cloudflare requires `CLOUDFLARE_FREE_TIER_CONFIRMED=true` and an account ID.
- Groq inference is fail-closed until repository variable `GROQ_FREE_TIER_CONFIRMED=true` is set after verifying the account remains on Free tier and has not enabled paid billing.
- SambaNova is catalog/authentication-only. Official SambaNova plan information says inference requires a payment method and purchased credits on its Free plan; no generation request is sent.
- Gemini's latest provider smoke test returned HTTP 503 high demand after earlier timeouts. Do not repeatedly retry 503; the autonomous developer remains Gemini-only and is not yet proven resilient to this outage.
- **Cloudflare:** Live text inference verified for `@cf/meta/llama-3.1-8b-instruct`; owner confirmed Workers Free Active and no payment method on file. Cost remains `unknown` in the response, so retain the explicit Free-plan guard and never describe this as a per-request billing audit.
- Added `.github/workflows/agent-tool-compatibility.yml` and `scripts/agent_tool_compatibility_test.py`. This manual probe forces one function call, executes only a fixed temporary-file write/read operation, and asks for a final acknowledgement. It is bounded to Groq or Cloudflare, uses low token caps, and has no repository write access. **It is implemented but not yet executed.**
- Official Cloudflare documentation distinguishes traditional function calling from embedded function calling; embedded execution is not supported through the REST API. The probe therefore targets the OpenAI-compatible Chat Completions function-call round trip, not Cloudflare's embedded Workers-only helper.
- **Not yet implemented:** Automatic fallback and actual coding-agent integration. A successful isolated tool round trip is necessary evidence, but not sufficient proof that Gemini CLI or another complete coding agent can use that provider as its backend.
- Next: manually run `PKIS Agent Tool Compatibility` once for `cloudflare` and once for `groq`; review the exact result. Do not connect either provider to autonomous production runs until the tool round trip succeeds and a separate coding-agent integration path is proven.

## 9. Current checkpoint

**AD-BOOTSTRAP-002**
- Created branch `ai-developer/bootstrap` and merged PR #2 into `main`.
- Added `GEMINI.md` with product constraints and autonomous operating rules.
- Added `.github/workflows/autonomous-developer.yml` with daily schedule, manual trigger, 25-minute cap, concurrency lock, safe skip when secret is absent, validation, and commit.
- Added this plan and updated `.gitignore` for agent-local credentials/configuration.
- No PKIS application code changed.
- Provider smoke tests have run: Groq and OpenRouter returned valid model responses. The separate autonomous Gemini CLI workflow has not completed a successful end-to-end dry run.
- `GEMINI_API_KEY` is configured per owner report, but autonomous execution remains dependent on Gemini availability; multi-provider coding-agent failover is not implemented.
