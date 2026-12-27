"""AutoGen integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch, sentinel

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import autogen_integration as ag


class AutoGenIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_is_autogen_available(self):
        self.assertIsInstance(ag.is_autogen_available(), bool)

    def test_autogen_get_info(self):
        info = ag.autogen_get_info()
        self.assertEqual(info["name"], "AutoGen")
        self.assertEqual(info["license"], "MIT (AgentChat package code)")
        self.assertIn("microsoft/autogen", info["repo"])
        self.assertEqual(info["package"], "autogen-agentchat")
        self.assertEqual(info["maintenance_status"], "archived")
        self.assertIn("CC BY 4.0", info["license_note"])
        self.assertIn("autogen_record_output", info["capabilities"])

    def test_autogen_memory_add_and_search(self):
        import time
        res = ag.autogen_memory_add("AutoGen test entry " + str(time.time()),
                                    namespace="agtest")
        self.assertIn("MEMORY", res)
        rows = ag.autogen_memory_search("AutoGen", namespace="agtest", k=2)
        self.assertIsInstance(rows, list)

    def test_create_agent_conversation_uses_agentchat_api(self):
        model_client = object()
        with patch.object(ag, "_AUTOGEN_AVAILABLE", True), patch.object(
            ag, "AssistantAgent", return_value=sentinel.agent
        ) as assistant_agent:
            result = ag.create_agent_conversation(
                {"model_client": model_client, "name": "test_agent"},
                system_message="Test instructions",
            )

        self.assertIs(result, sentinel.agent)
        assistant_agent.assert_called_once_with(
            model_client=model_client,
            name="test_agent",
            system_message="Test instructions",
        )

    def test_create_agent_conversation_rejects_missing_model_client(self):
        with patch.object(ag, "_AUTOGEN_AVAILABLE", True):
            with self.assertRaisesRegex(ValueError, "requires a model_client"):
                ag.create_agent_conversation()

    def test_create_agent_conversation_builds_openai_client_from_model(self):
        with patch.object(ag, "_AUTOGEN_AVAILABLE", True), patch.object(
            ag, "AssistantAgent", return_value=sentinel.agent
        ) as assistant_agent, patch(
            "autogen_ext.models.openai.OpenAIChatCompletionClient"
        ) as client_factory:
            result = ag.create_agent_conversation(
                "test-model", system_message="Test instructions"
            )

        self.assertIs(result, sentinel.agent)
        client_factory.assert_called_once_with(model="test-model")
        assistant_agent.assert_called_once_with(
            model_client=client_factory.return_value,
            name="oktimas_agent",
            system_message="Test instructions",
        )

    def test_create_agent_conversation_rejects_legacy_config(self):
        with patch.object(ag, "_AUTOGEN_AVAILABLE", True):
            with self.assertRaisesRegex(ValueError, "legacy AutoGen API"):
                ag.create_agent_conversation({"llm_config": False})

    def test_create_agent_conversation_returns_none_when_unavailable(self):
        with patch.object(ag, "_AUTOGEN_AVAILABLE", False):
            self.assertIsNone(ag.create_agent_conversation())


if __name__ == "__main__":
    unittest.main()
