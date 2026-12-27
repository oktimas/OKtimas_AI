"""LangChain integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langchain_integration as lc


class LangChainIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_is_langchain_available(self):
        self.assertIsInstance(lc.is_langchain_available(), bool)

    def test_langchain_get_info(self):
        info = lc.langchain_get_info()
        self.assertEqual(info["name"], "LangChain")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("langchain-ai/langchain", info["repo"])
        self.assertIn("version", info)
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_langchain_memory_add_and_search(self):
        import time
        res = lc.langchain_memory_add("LangChain test entry " + str(time.time()),
                                      namespace="lctest")
        self.assertIn("MEMORY", res)
        rows = lc.langchain_memory_search("LangChain", namespace="lctest", k=2)
        self.assertIsInstance(rows, list)

    def test_create_conversation_chain_executes_lcel(self):
        if not lc.is_langchain_available():
            self.skipTest("LangChain is not installed")
        from langchain_core.messages import AIMessage
        from langchain_core.runnables import RunnableLambda

        model = RunnableLambda(lambda _: AIMessage(content="chain output"))
        chain = lc.create_conversation_chain(model, "Reply to {input}")
        self.assertEqual(chain.invoke({"input": "hello"}), "chain output")

    def test_create_conversation_chain_returns_none_when_unavailable(self):
        with patch.object(lc, "_LANGCHAIN_AVAILABLE", False):
            self.assertIsNone(lc.create_conversation_chain(None, ""))

    def test_create_agent_none_when_unavailable(self):
        with patch.object(lc, "_LANGCHAIN_AVAILABLE", False):
            self.assertIsNone(lc.create_agent(None, []))

    def test_create_agent_executes_without_network(self):
        if not lc.is_langchain_available():
            self.skipTest("LangChain is not installed")
        from langchain_core.language_models.fake_chat_models import FakeListChatModel

        agent = lc.create_agent(FakeListChatModel(responses=["agent output"]), [])
        result = agent.invoke({"messages": [("user", "hello")]})
        self.assertEqual(result["messages"][-1].content, "agent output")

    def test_create_agent_integrates_task_memory_context(self):
        calls = []

        def modern_factory(model, *, tools, **kwargs):
            calls.append((model, tools, kwargs))
            return "agent"

        with patch("langchain.agents.create_agent", new=modern_factory), \
             patch.object(lc, "okta_prefix", return_value="[memory context]"):
            result = lc.create_agent(
                "model", [], task="find answer", system_prompt="base prompt"
            )

        self.assertEqual(result, "agent")
        self.assertEqual(calls, [(
            "model", [], {"system_prompt": "base prompt\n\n[memory context]"}
        )])

    def test_memory_bridge_works_without_langchain_package(self):
        with patch.object(lc, "_LANGCHAIN_AVAILABLE", False), \
             patch("brain.memory_layer.mem_add", return_value="stored") as add, \
             patch("brain.memory_layer.mem_search", return_value="M-1: recalled"):
            self.assertEqual(lc.langchain_memory_add("hello", "ns"), "stored")
            self.assertEqual(lc.langchain_memory_search("hello", "ns"), [
                {"text": "recalled"}
            ])
        add.assert_called_once_with("hello", ns="ns")

    def test_okta_prefix_empty(self):
        with patch("brain.empire_kernel.agent_context", return_value="context") as ctx:
            prefix = lc.okta_prefix("current task")
        self.assertEqual(prefix, "context")
        ctx.assert_called_once_with("langchain", "current task")


if __name__ == "__main__":
    unittest.main()
