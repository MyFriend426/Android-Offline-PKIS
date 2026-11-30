#!/usr/bin/env python3
"""Bounded provider tool-call round-trip test; executes one fixed temp-file tool only."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

TOOL_NAME = "write_and_read_checkpoint"
MARKER = "PKIS_AGENT_TOOL_OK"
MAX_TOKENS = 128
TIMEOUT = 45

TOOL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Write the exact supplied text to a temporary test file, then read it back. Use only for this compatibility test.",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        },
    },
}


def provider_config(provider: str, env: dict[str, str]) -> tuple[str, str, str]:
    if provider == "groq":
        if env.get("GROQ_FREE_TIER_CONFIRMED", "").lower() != "true":
            raise RuntimeError("zero_spend_guard_not_confirmed")
        key = env.get("GROQ_API_KEY", "").strip()
        model = "openai/gpt-oss-20b"
        url = "https://api.groq.com/openai/v1/chat/completions"
    elif provider == "cloudflare":
        if env.get("CLOUDFLARE_FREE_TIER_CONFIRMED", "").lower() != "true":
            raise RuntimeError("zero_spend_guard_not_confirmed")
        key = env.get("CLOUDFLARE_API_TOKEN", "").strip()
        account = env.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
        if not account:
            raise RuntimeError("missing_account_id")
        model = "@cf/meta/llama-3.1-8b-instruct"
        url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/v1/chat/completions"
    else:
        raise RuntimeError("unsupported_provider")
    if not key:
        raise RuntimeError("missing_secret")
    return url, key, model


def post_chat(url: str, key: str, model: str, messages: list[dict], *, force_tool: bool) -> dict:
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
    }
    if force_tool:
        payload["tools"] = [TOOL]
        payload["tool_choice"] = {"type": "function", "function": {"name": TOOL_NAME}}
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "Android-Offline-PKIS-Agent-Tool-Test/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        raw = response.read(512_000)
    return json.loads(raw)


def execute_fixed_tool(arguments_json: str, root: Path) -> str:
    args = json.loads(arguments_json)
    if not isinstance(args, dict) or set(args) != {"text"} or not isinstance(args["text"], str):
        raise ValueError("invalid_tool_arguments")
    if len(args["text"]) > 80:
        raise ValueError("tool_text_too_long")
    target = root / "agent-tool-test.txt"
    target.write_text(args["text"], encoding="utf-8")
    return target.read_text(encoding="utf-8")


def run(provider: str) -> int:
    try:
        url, key, model = provider_config(provider, os.environ)
    except RuntimeError as exc:
        print(f"RESULT provider={provider} status=SKIPPED reason={exc}")
        return 0

    messages = [{
        "role": "user",
        "content": f"Call the provided function exactly once with text set to {MARKER}. Do not answer without calling it.",
    }]
    started = time.monotonic()
    try:
        first = post_chat(url, key, model, messages, force_tool=True)
        choices = first.get("choices") or []
        assistant = choices[0].get("message", {}) if choices else {}
        calls = assistant.get("tool_calls") or []
        if len(calls) != 1:
            print(f"RESULT provider={provider} status=TOOL_CALL_NOT_RETURNED model={model} latency_s={time.monotonic()-started:.2f}")
            return 1
        call = calls[0]
        function = call.get("function") or {}
        if function.get("name") != TOOL_NAME:
            print(f"RESULT provider={provider} status=UNEXPECTED_TOOL_NAME")
            return 1

        with tempfile.TemporaryDirectory(prefix="pkis-agent-tool-") as temp:
            tool_result = execute_fixed_tool(function.get("arguments", "{}"), Path(temp))
        if tool_result != MARKER:
            print(f"RESULT provider={provider} status=LOCAL_FILE_ROUNDTRIP_FAILED")
            return 1

        messages.extend([
            {"role": "assistant", "content": assistant.get("content"), "tool_calls": calls},
            {"role": "tool", "tool_call_id": call.get("id"), "content": tool_result},
        ])
        second = post_chat(url, key, model, messages, force_tool=False)
        final_choices = second.get("choices") or []
        final_message = final_choices[0].get("message", {}) if final_choices else {}
        final_text = final_message.get("content") or ""
        ok = MARKER in final_text
        print(
            f"RESULT provider={provider} status={'AGENT_TOOL_ROUNDTRIP_OK' if ok else 'FINAL_RESPONSE_NOT_VERIFIED'} "
            f"model={model} tool_call_count=1 local_temp_file_roundtrip=ok "
            f"final_contains_marker={ok} latency_s={time.monotonic()-started:.2f}"
        )
        return 0 if ok else 1
    except urllib.error.HTTPError as exc:
        print(f"RESULT provider={provider} status=HTTP_ERROR http={exc.code} latency_s={time.monotonic()-started:.2f}")
        return 1
    except Exception as exc:
        print(f"RESULT provider={provider} status=ERROR type={type(exc).__name__} latency_s={time.monotonic()-started:.2f}")
        return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: agent_tool_compatibility_test.py groq|cloudflare")
        raise SystemExit(2)
    raise SystemExit(run(sys.argv[1]))
