#!/usr/bin/env python3
"""One-request provider smoke test. Never prints API keys or full error payloads."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

PROMPT = "Reply exactly: PKIS_PROVIDER_OK"
TIMEOUT = 60
QUOTA_HEADERS = (
    "retry-after",
    "x-ratelimit-limit-requests",
    "x-ratelimit-remaining-requests",
    "x-ratelimit-reset-requests",
    "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-tokens",
    "x-ratelimit-reset-tokens",
)

PROVIDERS = {
    "gemini": {"secret": "GEMINI_API_KEY", "model": "gemini-3.8-flash"},
    "groq": {"secret": "GROQ_API_KEY", "model": "openai/gpt-oss-20b", "free_tier_guard": "GROQ_FREE_TIER_CONFIRMED"},
    "openrouter": {"secret": "OPENROUTER_API_KEY", "model": "openrouter/free"},
    "cloudflare": {"secret": "CLOUDFLARE_API_TOKEN", "model": "@cf/meta/llama-3.1-8b-instruct", "free_tier_guard": "CLOUDFLARE_FREE_TIER_CONFIRMED", "account_id_env": "CLOUDFLARE_ACCOUNT_ID"},
    # SambaNova currently documents pay-as-you-go pricing and says a payment
    # method plus purchased credits are required before inference. Catalog-only
    # auth check is safe; do not send a billable generation request.
    "sambanova": {"secret": "SAMBANOVA_API_KEY", "model": "catalog-only"},
}


def _json_request(url: str, headers: dict[str, str], payload: dict | None = None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers=headers, method="GET" if data is None else "POST")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            body = response.read(1_000_000)
            return response.status, dict(response.headers.items()), json.loads(body or b"{}"), time.monotonic() - started
    except urllib.error.HTTPError as exc:
        body = exc.read(16_384)
        raw_body = body.decode("utf-8", errors="replace")[:800]
        try:
            parsed = json.loads(body or b"{}")
        except (ValueError, TypeError):
            parsed = {}
        if isinstance(parsed, dict) and not parsed:
            parsed["_diagnostic_body"] = raw_body
        return exc.code, dict(exc.headers.items()), parsed, time.monotonic() - started
    except Exception as exc:  # Do not print exception text: it may contain a URL.
        return 0, {}, {"error": {"message": type(exc).__name__}}, time.monotonic() - started


def _error_summary(body: dict) -> str:
    raw = body.get("_diagnostic_body", "")
    if raw:
        raw = str(raw).replace("\\n", " ").replace("\\r", " ")
        # Never expose API-key-like values if a proxy unexpectedly echoes one.
        import re
        raw = re.sub(r"(?i)(gsk_[A-Za-z0-9_-]{8,}|Bearer\\s+\\S+)", "[REDACTED]", raw)
        return f"unstructured_http_body: {raw[:300]}"
    error = body.get("error", body)
    if isinstance(error, dict):
        code = error.get("code") or error.get("type") or "provider_error"
        message = error.get("message") or "No error message returned"
        return f"{str(code)[:60]}: {str(message)[:220]}"
    return "Unstructured provider error"



def _run_cloudflare(spec: dict, token: str) -> bool | None:
    if os.environ.get(spec["free_tier_guard"], "").lower() != "true":
        print("RESULT provider=cloudflare status=SKIPPED reason=zero_spend_guard_not_confirmed")
        return None
    account_id = os.environ.get(spec["account_id_env"], "").strip()
    if not account_id:
        print("RESULT provider=cloudflare status=SKIPPED reason=missing_account_id")
        return None
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{spec['model']}"
    payload = {"prompt": PROMPT, "temperature": 0, "max_tokens": 32}
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    status, response_headers, body, elapsed = _json_request(url, headers, payload)
    quota = {k: v for k, v in response_headers.items() if k.lower() in QUOTA_HEADERS}
    if 200 <= status < 300 and body.get("success") is True:
        result = body.get("result") or {}
        answer = result.get("response", "") if isinstance(result, dict) else ""
        if answer:
            safe_answer = " ".join(str(answer).split())[:100]
            print(f"RESULT provider=cloudflare status=MODEL_RESPONSE_OK model={spec['model']} cost=unknown latency_s={elapsed:.2f} quota={json.dumps(quota, sort_keys=True)} response={safe_answer!r}")
            return True
        print("RESULT provider=cloudflare status=EMPTY_RESPONSE")
        return False
    diagnostic_headers = {k: v for k, v in response_headers.items() if k.lower() in ("content-type", "server", "x-request-id", "request-id", "cf-ray")}
    print(f"RESULT provider=cloudflare status=PROVIDER_ERROR http={status} latency_s={elapsed:.2f} headers={json.dumps(diagnostic_headers, sort_keys=True)} detail={_error_summary(body)}")
    return False

def run_provider(name: str) -> bool | None:
    spec = PROVIDERS[name]
    key = os.environ.get(spec["secret"], "").strip()
    if not key:
        print(f"RESULT provider={name} status=SKIPPED reason=missing_secret")
        return None
    if name == "cloudflare":
        return _run_cloudflare(spec, key)
    if name == "groq" and os.environ.get(spec["free_tier_guard"], "").lower() != "true":
        print("RESULT provider=groq status=SKIPPED reason=zero_spend_guard_not_confirmed")
        return None

    if name == "sambanova":
        status, headers, body, elapsed = _json_request(
            "https://api.sambanova.ai/v1/models",
            {"Authorization": f"Bearer {key}", "Accept": "application/json"},
        )
        if 200 <= status < 300:
            print(f"RESULT provider={name} status=AUTH_AND_MODEL_CATALOG_OK inference=NOT_RUN reason=avoid_possible_paid_usage latency_s={elapsed:.2f}")
            return True
        print(f"RESULT provider={name} status=FAILED http={status} detail={_error_summary(body)}")
        return False

    if name == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{spec['model']}:generateContent?key={key}"
        payload = {"contents": [{"parts": [{"text": PROMPT}]}], "generationConfig": {"temperature": 0, "maxOutputTokens": 16}}
        headers = {"Content-Type": "application/json"}
    else:
        base = "https://api.groq.com/openai/v1" if name == "groq" else "https://openrouter.ai/api/v1"
        url = base + "/chat/completions"
        payload = {"model": spec["model"], "messages": [{"role": "user", "content": PROMPT}], "temperature": 0, "max_tokens": 128}
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        if name == "groq":
            # Identify this legitimate API client explicitly instead of urllib's generic default.
            headers["User-Agent"] = "Android-Offline-PKIS-Provider-Smoke-Test/1.0 (+https://github.com/MyFriend426/Android-Offline-PKIS)"
        if name == "openrouter":
            headers["X-Title"] = "Android Offline PKIS provider smoke test"

    status, response_headers, body, elapsed = _json_request(url, headers, payload)
    quota = {k: v for k, v in response_headers.items() if k.lower() in QUOTA_HEADERS}
    if 200 <= status < 300:
        choices = []
        message = {}
        if name == "gemini":
            candidates = body.get("candidates") or []
            parts = (candidates[0].get("content", {}).get("parts", []) if candidates else [])
            answer = " ".join(p.get("text", "") for p in parts if isinstance(p, dict))
        else:
            choices = body.get("choices") or []
            message = choices[0].get("message", {}) if choices else {}
            answer = message.get("content", "") if isinstance(message, dict) else ""
        if isinstance(answer, list):
            answer = " ".join(
                str(part.get("text", "")) for part in answer
                if isinstance(part, dict) and part.get("type") in ("text", "output_text")
            )
        usage = body.get("usage") or {}
        cost = usage.get("cost") if isinstance(usage, dict) else None
        actual_model = body.get("model", spec["model"])
        actual_provider = body.get("provider", "unknown")
        finish_reason = choices[0].get("finish_reason", "unknown") if choices else "unknown"
        request_id = body.get("id", "unknown")
        if name == "openrouter" and cost is None:
            print(f"RESULT provider={name} status=COST_UNKNOWN http={status} model={actual_model} provider_route={actual_provider} finish_reason={finish_reason} request_id={request_id} usage={json.dumps(usage, sort_keys=True)}")
            return False
        if name == "openrouter" and cost != 0 and cost != 0.0:
            print(f"RESULT provider={name} status=NONZERO_COST_BLOCKED http={status} cost={cost!r} model={actual_model} provider_route={actual_provider} request_id={request_id}")
            return False
        if not answer:
            reasoning = message.get("reasoning") or message.get("reasoning_content") if isinstance(message, dict) else None
            reasoning_present = bool(reasoning)
            print(f"RESULT provider={name} status=EMPTY_RESPONSE http={status} model={actual_model} provider_route={actual_provider} finish_reason={finish_reason} reasoning_present={reasoning_present} cost={cost!r} request_id={request_id} usage={json.dumps(usage, sort_keys=True)} quota={json.dumps(quota, sort_keys=True)}")
            return False
        safe_answer = " ".join(str(answer).split())[:100]
        print(f"RESULT provider={name} status=MODEL_RESPONSE_OK model={actual_model} provider_route={actual_provider} cost={cost!r} finish_reason={finish_reason} request_id={request_id} latency_s={elapsed:.2f} quota={json.dumps(quota, sort_keys=True)} response={safe_answer!r}")
        return True

    category = "QUOTA_OR_RATE_LIMIT" if status == 429 else "BILLING_OR_PAYMENT_REQUIRED" if status == 402 else "AUTH_FAILED" if status in (401, 403) else "PROVIDER_ERROR"
    diagnostic_headers = {k: v for k, v in response_headers.items() if k.lower() in ("content-type", "server", "x-request-id", "request-id", "cf-ray")}
    print(f"RESULT provider={name} status={category} http={status} latency_s={elapsed:.2f} headers={json.dumps(diagnostic_headers, sort_keys=True)} quota={json.dumps(quota, sort_keys=True)} detail={_error_summary(body)}")
    return False


def main() -> int:
    selected = sys.argv[1] if len(sys.argv) > 1 else "all"
    names = list(PROVIDERS) if selected == "all" else [selected]
    if any(name not in PROVIDERS for name in names):
        print("Unknown provider selection.")
        return 2
    results = [run_provider(name) for name in names]
    passed = sum(result is True for result in results)
    failed = sum(result is False for result in results)
    skipped = sum(result is None for result in results)
    print(f"SUMMARY passed={passed} failed={failed} skipped={skipped} selected={len(results)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
