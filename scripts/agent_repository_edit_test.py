#!/usr/bin/env python3
"""Two-step, allowlisted repository-edit compatibility probe for Groq/Cloudflare.

The only writable repository path is tests/fixtures/agent_edit_probe.txt.
The workflow runs on a disposable test branch and never commits or pushes edits.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = Path("tests/fixtures/agent_edit_probe.txt")
TOOL_NAME = "edit_allowlisted_probe_file"
STEP1 = "PKIS_REPO_EDIT_V1"
STEP2 = "PKIS_REPO_EDIT_V2"
FINAL = "PKIS_REPO_EDIT_OK"
MAX_TOKENS = 192
TIMEOUT = 45

TOOL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Edit the one allowlisted repository probe fixture. First create it with the required initial text, then replace that text with the required updated text. No other path or operation is permitted.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["create", "replace"]},
                "content": {"type": "string"},
            },
            "required": ["operation", "content"],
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
        model = "@cf/zai-org/glm-4.7-flash"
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
            "User-Agent": "Android-Offline-PKIS-Repo-Edit-Test/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            status = response.status
            content_type = response.headers.get("Content-Type", "unknown")
            raw = response.read(512_000)
    except urllib.error.HTTPError as exc:
        status = exc.code
        content_type = exc.headers.get("Content-Type", "unknown") if exc.headers else "unknown"
        raw = exc.read(512_000)
        preview = safe_response_preview(raw, key)
        raise ApiResponseError(status, content_type, preview) from None

    try:
        return json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        preview = safe_response_preview(raw, key)
        raise ApiResponseError(status, content_type, preview) from None


class ApiResponseError(RuntimeError):
    def __init__(self, status: int, content_type: str, preview: str):
        super().__init__("api_response_not_valid_json")
        self.status = status
        self.content_type = content_type
        self.preview = preview


def safe_response_preview(raw: bytes, secret: str) -> str:
    """Return a short, redacted response hint without exposing credentials."""
    text = raw[:4096].decode("utf-8", errors="replace")
    if secret:
        text = text.replace(secret, "[REDACTED]")
    import re
    text = re.sub(r"(?i)bearer\s+\S+", "Bearer [REDACTED]", text)
    text = re.sub(r"(?i)(api[_-]?key|token|authorization)\s*[:=]\s*\S+", r"\1=[REDACTED]", text)
    text = re.sub(r"\b[A-Za-z0-9_-]{32,}\b", "[REDACTED_LONG_VALUE]", text)
    return " ".join(text.split())[:180]


class ToolArgumentsError(RuntimeError):
    def __init__(self, operation: str, preview: str):
        super().__init__("tool_arguments_not_valid_json")
        self.operation = operation
        self.preview = preview


def parse_tool_arguments(raw_arguments: str, expected_operation: str) -> dict:
    """Accept standard JSON or Cloudflare's narrowly defined XML-like tool format."""
    try:
        parsed = json.loads(raw_arguments)
    except json.JSONDecodeError:
        try:
            root = ET.fromstring(raw_arguments)
        except ET.ParseError:
            preview = safe_response_preview(raw_arguments.encode("utf-8", errors="replace"), "")
            raise ToolArgumentsError(expected_operation, preview) from None

        children = list(root)
        expected_tags = ["arg_key", "arg_value", "arg_key", "arg_value"]
        if (
            root.tag != "tool_call"
            or root.attrib
            or (root.text or "").strip() != TOOL_NAME
            or len(children) != 4
            or [child.tag for child in children] != expected_tags
            or any(child.attrib or list(child) for child in children)
        ):
            preview = safe_response_preview(raw_arguments.encode("utf-8", errors="replace"), "")
            raise ToolArgumentsError(expected_operation, preview)
        pairs = [
            ((children[0].text or "").strip(), children[1].text or ""),
            ((children[2].text or "").strip(), children[3].text or ""),
        ]
        if [key for key, _ in pairs] != ["operation", "content"]:
            preview = safe_response_preview(raw_arguments.encode("utf-8", errors="replace"), "")
            raise ToolArgumentsError(expected_operation, preview)
        parsed = dict(pairs)

    if not isinstance(parsed, dict) or set(parsed) != {"operation", "content"}:
        raise ValueError("invalid_tool_arguments")
    return parsed


def execute_allowlisted_edit(arguments_json: str, expected_operation: str) -> str:
    args = parse_tool_arguments(arguments_json, expected_operation)
    if not isinstance(args, dict) or set(args) != {"operation", "content"}:
        raise ValueError("invalid_tool_arguments")
    if args["operation"] != expected_operation:
        raise ValueError("unexpected_edit_operation")
    expected_content = STEP1 if expected_operation == "create" else STEP2
    if args["content"] != expected_content:
        raise ValueError("unexpected_edit_content")
    target = ROOT / TARGET
    if expected_operation == "create":
        if target.read_text(encoding="utf-8").strip() != "BASELINE":
            raise ValueError("fixture_baseline_mismatch")
        target.write_text(args["content"] + "\n", encoding="utf-8")
    else:
        if target.read_text(encoding="utf-8").strip() != STEP1:
            raise ValueError("create_step_not_verified")
        target.write_text(args["content"] + "\n", encoding="utf-8")
    return target.read_text(encoding="utf-8").strip()


