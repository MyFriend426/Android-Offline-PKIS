# Agent Tool Compatibility Probe — 2026-11-30

## Objective
Determine whether the already verified Groq and Cloudflare chat APIs can perform a minimal, standard function-call round trip before either is considered for autonomous coding.

## Implementation
- Added `scripts/agent_tool_compatibility_test.py`.
- Added manual workflow `.github/workflows/agent-tool-compatibility.yml`.
- Supports one provider per run: Groq or Cloudflare Workers AI.
- Requires the existing explicit Free-tier guard variables; no paid fallback exists.
- Forces one declared function call named `write_and_read_checkpoint`.
- The only executed operation writes and reads a fixed test file inside a temporary directory on the ephemeral GitHub runner. It cannot write to the repository or user device.
- The script checks that the model returns the tool call, the local file round-trip succeeds, and the model produces a final acknowledgement.
- Output is capped at 128 tokens per model response and the request timeout is bounded.

## Research notes
- Groq's official tool-use documentation lists `openai/gpt-oss-20b` as supporting local/remote tool use.
- Cloudflare documents OpenAI-compatible Chat Completions endpoints and traditional function calling for enabled models. Its embedded function-calling helper is Workers-only and is not the path used by this REST-based probe.
- Documentation-level support is not treated as proof for the exact selected Cloudflare model; live testing remains necessary.

## Validation status
- GitHub files and workflow committed to `main`.
- The compatibility workflow has **not yet been manually dispatched**, so no live tool-call result is claimed.
- No autonomous coding workflow or provider failover was changed.
- No private documents, personal data, or repository files are sent to either provider by this test.

## Next step
Run the manual workflow once for `cloudflare` and once for `groq`; review whether each reports `AGENT_TOOL_ROUNDTRIP_OK`. Even a pass is only a protocol/file-operation probe, not yet proof that Gemini CLI can use that provider as its model backend.
