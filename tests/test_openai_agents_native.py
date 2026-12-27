"""Offline tests for the native OpenAI Agents SDK adapter."""
import unittest
from unittest.mock import AsyncMock, patch, sentinel

from brain import openai_agents_integration as integration


class OpenAIAgentsNativeTests(unittest.TestCase):
    def test_make_agent_forwards_native_sdk_options(self):
        with patch.object(integration, "_AGENTS_AVAILABLE", True), patch.object(
            integration.agents, "Agent", return_value=sentinel.agent
        ) as agent_factory:
            result = integration.make_agent(
                "researcher",
                "Research carefully",
                tools=[sentinel.tool],
                model="test-model",
                handoffs=[sentinel.handoff],
            )

        self.assertIs(result, sentinel.agent)
        agent_factory.assert_called_once_with(
            name="researcher",
            instructions="Research carefully",
            tools=[sentinel.tool],
            model="test-model",
            handoffs=[sentinel.handoff],
        )

    def test_tool_supports_direct_decorator_factory(self):
        function = lambda value: value
        with patch.object(integration, "_AGENTS_AVAILABLE", True), patch.object(
            integration.agents,
            "function_tool",
            return_value=lambda fn: ("wrapped", fn),
        ) as tool_factory:
            self.assertEqual(integration.tool(function), ("wrapped", function))
            decorator = integration.tool(name_override="safe_lookup")

        tool_factory.assert_any_call()
        tool_factory.assert_called_with(name_override="safe_lookup")
        self.assertEqual(decorator(function), ("wrapped", function))

    def test_sync_run_requires_explicit_approval(self):
        with patch.object(integration, "_AGENTS_AVAILABLE", True), patch.object(
            integration.agents.Runner, "run_sync"
        ) as runner:
            with self.assertRaises(PermissionError):
                integration.run_sync(sentinel.agent, "question")

        runner.assert_not_called()

    def test_sync_run_disables_tracing_by_default(self):
        with patch.object(integration, "_AGENTS_AVAILABLE", True), patch.object(
            integration.agents.Runner,
            "run_sync",
            return_value=sentinel.result,
        ) as runner:
            result = integration.run_sync(
                sentinel.agent, "question", approved=True, max_turns=2
            )

        self.assertIs(result, sentinel.result)
        kwargs = runner.call_args.kwargs
        self.assertTrue(kwargs["run_config"].tracing_disabled)
        self.assertEqual(kwargs["max_turns"], 2)

    def test_async_run_requires_approval_and_calls_native_runner(self):
        async def run_test():
            with patch.object(integration, "_AGENTS_AVAILABLE", True), patch.object(
                integration.agents.Runner,
                "run",
                new_callable=AsyncMock,
                return_value=sentinel.result,
            ) as runner:
                with self.assertRaises(PermissionError):
                    await integration.run_async(sentinel.agent, "question")
                runner.assert_not_awaited()

                result = await integration.run_async(
                    sentinel.agent, "question", approved=True
                )

            self.assertIs(result, sentinel.result)
            self.assertTrue(runner.await_args.kwargs["run_config"].tracing_disabled)

        self.asyncio_run(run_test())

    def asyncio_run(self, coroutine):
        import asyncio

        asyncio.run(coroutine)

    def test_missing_sdk_is_reported_when_used(self):
        with patch.object(integration, "_AGENTS_AVAILABLE", False), patch.object(
            integration, "_AGENTS_IMPORT_ERROR", "ImportError: optional package missing"
        ):
            with self.assertRaisesRegex(RuntimeError, "optional package missing"):
                integration.make_agent("assistant", "Help")


if __name__ == "__main__":
    unittest.main()
