# -*- coding: utf-8 -*-
"""Tests for the native FastAPI-MCP-LangGraph integration.

Covers the vendored template (MIT), template validation, native MCP server
tools, LangGraph agent tool loop + SQLite checkpoints, the FastAPI service
endpoints (incl. SSE), scaffold safety/approval gates and registry wiring.
"""
import json
import os
import shutil
import sys
import unittest
import uuid
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import fastapi_mcp_langgraph_integration as fml


class TemplateTests(unittest.TestCase):
    def test_template_vendored_with_mit_license(self):
        base = fml.template_dir()
        lic = (base / "LICENSE").read_text(encoding="utf-8", errors="replace")
        self.assertIn("MIT License", lic)
        self.assertTrue(fml.is_available())
        result = fml.validate_template()
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["syntax_errors"], [])
        self.assertGreaterEqual(result["python_files"], 14)
        self.assertGreaterEqual(result["total_files"], 40)
        self.assertTrue((base / "backend" / "api" / "core" / "agent" / "orchestration.py").is_file())
        self.assertTrue((base / "compose.yaml").is_file())

    def test_info_and_routes(self):
        info = fml.fml_run("info")
        self.assertTrue(info["ok"])
        self.assertEqual(info["upstream"],
                         "https://github.com/NicholasGoh/fastapi-mcp-langgraph-template")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("/v1/llms", info["routes"])
        self.assertIn("/v1/chat/agent", info["routes"])
        self.assertIn("/v1/checkpoints", info["routes"])
        routes = fml.fml_run("routes")["routes"]
        paths = {r["path"] for r in routes}
        self.assertIn("/v1/mcps/local/call", paths)


class McpNativeServerTests(unittest.TestCase):
    def test_mcp_tools_and_call(self):
        tools = fml.mcp_tools_list()
        names = [t["name"] for t in tools]
        self.assertEqual(names, ["add"])
        schema = tools[0]["input_schema"]
        self.assertIn("a", schema.get("properties", {}))
        self.assertIn("b", schema.get("properties", {}))
        res = fml.mcp_call_tool("add", {"a": 2, "b": 3})
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["text"], "5")
        bad = fml.mcp_call_tool("divide", {"a": 1, "b": 2})
        self.assertFalse(bad["ok"])
        self.assertIn("unknown MCP tool", bad["error"])

    def test_llm_list_reads_health_ledger_without_keys(self):
        res = fml.fml_run("llm_list")
        self.assertTrue(res["ok"])
        self.assertEqual(res["default"], "oktimas-universal-llm")
        ids = [m["id"] for m in res["models"]]
        self.assertIn("oktimas-universal-llm", ids)
        blob = json.dumps(res)
        for secret_word in ("api_key", "sk-", "Bearer"):
            self.assertNotIn(secret_word, blob)


class LangGraphChatTests(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.join(ROOT, "data", "_fml_test_" + uuid.uuid4().hex[:8])
        os.makedirs(self.dir, exist_ok=True)
        self.db = os.path.join(self.dir, "checkpoints.sqlite3")
        self.env = mock.patch.dict(os.environ, {"OKTIMAS_FML_DB": self.db})
        self.env.start()
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        self.env.stop()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_offline_agent_tool_loop_and_persistence(self):
        res = fml.run_chat("please add 2 and 3", thread_id="unit1")
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["answer"], "Result: 5")
        self.assertEqual(res["tool_calls"], [{"name": "add", "args": {"a": 2, "b": 3}}])
        self.assertGreaterEqual(res["message_count"], 4)

        second = fml.run_chat("hello there", thread_id="unit1")
        self.assertIn("hello there", second["answer"])
        self.assertGreater(second["message_count"], res["message_count"])

        cps = fml.list_checkpoints()
        self.assertTrue(cps["ok"])
        self.assertIn("unit1", cps["threads"])
        self.assertGreaterEqual(cps["checkpoints"], 1)

        blocked = fml.clear_checkpoints(approved=False)
        self.assertFalse(blocked["ok"])
        cleared = fml.clear_checkpoints(approved=True)
        self.assertTrue(cleared["ok"], cleared)
        self.assertEqual(fml.list_checkpoints()["count"], 0)

    def test_custom_llm_injection(self):
        from langchain_core.messages import AIMessage

        def custom_llm(messages):
            return AIMessage(content="custom reply for: %s" % messages[-1].content)

        res = fml.run_chat("hi", thread_id="custom1", llm=custom_llm)
        self.assertEqual(res["answer"], "custom reply for: hi")
        self.assertEqual(res["llm"], "custom_llm")

    def test_errors_are_honest(self):
        self.assertFalse(fml.fml_run("chat", query="")["ok"])
        self.assertFalse(fml.fml_run("unknown_op")["ok"])


