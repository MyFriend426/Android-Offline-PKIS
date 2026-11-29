# Autonomous AI Developer — Bootstrap Plan

**Status:** Infrastructure planning branch; autonomous execution is NOT enabled yet.
**Target:** Daily cloud-based development of Android Offline PKIS with weekly progress reports and monthly architecture reviews.
**Owner involvement:** No daily approvals. The agent may work within the guardrails below and report weekly.

## 1. Existing project facts

- Repository: `MyFriend426/Android-Offline-PKIS`
- Default branch: `main`
- Target runtime: Android 11, Realme RMX3268, 4 GB RAM, non-root
- Development environment already used: Termux + Ubuntu proot
- Product goal: Android-first, offline-first personal document search and retrieval
- Current project milestone: M0 foundation; application implementation has not started.

## 2. Intended cloud architecture

1. **Scheduler:** GitHub Actions scheduled workflow.
2. **Coding agent:** A repository-aware coding agent invoked by the workflow.
3. **Model provider:** A supported model/API with an explicit, user-configured credential.
4. **Workspace:** Ephemeral GitHub Actions runner; no dependence on the Android phone being online.
5. **Task queue:** GitHub Issues and a persistent project task/checkpoint file.
6. **Version control:** Dedicated agent branches and commits.
7. **Quality gate:** Tests, lint/static checks where applicable, and a diff review before integration.
8. **Reporting:** Weekly GitHub issue/report; monthly architecture review.

## 3. Autonomy policy

The agent should:
- Read the roadmap, project status, recent commits, and open tasks before each run.
- Select one small, highest-priority, testable task from the approved PKIS roadmap.
- Research only when needed and record sources/assumptions.
- Make changes on an agent-owned branch, never directly on `main`.
- Run relevant tests and inspect its own diff.
- Commit successful work and open/update a pull request.
- Continue to the next task only within the configured run/time/token budget.
- Record failures and stop safely when blocked; do not repeatedly make the same failed change.
- Produce a weekly progress report and a monthly architecture review.

## 4. Automatic integration policy

The long-term goal is no daily human approval. Safe, low-risk changes may be automatically merged only after required checks pass and the merge policy is explicitly configured.

The agent must not automatically:
- Change security/permission boundaries or repository visibility.
- Add paid services, increase spending, or create external accounts.
- add credentials, personal documents, model weights, or private datasets to Git.
- Delete project history or rewrite protected branches.
- Make broad architectural migrations without a tested incremental path.

Until the automated test suite and merge safeguards exist, agent work must remain on its own branch/PR. This is a temporary bootstrap safeguard, not a requirement for daily manual review.

## 5. Required setup before the first autonomous run

- [ ] Choose the coding agent and confirm it can run inside GitHub Actions.
- [ ] Confirm the model provider and its free-tier/API limits. ChatGPT Free access does not itself provide API credits.
- [ ] Configure the required repository secret securely; never commit credentials.
- [ ] Add a scheduled workflow with a strict per-run time/cost limit and concurrency lock.
- [ ] Add a minimal CI workflow and baseline tests.
- [ ] Configure agent branch naming, PR creation, and safe merge rules.
- [ ] Test one manually triggered dry run before enabling a daily schedule.
- [ ] Confirm weekly and monthly reporting.

## 6. Resource and reliability rules

- Use one scheduled run per day initially, with a hard execution limit.
- Avoid overlapping runs.
- Persist progress in GitHub, not only in a temporary runner.
- Treat an interrupted run as incomplete unless its tests and checkpoint were saved.
- Do not claim a feature is complete merely because code was generated.
- A free tier may impose quotas, rate limits, or model restrictions; pause cleanly when exhausted rather than silently switching to paid usage.

## 7. Current blocker

The GitHub repository is accessible and writable, but no model-provider credential or coding-agent runtime has been configured. Therefore, a real autonomous coding schedule cannot safely be enabled yet. A scheduler without a working agent/model would only create failed or empty runs.

## 8. Next implementation sequence

1. Compare compatible coding-agent options for a GitHub Actions cloud runner and a genuinely free/low-cost model route.
2. Select one route based on current free quotas, permissions, and compatibility.
3. Add CI and a manual dry-run workflow.
4. Validate a harmless task (for example, update a small documentation section, test, and open a PR).
5. Only after success, enable daily scheduled development and weekly reporting.

**Checkpoint:** AD-BOOTSTRAP-001 — Dedicated branch and autonomous-developer plan created. No PKIS application files changed; no autonomous workflow is active.
