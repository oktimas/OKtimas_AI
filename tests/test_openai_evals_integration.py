"""Offline tests for OpenAI Evals adapter without heavy brain package imports."""
import importlib.util
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "openai_evals_integration_under_test",
    ROOT / "brain" / "openai_evals_integration.py",
)
oe = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(oe)


class OpenAIEvalsIntegrationTests(unittest.TestCase):
    def test_check_offline_metadata_and_attribution(self):
        with patch.object(oe, "is_openai_evals_available", return_value=False):
            result = oe.tool_openai_evals(op="check")
        self.assertTrue(result["ok"])
        self.assertFalse(result["available"])
        self.assertEqual(result["upstream_version_pinned"], "3.0.1.post1")
        self.assertIn("MIT", result["license"])
        self.assertIn("dataset", result["license"].lower())
        self.assertIn("github.com/openai/evals", result["repo"])

    def test_unavailable_is_structured_not_raise(self):
        with patch.object(oe, "is_openai_evals_available", return_value=False):
            result = oe.tool_openai_evals(op="run", eval_name="basic-match")
        self.assertFalse(result["ok"])
        self.assertIn("not installed", result["error"])
        with patch.object(oe, "is_openai_evals_available", return_value=False):
            self.assertIsNone(oe.openai_evals_run("basic-match"))

    def test_non_dummy_completion_requires_network_approval(self):
        with patch.object(oe, "is_openai_evals_available", return_value=True), \
             patch.object(oe.subprocess, "run") as run:
            result = oe.tool_openai_evals(
                op="run", eval_name="basic-match", completion_fn="gpt-4o",
                allow_network=False,
            )
        self.assertFalse(result["ok"])
        self.assertIn("allow_network=true", result["error"])
        run.assert_not_called()

    def test_run_uses_upstream_oaieval_argv_no_shell_and_redacts(self):
        completed = SimpleNamespace(
            returncode=0,
            stdout="ok api_key=supersecret sk-abcdefgh12345678",
            stderr="password=hunter2",
        )
        with patch.object(oe, "is_openai_evals_available", return_value=True), \
             patch.object(oe, "_command_prefix", return_value=["oaieval"]), \
             patch.object(oe.subprocess, "run", return_value=completed) as run:
            result = oe.tool_openai_evals(
                op="run", eval_name="basic-match", completion_fn="dummy",
                max_samples=1, extra_eval_params="foo=bar",
                completion_args="temperature=0", dry_run=True, timeout=10,
            )
        self.assertTrue(result["ok"])
        args, kwargs = run.call_args
        argv = args[0]
        self.assertEqual(argv[:3], ["oaieval", "dummy", "basic-match"])
        self.assertIn("--dry-run", argv)
        self.assertIn("--local-run", argv)
        self.assertIn("--no-cache", argv)
        self.assertNotIn("shell", kwargs)
        self.assertFalse(kwargs["check"])
        self.assertNotIn("supersecret", result["stdout"])
        self.assertNotIn("sk-abcdefgh12345678", result["stdout"])
        self.assertNotIn("hunter2", result["stderr"])

    def test_invalid_pairs_and_unknown_op_never_raise(self):
        with patch.object(oe, "is_openai_evals_available", return_value=True):
            invalid = oe.tool_openai_evals(op="run", eval_name="x", extra_eval_params="not-a-pair")
        self.assertFalse(invalid["ok"])
        self.assertFalse(oe.tool_openai_evals(op="nope")["ok"])

    def test_redaction_does_not_append_original_secret(self):
        text = "api_key=secret sk-abcdefgh12345678 token:abc123"
        redacted = oe._redact(text)
        self.assertNotIn("secret", redacted)
        self.assertNotIn("sk-abcdefgh12345678", redacted)
        self.assertNotIn("abc123", redacted)


if __name__ == "__main__":
    unittest.main()