class FastApiServiceTests(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.join(ROOT, "data", "_fml_api_" + uuid.uuid4().hex[:8])
        os.makedirs(self.dir, exist_ok=True)
        self.db = os.path.join(self.dir, "api.sqlite3")
        self.env = mock.patch.dict(os.environ, {"OKTIMAS_FML_DB": self.db})
        self.env.start()
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        self.env.stop()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_service_endpoints_end_to_end(self):
        from fastapi.testclient import TestClient

        client = TestClient(fml.create_app())
        self.assertEqual(client.get("/health").json(), {"status": "ok"})
        root = client.get("/").json()
        self.assertTrue(root["ok"])

        llms = client.get("/v1/llms")
        self.assertEqual(llms.status_code, 200)
        self.assertEqual(llms.json()["default"], "oktimas-universal-llm")

        mcps = client.get("/v1/mcps").json()
        self.assertTrue(mcps["ok"])
        self.assertEqual(mcps["servers"][0]["name"], "oktimas-local")
        self.assertIn("add", mcps["servers"][0]["tools"])

        tools = client.get("/v1/mcps/local/tools").json()
        self.assertEqual([t["name"] for t in tools["tools"]], ["add"])

        called = client.post("/v1/mcps/local/call",
                             json={"tool_name": "add", "arguments": {"a": 5, "b": 7}})
        self.assertEqual(called.status_code, 200)
        self.assertEqual(called.json()["text"], "12")

        chat = client.post("/v1/chat/agent",
                           json={"query": "what is 4 + 6", "thread_id": "api1"})
        self.assertEqual(chat.status_code, 200)
        body = chat.json()
        self.assertEqual(body["answer"], "Result: 10")
        self.assertEqual(body["tool_calls"][0]["name"], "add")

        cps = client.get("/v1/checkpoints").json()
        self.assertIn("api1", cps["threads"])

        self.assertEqual(client.delete("/v1/checkpoints").status_code, 400)
        deleted = client.delete("/v1/checkpoints", params={"confirm": "true"})
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.json()["ok"])

    def test_sse_stream_endpoint(self):
        from fastapi.testclient import TestClient

        client = TestClient(fml.create_app())
        res = client.get("/v1/chat/agent/stream",
                         params={"query": "sum 1 and 2", "thread_id": "sse1"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/event-stream", res.headers.get("content-type", ""))
        lines = [ln for ln in res.text.splitlines() if ln.startswith("data: ")]
        self.assertGreaterEqual(len(lines), 2)
        payloads = [json.loads(ln[6:]) for ln in lines]
        self.assertTrue(any(p.get("done") for p in payloads))
        blob = json.dumps(payloads)
        self.assertIn("add", blob)


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.join(ROOT, "data", "_fml_scaffold_" + uuid.uuid4().hex[:8])
        os.makedirs(self.dir, exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(self.dir, ignore_errors=True))

    def test_scaffold_gate_and_safety(self):
        target = os.path.join(self.dir, "proj")
        blocked = fml.scaffold(target, approved=False)
        self.assertFalse(blocked["ok"])
        self.assertIn("approved=true", blocked["error"])
        self.assertFalse(os.path.exists(target))

        unsafe = fml.scaffold("../outside", approved=True)
        self.assertFalse(unsafe["ok"])
        self.assertIn("unsafe target", unsafe["error"])

        ok = fml.scaffold(target, approved=True)
        self.assertTrue(ok["ok"], ok)
        self.assertGreaterEqual(ok["files_copied"], 40)
        self.assertTrue(os.path.isfile(os.path.join(target, "backend", "api", "main.py")))
        self.assertTrue(os.path.isfile(os.path.join(target, "compose.yaml")))
        self.assertTrue(os.path.isfile(os.path.join(target, "LICENSE")))
        self.assertTrue(os.path.isfile(os.path.join(target, ".oktimas_scaffold.json")))

        non_empty = fml.scaffold(target, approved=True)
        self.assertFalse(non_empty["ok"])
        self.assertIn("not empty", non_empty["error"])
        forced = fml.scaffold(target, force=True, approved=True)
        self.assertTrue(forced["ok"], forced)


class RegistryTests(unittest.TestCase):
    def test_tool_registered_and_callable(self):
        from brain import tool_registry as tr

        self.assertIn("fastapi_mcp_langgraph", tr.TOOLS)
        spec = tr.TOOLS["fastapi_mcp_langgraph"]
        for param in ("op", "target", "query", "thread_id", "approved"):
            self.assertIn(param, spec["params"])
        raw = tr.run_tool("fastapi_mcp_langgraph", op="info")
        if not isinstance(raw, str):
            raw = json.dumps(raw)
        parsed = json.loads(raw)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
