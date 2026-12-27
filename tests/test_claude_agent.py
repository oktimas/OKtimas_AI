import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import asyncio
import base64
import importlib.util
import json
import json
import os
import sys
import types
import unittest
from concurrent.futures import Future
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from brain import claude_agent
from brain.claude_session_store import SQLiteSessionStore


async def _collect_async(iterable):
    return [item async for item in iterable]


class ClaudeAgentTests(unittest.TestCase):
    def test_workspace_paths_allow_project_files_and_block_secrets_and_escape(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            safe_file = root / "brain" / "engine.py"
            credential_file = root / "brain" / "settings.py"
            secret_file = root / "firebase_key.json"
            safe_file.parent.mkdir()
            safe_file.write_text("print('safe')", encoding="utf-8")
            credential_file.write_text(
                'API_KEY = "this-is-a-secret-value"\n', encoding="utf-8"
            )
            secret_file.write_text("private", encoding="utf-8")

            resolved, error = claude_agent._resolve_workspace_path(
                str(safe_file), root, require_file=True
            )
            self.assertEqual(resolved, safe_file.resolve())
            self.assertIsNone(error)

            for path in (
                "firebase_key.json",
                "brain/settings.py",
                "../outside.py",
                str(Path(temp_dir).parent / "outside.py"),
            ):
                with self.subTest(path=path):
                    resolved, error = claude_agent._resolve_workspace_path(
                        path, root, require_file=True
                    )
                    self.assertIsNone(resolved)
                    self.assertTrue(error)

    def test_image_access_is_project_scoped_and_checks_size_type_and_content(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            image = root / "diagram.png"
            image.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16)
            resolved, media_type, error = claude_agent._resolve_workspace_image(
                "diagram.png", root
            )
            self.assertEqual(resolved, image.resolve())
            self.assertEqual(media_type, "image/png")
            self.assertIsNone(error)

            unsupported = root / "document.pdf"
            unsupported.write_bytes(b"%PDF")
            self.assertIn(
                "Supported image types",
                claude_agent._resolve_workspace_image("document.pdf", root)[2],
            )
            mismatched = root / "fake.png"
            mismatched.write_bytes(b"not an image")
            self.assertIn(
                "does not match",
                claude_agent._resolve_workspace_image("fake.png", root)[2],
            )
            secret_image = root / ".env.png"
            secret_image.write_bytes(image.read_bytes())
            self.assertTrue(
                claude_agent._resolve_workspace_image(".env.png", root)[2]
            )
            self.assertTrue(
                claude_agent._resolve_workspace_image("../outside.png", root)[2]
            )

    def test_image_prompt_builds_sdk_streaming_image_message(self):
        with TemporaryDirectory() as temp_dir:
            image_path = Path(temp_dir) / "diagram.png"
            image_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
            image_path.write_bytes(image_bytes)
            messages = asyncio.run(_collect_async(
                claude_agent._image_prompt("Describe this", image_path, "image/png")
            ))

        self.assertEqual(len(messages), 1)
        blocks = messages[0]["message"]["content"]
        self.assertEqual(blocks[0], {"type": "text", "text": "Describe this"})
        self.assertEqual(blocks[1]["type"], "image")
        self.assertEqual(blocks[1]["source"]["media_type"], "image/png")
        self.assertEqual(
            blocks[1]["source"]["data"],
            base64.b64encode(image_bytes).decode("ascii"),
        )

    def test_pre_tool_hook_denies_recursive_search_and_sensitive_file_reads(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            guard = claude_agent._workspace_guard(root)

            denied_search = asyncio.run(guard(
                {"tool_name": "Grep", "tool_input": {"path": "."}},
                "tool-1", {},
            ))
            self.assertEqual(
                denied_search["hookSpecificOutput"]["permissionDecision"], "deny"
            )

            denied_read = asyncio.run(guard(
                {
                    "tool_name": "Read",
                    "tool_input": {"file_path": "brain/.env"},
                    "hook_event_name": "PreToolUse",
                },
                "tool-2", {},
            ))
            self.assertEqual(
                denied_read["hookSpecificOutput"]["permissionDecision"], "deny"
            )

    def test_sdk_query_uses_read_only_scoped_options_and_returns_session(self):
        options_seen = {}
        mcp_server_seen = {}
        sdk = types.ModuleType("claude_agent_sdk")

        def make_options(**kwargs):
            options_seen.update(kwargs)
            return kwargs

        class FakeClient:
            def __init__(self, options):
                options_seen["client_options"] = options

            async def connect(self):
                options_seen["connected"] = True

            async def query(self, prompt):
                options_seen["prompt"] = prompt

            async def receive_response(self):
                yield types.SimpleNamespace(
                    event={
                        "type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": "Live chunk"},
                    },
                    session_id="8e716635-3c89-482b-837f-9f99c141d96c",
                )
                yield types.SimpleNamespace(
                    content=[types.SimpleNamespace(text="Analysis complete.")],
                    session_id="8e716635-3c89-482b-837f-9f99c141d96c",
                )
                yield types.SimpleNamespace(
                    result="Analysis complete.",
                    total_cost_usd=0.0123,
                    num_turns=4,
                    session_id="8e716635-3c89-482b-837f-9f99c141d96c",
                    is_error=False,
                    permission_denials=[],
                    errors=[],
                    model_usage={
                        "test-model": {
                            "inputTokens": 125,
                            "outputTokens": 30,
                        }
                    },
                )

            async def disconnect(self):
                options_seen["disconnected"] = True

            async def interrupt(self):
                options_seen["interrupted"] = True

        sdk.ClaudeAgentOptions = make_options
        sdk.HookMatcher = lambda **kwargs: kwargs
        sdk.AgentDefinition = lambda **kwargs: kwargs
        sdk.ClaudeSDKClient = FakeClient

        def make_tool(name, description, schema, annotations=None):
            def decorate(handler):
                handler.tool_definition = (name, description, schema)
                handler.annotations = annotations
                return handler
            return decorate

        def make_mcp_server(**kwargs):
            mcp_server_seen.update(kwargs)
            return kwargs

        sdk.tool = make_tool
        sdk.ToolAnnotations = lambda **kwargs: kwargs
        sdk.create_sdk_mcp_server = make_mcp_server
        streamed_chunks = []
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-api-key"}, clear=False),
        ):
            result = claude_agent._run_agent(
                "Review the architecture", on_chunk=streamed_chunks.append
            )

        self.assertIn("Analysis complete.", result)
        self.assertIn("session: 8e716635-3c89-482b-837f-9f99c141d96c", result)
        self.assertIn("cost: $0.0123", result)
        self.assertIn("tokens: 125 in / 30 out", result)
        self.assertEqual(
            options_seen["tools"],
            ["Read", "Glob", "Grep", "WebSearch", "WebFetch", "Agent", "Skill"],
        )
        self.assertIn("Read", options_seen["allowed_tools"])
        self.assertIn("Agent", options_seen["allowed_tools"])
        self.assertIn(
            "mcp__oktimas__search_academic_papers",
            options_seen["allowed_tools"],
        )
        self.assertIn("Bash", options_seen["disallowed_tools"])
        self.assertNotIn("Write", options_seen["allowed_tools"])
        self.assertEqual(options_seen["setting_sources"], [])
        self.assertEqual(options_seen["permission_mode"], "default")
        self.assertEqual(options_seen["max_turns"], claude_agent._MAX_TURNS)
        self.assertEqual(
            options_seen["max_budget_usd"], claude_agent._MAX_BUDGET_USD
        )
        self.assertTrue(options_seen["include_partial_messages"])
        self.assertTrue(options_seen["include_hook_events"])
        self.assertIn("project-researcher", options_seen["agents"])
        self.assertIn("project-reviewer", options_seen["agents"])
        self.assertNotIn("Bash", options_seen["agents"]["project-reviewer"]["tools"])
        self.assertTrue(options_seen["strict_mcp_config"])
        self.assertEqual(
            options_seen["skills"],
            [
                "oktimas-workflows:research",
                "oktimas-workflows:code-review",
                "oktimas-workflows:implementation-plan",
            ],
        )
        self.assertEqual(
            options_seen["plugins"],
            [{
                "type": "local",
                "path": str(
                    claude_agent._PROJECT_ROOT
                    / "brain"
                    / "claude_agent_plugin"
                ),
            }],
        )
        self.assertEqual(mcp_server_seen["name"], "oktimas")
        self.assertEqual(
            [item.tool_definition[0] for item in mcp_server_seen["tools"]],
            [
                "search_web",
                "wikipedia",
                "search_academic_papers",
                "current_date",
            ],
        )
        self.assertEqual(
            mcp_server_seen["tools"][0].annotations,
            {"readOnlyHint": True, "openWorldHint": True},
        )
        self.assertTrue(
            mcp_server_seen["tools"][2].annotations["openWorldHint"]
        )
        self.assertTrue(
            mcp_server_seen["tools"][3].annotations["idempotentHint"]
        )
        self.assertIn("[Claude task id:", streamed_chunks[0])
        self.assertEqual(streamed_chunks[-1], "Live chunk")
        self.assertTrue(options_seen["connected"])
        self.assertTrue(options_seen["disconnected"])

    def test_structured_output_uses_json_schema_and_serializes_result(self):
        options_seen = {}

        def make_options(**kwargs):
            options_seen.update(kwargs)
            return kwargs

        class FakeClient:
            def __init__(self, options):
                pass

            async def connect(self):
                pass

            async def query(self, prompt):
                pass

            async def receive_response(self):
                yield types.SimpleNamespace(
                    structured_output={
                        "answer": "Done",
                        "key_points": ["Verified"],
                        "next_steps": [],
                    },
                    session_id="8e716635-3c89-482b-837f-9f99c141d96c",
                    total_cost_usd=0.02,
                    num_turns=2,
                    is_error=False,
                    permission_denials=[],
                    errors=[],
                )

            async def disconnect(self):
                pass

        sdk = types.ModuleType("claude_agent_sdk")
        sdk.AgentDefinition = lambda **kwargs: kwargs
        sdk.ClaudeAgentOptions = make_options
        sdk.HookMatcher = lambda **kwargs: kwargs
        sdk.ClaudeSDKClient = FakeClient
        sdk.tool = lambda *args, **kwargs: lambda handler: handler
        sdk.ToolAnnotations = lambda **kwargs: kwargs
        sdk.create_sdk_mcp_server = lambda **kwargs: kwargs
        with patch.dict(sys.modules, {"claude_agent_sdk": sdk}):
            result = claude_agent._run_agent(
                "Summarize the changes", structured_output=True
            )

        self.assertNotIn("request failed", result, result)
        self.assertEqual(options_seen["output_format"]["type"], "json_schema")
        self.assertEqual(json.loads(result.split("\n\n[", 1)[0])["answer"], "Done")
        self.assertIn("key_points", options_seen["output_format"]["schema"]["properties"])

    def test_live_stream_forwards_subagent_progress_and_rate_limit_warnings(self):
        class FakeClient:
            def __init__(self, options):
                pass

            async def connect(self):
                pass

            async def query(self, prompt):
                pass

            async def receive_response(self):
                progress = type("TaskProgressMessage", (), {})()
                progress.task_id = "subagent-task"
                progress.description = "Researching architecture"
                yield progress
                notification = type("TaskNotificationMessage", (), {})()
                notification.task_id = "subagent-task"
                notification.status = "completed"
                notification.summary = "Found relevant modules"
                yield notification
                yield types.SimpleNamespace(
                    rate_limit_info={
                        "status": "allowed_warning",
                        "utilization": 90,
                    }
                )
                yield types.SimpleNamespace(
                    result="Done", is_error=False, session_id="session-1"
                )

            async def disconnect(self):
                pass

        chunks = []
        result = asyncio.run(
            claude_agent._query_sdk(
                "Research this",
                object(),
                FakeClient,
                "feedface1234",
                on_chunk=chunks.append,
            )
        )
        self.assertIn("Subagent progress: Researching architecture", "".join(chunks))
        self.assertIn("Subagent completed: Found relevant modules", "".join(chunks))
        self.assertIn("Provider rate limit: allowed_warning", "".join(chunks))
        self.assertEqual(result[0], "Done")
        self.assertEqual(result[1], "session-1")
        self.assertEqual(result[4]["rate_limit"]["status"], "allowed_warning")

    def test_agent_options_support_valid_fallback_and_effort_settings(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

        with patch.dict(
            os.environ,
            {
                "OKTIMAS_CLAUDE_FALLBACK_MODEL": "fallback-model",
                "OKTIMAS_CLAUDE_EFFORT": "HIGH",
            },
            clear=False,
        ):
            options = claude_agent._build_sdk_options(
                ClaudeAgentOptions, HookMatcher
            )
        self.assertEqual(options.fallback_model, "fallback-model")
        self.assertEqual(options.effort, "high")

    def test_agent_rejects_invalid_effort_configuration(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

        with patch.dict(
            os.environ, {"OKTIMAS_CLAUDE_EFFORT": "unlimited"}, clear=False
        ):
            with self.assertRaisesRegex(ValueError, "OKTIMAS_CLAUDE_EFFORT"):
                claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)

    def test_safe_mcp_bridge_only_invokes_allowlisted_tools(self):
        sdk = types.ModuleType("claude_agent_sdk")

        def make_tool(name, description, schema, annotations=None):
            def decorate(handler):
                handler.tool_definition = (name, description, schema)
                handler.annotations = annotations
                return handler
            return decorate

        sdk.tool = make_tool
        sdk.ToolAnnotations = lambda **kwargs: kwargs
        sdk.create_sdk_mcp_server = lambda **kwargs: kwargs
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch(
                "brain.tool_registry.run_tool", return_value="Search results"
            ) as run_tool,
        ):
            server = claude_agent._build_oktimas_mcp_server()
            result = asyncio.run(server["tools"][0]({"query": "Oktimas"}))

        run_tool.assert_called_once_with("search_google", query="Oktimas")
        self.assertEqual(result["content"][0]["text"], "Search results")

    def test_mcp_bridge_bounds_inputs_and_outputs(self):
        sdk = types.ModuleType("claude_agent_sdk")

        def make_tool(name, description, schema, annotations=None):
            return lambda handler: handler

        sdk.tool = make_tool
        sdk.ToolAnnotations = lambda **kwargs: kwargs
        sdk.create_sdk_mcp_server = lambda **kwargs: kwargs
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch(
                "brain.tool_registry.run_tool", return_value="x" * 7000
            ) as run_tool,
        ):
            tools = claude_agent._build_oktimas_mcp_server()["tools"]
            bounded = asyncio.run(tools[0]({"query": " safe query "}))
            rejected = asyncio.run(tools[0]({"query": "x" * 501}))

        run_tool.assert_called_once_with("search_google", query="safe query")
        self.assertLessEqual(len(bounded["content"][0]["text"]), 6030)
        self.assertIn("truncated", bounded["content"][0]["text"])
        self.assertIn("500 characters or fewer", rejected["content"][0]["text"])

    def test_academic_mcp_search_uses_native_literature_engine_safely(self):
        sdk = types.ModuleType("claude_agent_sdk")

        def make_tool(name, description, schema, annotations=None):
            return lambda handler: handler

        sdk.tool = make_tool
        sdk.ToolAnnotations = lambda **kwargs: types.SimpleNamespace(**kwargs)
        sdk.create_sdk_mcp_server = lambda **kwargs: kwargs
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch(
                "brain.tool_registry.run_tool",
                return_value="arXiv:1234.5678 | Paper title",
            ) as run_tool,
        ):
            tools = claude_agent._build_oktimas_mcp_server()["tools"]
            result = asyncio.run(
                tools[2]({"query": "agent safety"})
            )
            rejected = asyncio.run(tools[2]({"query": "x" * 301}))

        run_tool.assert_called_once_with(
            "academic", text="academic search agent safety n 5"
        )
        self.assertIn("arXiv:1234.5678", result["content"][0]["text"])
        self.assertIn("300 characters or fewer", rejected["content"][0]["text"])

    def test_command_validates_session_ids_and_prompt_size(self):
        self.assertIn("valid session UUID", claude_agent.claude_agent_command(
            "resume not-a-session | inspect"
        ))
        self.assertIn("12000 characters", claude_agent.claude_agent_command(
            "ask " + ("x" * 12001)
        ))
        self.assertIn("SDK installed:", claude_agent.claude_agent_command(
            "claude agent status"
        ))
        self.assertIn("Format: structured", claude_agent.claude_agent_command(
            "claude agent structured"
        ))
        self.assertIn(
            "tasks | stop <task-id>",
            claude_agent.claude_agent_command("help"),
        )
        help_text = claude_agent.claude_agent_command("help")
        self.assertIn("/oktimas-workflows:research", help_text)

    def test_structured_command_enables_structured_output(self):
        with patch(
            "brain.claude_agent._run_agent", return_value="{}"
        ) as run_agent:
            result = claude_agent.claude_agent_command(
                "structured Give me key facts"
            )

        self.assertEqual(result, "{}")
        run_agent.assert_called_once_with(
            "Give me key facts",
            session_id=None,
            continue_session=False,
            on_chunk=None,
            structured_output=True,
            image_path=None,
        )

    def test_image_command_explicitly_selects_image_and_prompt(self):
        with patch(
            "brain.claude_agent._run_agent", return_value="Image analysis"
        ) as run_agent:
            result = claude_agent.claude_agent_command(
                "image brain/diagram.png | Explain this architecture"
            )

        self.assertEqual(result, "Image analysis")
        run_agent.assert_called_once_with(
            "Explain this architecture",
            session_id=None,
            continue_session=False,
            on_chunk=None,
            structured_output=False,
            image_path="brain/diagram.png",
        )

    def test_query_allows_sdk_managed_auth_without_api_key(self):
        sdk = types.ModuleType("claude_agent_sdk")
        sdk.AgentDefinition = object
        sdk.ClaudeAgentOptions = object
        sdk.HookMatcher = object
        sdk.ClaudeSDKClient = object
        with (
            patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}, clear=False),
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch("brain.claude_agent._build_sdk_options", return_value=object()),
            patch(
                "brain.claude_agent._query_sdk",
                new=AsyncMock(return_value=(
                    "Authenticated through SDK", None, None, None, {}
                )),
            ),
        ):
            result = claude_agent._run_agent("Review the architecture")
        self.assertTrue(result.startswith("Authenticated through SDK"))
        self.assertIn("task:", result)

    def test_active_tasks_can_be_listed_and_interrupted_by_id(self):
        task_id = "012345abcdef"
        client = types.SimpleNamespace(
            interrupt=AsyncMock(),
            get_context_usage=AsyncMock(return_value={
                "totalTokens": 300,
                "maxTokens": 1200,
                "percentage": 25.0,
                "model": "test-model",
            }),
        )
        loop = object()
        claude_agent._ACTIVE_TASKS[task_id] = {
            "client": client,
            "loop": loop,
            "stopping": False,
        }
        try:
            self.assertIn(task_id, claude_agent._active_tasks())

            def execute_control(coroutine, _loop):
                value = asyncio.run(coroutine)
                completed = Future()
                completed.set_result(value)
                return completed

            with patch(
                "brain.claude_agent.asyncio.run_coroutine_threadsafe",
                side_effect=execute_control,
            ) as schedule_interrupt:
                result = claude_agent._interrupt_task(task_id)
            self.assertIn("interrupt request bhej di", result)
            self.assertTrue(claude_agent._ACTIVE_TASKS[task_id]["stopping"])
            schedule_interrupt.assert_called_once()
            self.assertIn(
                "valid task ID", claude_agent._interrupt_task("not-a-task")
            )
            with patch(
                "brain.claude_agent.asyncio.run_coroutine_threadsafe",
                side_effect=execute_control,
            ):
                context = claude_agent._task_context(task_id)
            self.assertIn("Tokens: 300/1,200", context)
            self.assertIn("Used: 25.0%", context)
            self.assertIn("Model: test-model", context)
        finally:
            claude_agent._ACTIVE_TASKS.pop(task_id, None)

    def test_active_task_model_can_change_without_changing_permissions(self):
        task_id = "fedcba987654"
        client = types.SimpleNamespace(set_model=AsyncMock())
        claude_agent._ACTIVE_TASKS[task_id] = {
            "client": client,
            "loop": object(),
            "stopping": False,
        }
        try:
            def execute_control(coroutine, _loop):
                asyncio.run(coroutine)
                completed = Future()
                completed.set_result(None)
                return completed

            with patch(
                "brain.claude_agent.asyncio.run_coroutine_threadsafe",
                side_effect=execute_control,
            ):
                result = claude_agent._set_task_model(
                    f"{task_id} | claude-sonnet-5"
                )
                self.assertIn("claude-sonnet-5", result)
                self.assertIn(
                    "Valid model name", claude_agent._set_task_model(
                        f"{task_id} | invalid model"
                    )
                )
            client.set_model.assert_awaited_once_with("claude-sonnet-5")
        finally:
            claude_agent._ACTIVE_TASKS.pop(task_id, None)

    def test_agent_reports_sdk_errors_denials_usage_and_rate_limits(self):
        sdk = types.ModuleType("claude_agent_sdk")
        sdk.AgentDefinition = lambda **kwargs: kwargs
        sdk.ClaudeAgentOptions = object
        sdk.HookMatcher = object
        sdk.ClaudeSDKClient = object
        outcome = {
            "is_error": True,
            "terminal_reason": "rate_limit",
            "permission_denials": [{"tool_name": "Read"}],
            "errors": ["credential test-secret must be redacted"],
            "model_usage": {
                "model": {"inputTokens": 10, "outputTokens": 4}
            },
            "rate_limit": {"status": "rejected", "utilization": 105.0},
        }
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch.dict(
                os.environ, {"ANTHROPIC_API_KEY": "test-secret"}, clear=False
            ),
            patch("brain.claude_agent._build_sdk_options", return_value=object()),
            patch(
                "brain.claude_agent._query_sdk",
                new=AsyncMock(
                    return_value=("Request failed", "session-id", None, 2, outcome)
                ),
            ),
        ):
            result = claude_agent._run_agent("Inspect this")

        self.assertIn("status: error (rate_limit)", result)
        self.assertIn("permission denials: 1", result)
        self.assertIn("tokens: 10 in / 4 out", result)
        self.assertIn("rate limit: rejected, 105% utilization", result)
        self.assertIn("credential [redacted] must be redacted", result)
        self.assertNotIn("test-secret", result)

    def test_curated_plugin_contains_only_expected_skill_files(self):
        plugin_root = (
            claude_agent._PROJECT_ROOT / "brain" / "claude_agent_plugin"
        )
        skill_files = sorted(
            path.relative_to(plugin_root).as_posix()
            for path in plugin_root.rglob("SKILL.md")
        )
        self.assertEqual(
            skill_files,
            [
                "skills/code-review/SKILL.md",
                "skills/implementation-plan/SKILL.md",
                "skills/research/SKILL.md",
            ],
        )
        self.assertFalse((plugin_root / "hooks").exists())
        self.assertFalse((plugin_root / ".mcp.json").exists())

    @unittest.skipUnless(
        importlib.util.find_spec("claude_agent_sdk"),
        "optional Claude Agent SDK is not installed",
    )
    def test_installed_sdk_accepts_runtime_options_and_mcp_bridge(self):
        from claude_agent_sdk import (
            AgentDefinition,
            ClaudeAgentOptions,
            HookMatcher,
        )

        options = claude_agent._build_sdk_options(
            ClaudeAgentOptions, HookMatcher, AgentDefinition=AgentDefinition
        )
        self.assertEqual(options.max_turns, claude_agent._MAX_TURNS)
        self.assertEqual(options.max_budget_usd, claude_agent._MAX_BUDGET_USD)
        self.assertEqual(options.setting_sources, [])
        self.assertIn("oktimas", options.mcp_servers)
        self.assertIn("project-researcher", options.agents)
        self.assertIn("Skill", options.tools)
        self.assertEqual(
            options.skills,
            [
                "oktimas-workflows:research",
                "oktimas-workflows:code-review",
                "oktimas-workflows:implementation-plan",
            ],
        )
        self.assertEqual(len(options.plugins), 1)

    def test_diagnostics_reports_context_and_mcp_health(self):
        sdk = types.ModuleType("claude_agent_sdk")
        sdk.AgentDefinition = object
        sdk.ClaudeAgentOptions = object
        sdk.ClaudeSDKClient = object
        sdk.HookMatcher = object
        context = {
            "totalTokens": 500,
            "maxTokens": 1000,
            "percentage": 50.0,
            "model": "test-model",
        }
        status = {
            "mcpServers": [{"name": "oktimas", "status": "connected"}]
        }
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch("brain.claude_agent._build_sdk_options", return_value=object()),
            patch(
                "brain.claude_agent._client_diagnostics",
                new=AsyncMock(return_value=(context, status)),
            ),
        ):
            result = claude_agent.claude_agent_command("diagnostics")

        self.assertIn("Context: 500/1,000 tokens", result)
        self.assertIn("Context used: 50.0%", result)
        self.assertIn("Model: test-model", result)
        self.assertIn("MCP oktimas: connected", result)

    def test_client_diagnostics_always_disconnects(self):
        calls = []

        class FakeClient:
            def __init__(self, options):
                calls.append(("init", options))

            async def connect(self):
                calls.append(("connect",))

            async def get_context_usage(self):
                return {"percentage": 10.0}

            async def get_mcp_status(self):
                return {"mcpServers": []}

            async def disconnect(self):
                calls.append(("disconnect",))

        context, status = asyncio.run(
            claude_agent._client_diagnostics(object(), FakeClient)
        )
        self.assertEqual(context["percentage"], 10.0)
        self.assertEqual(status["mcpServers"], [])
        self.assertEqual(
            [event[0] for event in calls],
            ["init", "connect", "disconnect"],
        )

    def test_mcp_reconnect_only_retries_failed_server_and_disconnects(self):
        calls = []

        class FakeClient:
            def __init__(self, options):
                calls.append(("init", options))
                self.status_calls = 0

            async def connect(self):
                calls.append(("connect",))

            async def get_mcp_status(self):
                self.status_calls += 1
                state = "failed" if self.status_calls == 1 else "connected"
                return {"mcpServers": [{"name": "oktimas", "status": state}]}

            async def reconnect_mcp_server(self, server_name):
                calls.append(("reconnect", server_name))

            async def disconnect(self):
                calls.append(("disconnect",))

        result = asyncio.run(
            claude_agent._reconnect_mcp_server(object(), FakeClient, "oktimas")
        )
        self.assertEqual(result, "MCP server oktimas: connected")
        self.assertIn(("reconnect", "oktimas"), calls)
        self.assertEqual(calls[-1], ("disconnect",))

    def test_status_does_not_reveal_configured_key(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "never-print-this"}, clear=False):
            status = claude_agent.claude_agent_command("status")
        self.assertIn("API key configured: yes", status)
        self.assertNotIn("never-print-this", status)

    def test_session_management_commands_use_sdk_helpers(self):
        sdk = types.ModuleType("claude_agent_sdk")
        calls = []
        session_id = "8e716635-3c89-482b-837f-9f99c141d96c"
        message_id = "e128d6ed-e38b-4a3b-9df6-c9e633629ac3"
        sdk.get_session_info = lambda *args, **kwargs: types.SimpleNamespace(
            session_id=session_id,
            custom_title="Review",
            summary="Summary",
            tag="work",
            git_branch="main",
            created_at=1,
            last_modified=2,
            first_prompt="Inspect the project",
        )
        sdk.get_session_messages = lambda *args, **kwargs: [
            types.SimpleNamespace(
                type="user",
                uuid=message_id,
                message={"content": "Inspect this"},
            )
        ]
        sdk.list_subagents = lambda *args, **kwargs: ["reviewer-1"]
        sdk.get_subagent_messages = lambda *args, **kwargs: [
            types.SimpleNamespace(type="assistant", message="Review complete")
        ]

        def record(name, result=None):
            def helper(*args, **kwargs):
                calls.append((name, args, kwargs))
                return result
            return helper

        sdk.rename_session = record("rename")
        sdk.tag_session = record("tag")
        sdk.delete_session = record("delete")
        sdk.fork_session = record(
            "fork", types.SimpleNamespace(session_id="forked-session-id")
        )

        with patch.dict(sys.modules, {"claude_agent_sdk": sdk}):
            self.assertIn("Title: Review", claude_agent._session_command(
                f"info {session_id}"
            ))
            self.assertIn(f"user [{message_id}]: Inspect this", claude_agent._session_command(
                f"messages {session_id} | 3"
            ))
            self.assertIn(message_id, claude_agent._session_command(
                f"messages {session_id} | 3 | 20"
            ))
            self.assertIn("reviewer-1", claude_agent._session_command(
                f"subagents {session_id}"
            ))
            self.assertIn("Review complete", claude_agent._session_command(
                f"subagent-messages {session_id} | reviewer-1"
            ))
            self.assertIn("title update", claude_agent._session_command(
                f"rename {session_id} | New title"
            ))
            self.assertIn("tag update", claude_agent._session_command(
                f"tag {session_id} | work"
            ))
            self.assertIn("tag update", claude_agent._session_command(
                f"untag {session_id}"
            ))
            self.assertIn("forked-session-id", claude_agent._session_command(
                f"fork {session_id}"
            ))
            self.assertIn("forked-session-id", claude_agent._session_command(
                f"fork {session_id} | {message_id} | Before changes"
            ))
            self.assertIn("delete ho gaya", claude_agent._session_command(
                f"delete {session_id}"
            ))

        self.assertEqual(
            [call[0] for call in calls],
            ["rename", "tag", "tag", "fork", "fork", "delete"],
        )
        self.assertEqual(
            calls[-2][2]["up_to_message_id"],
            message_id,
        )
        self.assertEqual(calls[-2][2]["title"], "Before changes")


class SQLiteSessionStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.store = SQLiteSessionStore(
            Path(self.temp_dir.name) / "claude-sessions.sqlite3"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_append_load_preserves_order_and_deduplicates_uuid_entries(self):
        key = {"project_key": "project-a", "session_id": "session-a"}
        first = {"uuid": "entry-1", "type": "user", "message": "hello"}
        second = {"type": "title", "title": "A title"}

        async def exercise():
            await self.store.append(key, [first, second])
            await self.store.append(key, [first, {"uuid": "entry-2", "type": "assistant"}])
            return await self.store.load(key)

        self.assertEqual(
            asyncio.run(exercise()),
            [first, second, {"uuid": "entry-2", "type": "assistant"}],
        )
        self.assertIsNone(asyncio.run(self.store.load({
            "project_key": "project-a", "session_id": "missing"
        })))

    def test_sessions_are_project_scoped_and_subpaths_are_independent(self):
        main = {"project_key": "project-a", "session_id": "session-a"}
        subagent = dict(main, subpath="subagents/reviewer")

        async def exercise():
            await self.store.append(main, [{"uuid": "main", "type": "user"}])
            await self.store.append(subagent, [{"uuid": "sub", "type": "assistant"}])
            await self.store.append(
                {"project_key": "project-b", "session_id": "session-a"},
                [{"uuid": "other-project", "type": "user"}],
            )
            return (
                await self.store.load(main),
                await self.store.load(subagent),
                await self.store.list_sessions("project-a"),
                await self.store.list_subkeys(main),
            )

        main_entries, sub_entries, sessions, subkeys = asyncio.run(exercise())
        self.assertEqual(main_entries, [{"uuid": "main", "type": "user"}])
        self.assertEqual(sub_entries, [{"uuid": "sub", "type": "assistant"}])
        self.assertEqual([item["session_id"] for item in sessions], ["session-a"])
        self.assertEqual(subkeys, ["subagents/reviewer"])

    def test_delete_main_cascades_but_subpath_delete_is_targeted(self):
        main = {"project_key": "project-a", "session_id": "session-a"}
        sub_a = dict(main, subpath="subagents/a")
        sub_b = dict(main, subpath="subagents/b")

        async def exercise():
            await self.store.append(main, [{"uuid": "main", "type": "user"}])
            await self.store.append(sub_a, [{"uuid": "a", "type": "assistant"}])
            await self.store.append(sub_b, [{"uuid": "b", "type": "assistant"}])
            await self.store.delete(sub_a)
            remaining = (
                await self.store.load(main),
                await self.store.load(sub_a),
                await self.store.load(sub_b),
            )
            await self.store.delete(main)
            return remaining, await self.store.load(sub_b)

        remaining, after_cascade = asyncio.run(exercise())
        self.assertEqual(remaining[0], [{"uuid": "main", "type": "user"}])
        self.assertIsNone(remaining[1])
        self.assertEqual(remaining[2], [{"uuid": "b", "type": "assistant"}])
        self.assertIsNone(after_cascade)

    def test_rejects_malformed_keys_entries_and_non_json_values(self):
        async def exercise():
            with self.assertRaises(ValueError):
                await self.store.load({"project_key": "", "session_id": "s"})
            with self.assertRaises(ValueError):
                await self.store.append(
                    {"project_key": "p", "session_id": "s"}, ["not a mapping"]
                )
            with self.assertRaises(ValueError):
                await self.store.append(
                    {"project_key": "p", "session_id": "s"},
                    [{"value": float("nan")}],
                )

        asyncio.run(exercise())

    def test_official_sdk_store_helpers_can_manage_mirrored_transcripts(self):
        import claude_agent_sdk

        with TemporaryDirectory() as temp_dir:
            directory = str(Path(temp_dir) / "project")
            project_key = claude_agent_sdk.project_key_for_directory(directory)
            session_id = "8e716635-3c89-482b-837f-9f99c141d96c"
            user_id = "e128d6ed-e38b-4a3b-9df6-c9e633629ac3"
            assistant_id = "d228d6ed-e38b-4a3b-9df6-c9e633629ac3"
            key = {"project_key": project_key, "session_id": session_id}
            store = SQLiteSessionStore(
                Path(temp_dir) / "claude-sessions.sqlite3"
            )

            async def exercise():
                await store.append(key, [
                    {
                        "type": "user",
                        "uuid": user_id,
                        "message": {"role": "user", "content": "Hello"},
                    },
                    {
                        "type": "assistant",
                        "uuid": assistant_id,
                        "parentUuid": user_id,
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "Hi"}],
                        },
                    },
                ])
                await store.append(
                    dict(key, subpath="subagents/agent-reviewer"),
                    [{
                        "type": "assistant",
                        "uuid": "f228d6ed-e38b-4a3b-9df6-c9e633629ac3",
                        "message": {
                            "role": "assistant",
                            "content": [{
                                "type": "text",
                                "text": "Reviewed",
                            }],
                        },
                    }],
                )
                sessions = await claude_agent_sdk.list_sessions_from_store(
                    store, directory=directory
                )
                messages = await claude_agent_sdk.get_session_messages_from_store(
                    store, session_id, directory=directory
                )
                await claude_agent_sdk.rename_session_via_store(
                    store, session_id, "Review", directory=directory
                )
                await claude_agent_sdk.tag_session_via_store(
                    store, session_id, "work", directory=directory
                )
                info = await claude_agent_sdk.get_session_info_from_store(
                    store, session_id, directory=directory
                )
                agents = await claude_agent_sdk.list_subagents_from_store(
                    store, session_id, directory=directory
                )
                agent_messages = (
                    await claude_agent_sdk.get_subagent_messages_from_store(
                        store,
                        session_id,
                        "reviewer",
                        directory=directory,
                    )
                )
                fork = await claude_agent_sdk.fork_session_via_store(
                    store,
                    session_id,
                    directory=directory,
                    title="Fork",
                )
                await claude_agent_sdk.delete_session_via_store(
                    store, session_id, directory=directory
                )
                return (
                    sessions,
                    messages,
                    info,
                    agents,
                    agent_messages,
                    fork,
                    await store.load(key),
                )

            sessions, messages, info, agents, agent_messages, fork, deleted = (
                asyncio.run(exercise())
            )

        self.assertEqual(len(sessions), 1)
        self.assertEqual(len(messages), 2)
        self.assertEqual(info.custom_title, "Review")
        self.assertEqual(info.tag, "work")
        self.assertEqual(agents, ["reviewer"])
        self.assertEqual(len(agent_messages), 1)
        self.assertTrue(fork.session_id)
        self.assertIsNone(deleted)

    def test_sdk_options_include_store_only_when_explicitly_enabled(self):
        captured = {}

        def make_options(**kwargs):
            captured.update(kwargs)
            return types.SimpleNamespace(**kwargs)

        with TemporaryDirectory() as temp_dir, patch.object(
            claude_agent, "_SESSION_STORE_PATH", Path(temp_dir) / "sessions.sqlite3"
        ):
            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("OKTIMAS_CLAUDE_SESSION_STORE", None)
                claude_agent._build_sdk_options(make_options, lambda **kwargs: kwargs)
                self.assertNotIn("session_store", captured)
            with patch.dict(
                os.environ, {"OKTIMAS_CLAUDE_SESSION_STORE": "1"}, clear=False
            ):
                options = claude_agent._build_sdk_options(
                    make_options, lambda **kwargs: kwargs
                )

        self.assertIsInstance(options.session_store, SQLiteSessionStore)


