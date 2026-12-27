"""Repo 41-62 professional integration profile tests."""

import unittest

from brain import repo41_62_integration as integration
from brain.tool_registry import TOOLS, run_tool


class Repo41To62IntegrationTests(unittest.TestCase):
    def test_exact_sequential_repository_list(self):
        repos = integration.repo41_62_list()
        self.assertEqual(len(repos), 22)
        self.assertEqual([r["number"] for r in repos], list(range(41, 63)))
        self.assertEqual(repos[0]["repo"], "https://github.com/openai/evals")
        self.assertEqual(repos[-1]["repo"], "https://github.com/e2b-dev/awesome-ai-agents")

    def test_no_fake_vendoring_or_full_verification(self):
        result = integration.repo41_62_status()
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 22)
        for repo in result["repositories"]:
            self.assertFalse(repo["upstream_code_vendored"])
            self.assertFalse(repo["full_upstream_verified"])
            self.assertTrue(repo["sequential"])
            self.assertTrue(repo["safety"]["external_network_requires_approval"])
            self.assertTrue(repo["safety"]["external_send_requires_approval"])
            self.assertTrue(repo["safety"]["secrets_must_not_be_logged"])

    def test_license_truth_not_simplified_to_mit_or_apache(self):
        by_number = {r.number: r for r in integration.REPOSITORIES}
        self.assertIn("Elastic License 2.0", by_number[43].license)
        self.assertIn("Sustainable Use", by_number[47].license)
        self.assertIn("Modified Apache-2.0", by_number[48].license)
        self.assertIn("commercial", by_number[49].license.lower())
        self.assertTrue(by_number[50].license.startswith("MIT"))
        self.assertNotEqual(by_number[50].license, "Apache-2.0")
        self.assertIn("BSD-2-Clause", by_number[54].license)
        self.assertTrue(by_number[47].no_code_copy)
        self.assertTrue(by_number[48].no_code_copy)
        self.assertTrue(by_number[49].no_code_copy)

    def test_invalid_number_and_op_are_structured(self):
        self.assertFalse(integration.repo41_62_status(number=40)["ok"])
        self.assertFalse(integration.repo41_62_status(number=63)["ok"])
        self.assertFalse(integration.tool_repo41_62(op="wat")["ok"])

    def test_real_registry_entries_not_late_tool_summary_only(self):
        required = {
            "repo41_62",
            "openai_evals",
            "langfuse_observability",
            "arize_phoenix_native",
            "nemo_guardrails",
            "nemo_rails",
            "guardrails_ai",
            "guardrails_validate",
            "flowise",
            "litellm",
            "litellm_chat",
            "ollama",
            "llama_cpp",
            "vllm",
            "pipecat",
            "livekit_agents",
        }
        self.assertTrue(required.issubset(TOOLS.keys()), sorted(required - TOOLS.keys()))

    def test_repo41_62_through_real_run_tool(self):
        result = run_tool("repo41_62", op="status", number=47)
        # run_tool may wrap/pack output; never allow fake full verification.
        rendered = str(result)
        self.assertIn("Sustainable Use", rendered)
        self.assertNotIn("full_upstream_verified': True", rendered)
        self.assertNotIn('"full_upstream_verified": true', rendered)

    def test_litellm_chat_blocks_external_network_by_default(self):
        result = run_tool(
            "litellm_chat",
            messages=[{"role": "user", "content": "hello"}],
            model="example/model",
        )
        self.assertFalse(result["ok"])
        self.assertFalse(result["external_network_attempted"])
        result = run_tool(
            "litellm_chat",
            messages=[{"role": "user", "content": "hello"}],
            model="example/model",
            allow_network="false",
        )
        self.assertFalse(result["ok"])
        self.assertFalse(result["external_network_attempted"])

    def test_known_fake_flowise_workflow_not_registered(self):
        self.assertNotIn("create_flowise_workflow", TOOLS)


if __name__ == "__main__":
    unittest.main()
