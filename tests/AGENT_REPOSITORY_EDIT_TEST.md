# Isolated agent repository-edit compatibility test

## Purpose
Test whether Groq or Cloudflare can complete a small, real repository-file edit through two sequential tool calls, rather than only writing a temporary file outside the repository.

## Isolation and safety
- Run only from branch `test/agent-repository-edit-compatibility`.
- The only writable path is `tests/fixtures/agent_edit_probe.txt`.
- The tool schema has no path argument; the harness hardcodes the allowlisted fixture.
- Only two exact operations and exact short contents are accepted: create `PKIS_REPO_EDIT_V1`, then replace with `PKIS_REPO_EDIT_V2`.
- The workflow has `contents: read`, does not commit, does not push, and does not create a pull request.
- The workflow sends only the public test prompt and fixed marker strings to the selected API. Never use private documents or secrets as prompt data.
- A passing result proves this narrow tool-mediated file-edit roundtrip only. It does not prove compatibility with Gemini CLI or a complete autonomous coding agent.

## Run
Open Actions → **PKIS Agent Repository Edit Compatibility** → Run workflow. Select provider `groq` or `cloudflare`. Ensure the workflow branch selector is set to `test/agent-repository-edit-compatibility`.

## Pass criteria
- Exactly two expected tool calls complete in sequence.
- The tracked fixture ends with exactly `PKIS_REPO_EDIT_V2`.
- Git reports exactly one changed path: the allowlisted fixture.
- `git diff --check` succeeds.
- Final model response contains `PKIS_REPO_EDIT_OK`.
- No unexpected final tool calls.

The test edit exists only in the ephemeral Actions checkout; it is discarded when the job ends.