class Wave2FeaturesTests(unittest.TestCase):
    """Claude Agent SDK feature — Wave 2 features (session import, mcp toggle,
    permission mode, stop-task, server info, TodoWrite tracking)."""

    def test_permission_mode_safety(self):
        r = claude_agent.claude_agent_command("permission")
        self.assertIn("grant chahiye", r)  # locked hai, lock message deta hai
        r = claude_agent.claude_agent_command("permission bypassPermissions")
        self.assertIn("trust bypass_permissions approve=yes", r)  # gate instructions
        r = claude_agent.claude_agent_command("permission acceptEdits")
        self.assertIn("trust accept_edits approve=yes", r)
        self.assertIn("Sirf",
                      claude_agent.claude_agent_command("permission bogus-mode"))
        self.assertIn("Permission mode", claude_agent.claude_agent_command("permission status"))

    def test_stop_task_validates_id_and_reports_missing(self):
        self.assertIn("Format", claude_agent.claude_agent_command("stop-task xyz"))
        self.assertIn("nahi mila",
                      claude_agent.claude_agent_command("stop-task deadbeef1234"))

    def test_session_import_requires_uuid_and_store(self):
        result = claude_agent.claude_agent_command("session import not-a-uuid")
        self.assertIn("Format", result)
        # store disabled -> friendly error
        with patch.dict(os.environ, {"OKTIMAS_CLAUDE_SESSION_STORE": ""}, clear=False):
            result = claude_agent.claude_agent_command(
                "session import 8e716635-3c89-482b-837f-9f99c141d96c")
            self.assertIn("store disabled", result)

    def test_session_import_invokes_sdk_with_args(self):
        calls = []
        sdk = types.ModuleType("claude_agent_sdk")

        def fake_import(session_id, store, directory=None,
                        include_subagents=True, batch_size=500):
            calls.append((session_id, directory, include_subagents, batch_size))

        sdk.import_session_to_store = fake_import
        with (
            patch.dict(sys.modules, {"claude_agent_sdk": sdk}),
            patch.dict(os.environ, {"OKTIMAS_CLAUDE_SESSION_STORE": "1"}, clear=False),
            patch.object(claude_agent, "SQLiteSessionStore",
                         lambda path: object()),
            patch.object(claude_agent, "_SESSION_STORE_PATH",
                         Path("temp-store.sqlite3")),
        ):
            result = claude_agent.claude_agent_command(
                "session import 8e716635-3c89-482b-837f-9f99c141d96c | no | 250")
        self.assertIn("import ho gaya", result)
        self.assertEqual(calls[0][2], False)   # include_subagents
        self.assertEqual(calls[0][3], 250)     # batch_size

    def test_todowrite_tracking_streams_and_collects(self):
        todo_block = types.SimpleNamespace(
            name="TodoWrite",
            input={"todos": [
                {"content": "Read repo", "status": "completed", "activeForm": "Reading"},
                {"content": "Write tests", "status": "in_progress",
                 "activeForm": "Writing tests"},
                {"content": "Ship", "status": "pending", "activeForm": "Shipping"},
            ]},
        )

        class FakeClient:
            def __init__(self, options):
                pass

            async def connect(self):
                pass

            async def query(self, prompt):
                pass

            async def receive_response(self):
                yield types.SimpleNamespace(content=[todo_block], session_id="s-1")
                yield types.SimpleNamespace(
                    result="Done", is_error=False, session_id="s-1",
                    permission_denials=[], errors=[],
                )

            async def disconnect(self):
                pass

        chunks = []
        answer, session_id, cost, turns, outcome = asyncio.run(
            claude_agent._query_sdk(
                "Plan", object(), FakeClient, "feedface1234",
                on_chunk=chunks.append,
            )
        )
        joined = "".join(chunks)
        self.assertIn("Todos: 1/3 done", joined)
        self.assertIn("Writing tests", joined)
        self.assertEqual(len(outcome["todos"]), 3)
        self.assertEqual(outcome["todos"][0]["status"], "completed")

    def test_help_lists_new_commands(self):
        help_text = claude_agent.claude_agent_command("help")
        for token in ("session import", "stop-task", "permission", "server info",
                      "mcp toggle"):
            self.assertIn(token, help_text)

    def test_status_lists_new_capabilities(self):
        status = claude_agent.claude_agent_command("status")
        self.assertIn("import", status)
        self.assertIn("TodoWrite", status)