def extract_single_tool_call(response: dict) -> tuple[dict, dict]:
    choices = response.get("choices") or []
    message = choices[0].get("message", {}) if choices else {}
    calls = message.get("tool_calls") or []
    if len(calls) != 1:
        raise ValueError("expected_exactly_one_tool_call")
    call = calls[0]
    if (call.get("function") or {}).get("name") != TOOL_NAME:
        raise ValueError("unexpected_tool_name")
    return message, call


def run(provider: str) -> int:
    try:
        url, key, model = provider_config(provider, os.environ)
    except RuntimeError as exc:
        print(f"RESULT provider={provider} status=SKIPPED reason={exc}")
        return 0

    target = ROOT / TARGET
    if not target.is_file() or target.read_text(encoding="utf-8").strip() != "BASELINE":
        print(f"RESULT provider={provider} status=FIXTURE_BASELINE_INVALID")
        return 1
    started = time.monotonic()
    messages = [
        {
            "role": "system",
            "content": (
                "You are testing repository file-edit tools. Call the supplied function exactly twice, "
                "sequentially. First call: operation=create, content=PKIS_REPO_EDIT_V1. "
                "After its successful tool result, call it again: operation=replace, "
                "content=PKIS_REPO_EDIT_V2. After the second successful tool result, reply exactly "
                "PKIS_REPO_EDIT_OK. Do not call any other tool and do not request or edit any other path."
            ),
        },
        {
            "role": "user",
            "content": "Perform the two required edits to the single allowlisted probe fixture, then confirm.",
        },
    ]

    try:
        for step, operation in ((1, "create"), (2, "replace")):
            response = post_chat(url, key, model, messages, force_tool=True)
            assistant, call = extract_single_tool_call(response)
            raw_arguments = (call.get("function") or {}).get("arguments", "{}")
            parsed_arguments = parse_tool_arguments(raw_arguments, operation)
            # Cloudflare emits XML-like arguments, but its next request requires
            # prior assistant tool-call history to contain canonical JSON.
            call["function"]["arguments"] = json.dumps(parsed_arguments, separators=(",", ":"))
            result = execute_allowlisted_edit(
                call["function"]["arguments"], operation
            )
            messages.extend([
                {"role": "assistant", "content": assistant.get("content"), "tool_calls": [call]},
                {"role": "tool", "tool_call_id": call.get("id"), "content": result},
            ])

        final = post_chat(url, key, model, messages, force_tool=False)
        choices = final.get("choices") or []
        final_message = choices[0].get("message", {}) if choices else {}
        final_text = final_message.get("content") or ""
        finish_reason = choices[0].get("finish_reason", "unknown") if choices else "no_choice"
        unexpected_calls = len(final_message.get("tool_calls") or [])

        diff_names = subprocess.check_output(
            ["git", "diff", "--name-only"], cwd=ROOT, text=True
        ).splitlines()
        status_lines = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True
        ).splitlines()
        subprocess.run(["git", "diff", "--check"], cwd=ROOT, check=True, capture_output=True, text=True)
        final_file = target.read_text(encoding="utf-8").strip()
        exact_diff = diff_names == [TARGET.as_posix()]
        exact_status = len(status_lines) == 1 and status_lines[0].endswith(TARGET.as_posix())
        content_ok = final_file == STEP2
        marker_ok = FINAL in final_text
        ok = exact_diff and exact_status and content_ok and marker_ok and unexpected_calls == 0
        print(
            f"RESULT provider={provider} status={'REPO_EDIT_COMPAT_OK' if ok else 'REPO_EDIT_COMPAT_FAILED'} "
            f"model={model} tool_calls=2 file_content_verified={content_ok} "
            f"only_allowlisted_file_changed={exact_diff and exact_status} "
            f"final_contains_marker={marker_ok} final_content_chars={len(final_text)} "
            f"finish_reason={finish_reason} unexpected_final_tool_calls={unexpected_calls} "
            f"latency_s={time.monotonic()-started:.2f}"
        )
        return 0 if ok else 1
    except ToolArgumentsError as exc:
        print(
            f"RESULT provider={provider} status=TOOL_ARGUMENTS_ERROR operation={exc.operation} "
            f"preview={exc.preview!r} latency_s={time.monotonic()-started:.2f}"
        )
        return 1
    except ApiResponseError as exc:
        print(
            f"RESULT provider={provider} status=API_RESPONSE_ERROR http={exc.status} "
            f"content_type={exc.content_type!r} preview={exc.preview!r} "
            f"latency_s={time.monotonic()-started:.2f}"
        )
        return 1
    except urllib.error.HTTPError as exc:
        print(f"RESULT provider={provider} status=HTTP_ERROR http={exc.code} latency_s={time.monotonic()-started:.2f}")
        return 1
    except Exception as exc:
        # Deliberately report exception type only; never print request payloads or credentials.
        print(f"RESULT provider={provider} status=ERROR type={type(exc).__name__} latency_s={time.monotonic()-started:.2f}")
        return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/agent_repository_edit_test.py groq|cloudflare")
        raise SystemExit(2)
    raise SystemExit(run(sys.argv[1]))
