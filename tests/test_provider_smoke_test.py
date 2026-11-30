import contextlib
import importlib.util
import io
import os
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "provider_smoke_test.py"
SPEC = importlib.util.spec_from_file_location("provider_smoke_test", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

class CloudflareSmokeTest(TestCase):
    def test_requires_explicit_free_plan_guard(self):
        env = {"CLOUDFLARE_API_TOKEN": "test-token", "CLOUDFLARE_ACCOUNT_ID": "test-account", "CLOUDFLARE_FREE_TIER_CONFIRMED": "false"}
        with patch.dict(os.environ, env, clear=False), patch.object(MODULE, "_json_request") as request:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = MODULE.run_provider("cloudflare")
        self.assertIsNone(result)
        request.assert_not_called()
        self.assertIn("zero_spend_guard_not_confirmed", output.getvalue())

    def test_builds_account_scoped_request_and_parses_response(self):
        env = {"CLOUDFLARE_API_TOKEN": "test-token", "CLOUDFLARE_ACCOUNT_ID": "account-123", "CLOUDFLARE_FREE_TIER_CONFIRMED": "true"}
        body = {"result": {"response": "PKIS_PROVIDER_OK"}, "success": True, "errors": [], "messages": []}
        with patch.dict(os.environ, env, clear=False), patch.object(MODULE, "_json_request", return_value=(200, {}, body, 0.1)) as request:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = MODULE.run_provider("cloudflare")
        self.assertTrue(result)
        url, headers, payload = request.call_args.args
        self.assertIn("/accounts/account-123/ai/run/@cf/meta/llama-3.1-8b-instruct", url)
        self.assertEqual(headers["Authorization"], "Bearer test-token")
        self.assertEqual(payload["prompt"], MODULE.PROMPT)
        self.assertLessEqual(payload["max_tokens"], 32)
        self.assertIn("MODEL_RESPONSE_OK", output.getvalue())
        self.assertNotIn("test-token", output.getvalue())

if __name__ == "__main__":
    import unittest
    unittest.main()