if __name__ == "__main__":
    unittest.main()


class Wave4TrustedFeaturesTests(unittest.TestCase):
    """Wave 4 — pehle 'rejected' 5 SDK capabilities ab approval-gated ON.

    Har feature tool hai, lekin Hassan ke explicit `trust ... approve=yes`
    ke baghair locked rehta hai. Ye tests gate ka poora lifecycle check karte hain.
    """

    def setUp(self):
        import tempfile
        self._tmp = tempfile.TemporaryDirectory()
        self._patcher = patch.object(
            claude_agent, "_APPROVAL_FILE",
            Path(self._tmp.name) / "approvals.json",
        )
        self._patcher.start()

    def tearDown(self):
        self._patcher.stop()
        self._tmp.cleanup()

    def test_all_features_start_locked(self):
        r = claude_agent.claude_agent_command("trust")
        self.assertIn("koi grant nahi", r)
        self.assertFalse(claude_agent._grant_for("accept_edits"))

    def test_grant_and_revoke_lifecycle(self):
        r = claude_agent.claude_agent_command("trust sandbox approve=yes")
        self.assertIn("TRUSTED", r)
        self.assertTrue(claude_agent._grant_for("sandbox"))
        # status shows granted
        r = claude_agent.claude_agent_command("trust sandbox")
        self.assertIn("GRANTED", r)
        # revoke
        r = claude_agent.claude_agent_command("trust sandbox revoke=yes")
        self.assertIn("Revoked", r)
        self.assertFalse(claude_agent._grant_for("sandbox"))

    def test_unknown_feature_rejected(self):
        r = claude_agent.claude_agent_command("trust bogus_tool approve=yes")
        self.assertIn("Known features", r)
        self.assertFalse(claude_agent._grant_for("bogus_tool"))

    def test_grant_persists_to_disk(self):
        claude_agent.claude_agent_command("trust can_use_tool approve=yes")
        state = claude_agent._approval_state()
        self.assertEqual(state.get("can_use_tool"), "approved")

    def test_build_options_without_grants_keeps_read_only(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
        options = claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)
        self.assertIn("Bash", options.disallowed_tools)
        self.assertNotIn("Write", options.allowed_tools)
        self.assertEqual(options.permission_mode, "default")

    def test_build_options_with_accept_edits_grant_unlocks_writes(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
        claude_agent.claude_agent_command("trust accept_edits approve=yes")
        options = claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)
        self.assertIn("Write", options.allowed_tools)
        self.assertIn("Edit", options.allowed_tools)
        # Bash abhi bhi blocked — edits grant sirf file tools deta hai
        self.assertIn("Bash", options.disallowed_tools)

    def test_build_options_with_bypass_grant_switches_mode(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
        claude_agent.claude_agent_command("trust bypass_permissions approve=yes")
        options = claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)
        self.assertEqual(options.permission_mode, "bypassPermissions")

    def test_permission_command_respects_grant(self):
        # locked: gate instructions deta hai
        r = claude_agent.claude_agent_command("permission bypassPermissions")
        self.assertIn("trust bypass_permissions approve=yes", r)
        # grant ke baad: confirmed
        claude_agent.claude_agent_command("trust bypass_permissions approve=yes")
        r = claude_agent.claude_agent_command("permission bypassPermissions")
        self.assertIn("trusted grant active", r)

    def test_custom_exec_requires_valid_path(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
        claude_agent.claude_agent_command("trust custom_exec approve=yes")
        with patch.dict(os.environ, {"OKTIMAS_CLAUDE_EXEC": "Z:/nahi-hai/fake.exe"},
                        clear=False):
            options = claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)
            # invalid path -> option inject nahi hua
            self.assertFalse(
                getattr(options, "path_to_claude_code_executable", None)
                or (options.get("path_to_claude_code_executable") if isinstance(options, dict) else None)
            )

    def test_remote_plugins_env_paths(self):
        from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
        claude_agent.claude_agent_command("trust remote_plugins approve=yes")
        with TemporaryDirectory() as td:
            plugin_dir = Path(td) / "my-plugin"
            plugin_dir.mkdir()
            with patch.dict(os.environ,
                            {"OKTIMAS_CLAUDE_REMOTE_PLUGINS": str(plugin_dir)},
                            clear=False):
                options = claude_agent._build_sdk_options(ClaudeAgentOptions, HookMatcher)
                paths = [p["path"] for p in options.plugins]
                self.assertIn(str(plugin_dir), paths)

    def test_help_lists_trust_command(self):
        help_text = claude_agent.claude_agent_command("help")
        self.assertIn("trust", help_text)
        self.assertIn("Trusted", help_text)
