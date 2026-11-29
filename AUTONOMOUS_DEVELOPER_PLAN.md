# Autonomous AI Developer — Bootstrap Plan

**Status:** Bootstrap merged into `main`; awaiting one-time API-key setup and a manual dry run.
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

The scheduled workflow is configured to skip without an API key. It runs once daily, has a 25-minute limit, and prevents overlapping runs. The current bootstrap workflow commits validated changes to `main` because the owner requested no daily approval. If repository protection prevents this, the run will fail safely and require a workflow adjustment.

## 6. One-time activation steps

1. Create a Gemini API key in Google AI Studio.
2. Add it to this repository as an Actions secret named exactly `GEMINI_API_KEY`.
3. (Completed) Bootstrap branch merged into `main` via PR #2.
4. Run the workflow manually once and inspect the Actions log.
5. If the dry run succeeds, leave the daily schedule enabled.

Never paste the API key into ChatGPT, an issue, or a repository file. Add it only through GitHub's encrypted Actions Secrets interface.

## 7. Current checkpoint

**AD-BOOTSTRAP-002**
- Created branch `ai-developer/bootstrap` and merged PR #2 into `main`.
- Added `GEMINI.md` with product constraints and autonomous operating rules.
- Added `.github/workflows/autonomous-developer.yml` with daily schedule, manual trigger, 25-minute cap, concurrency lock, safe skip when secret is absent, validation, and commit.
- Added this plan and updated `.gitignore` for agent-local credentials/configuration.
- No PKIS application code changed.
- No AI model call has run yet; the workflow has not been dry-run tested.
- Activation remains blocked until `GEMINI_API_KEY` is added as a GitHub Actions secret and the manual dry run succeeds.
