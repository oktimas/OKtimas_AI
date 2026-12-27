"""Model Hub agent-framework tests: AIOS kernel, ROMA, AgentLite, deepagents."""
import unittest

from brain.model_hub.agents import (AgentOS, agentlite, aios_kernel, roma,
                                    tool_agentlite, tool_aios, tool_deepagents,
                                    tool_roma)
from brain.model_hub.agents.deepagents_native import (PlanDelegateAgent,
                                                      VirtualFS, upstream_info)


class AIOSKernelTests(unittest.TestCase):
    def setUp(self):
        self.os = AgentOS()
        self.os.tools.register("echo", lambda text="", **_: {"ok": True, "text": text})
        self.os.tools.register("sum", lambda a=0, b=0, **_: {"ok": True,
                                                            "sum": float(a) + float(b)})

    def test_memory_add_search_delete(self):
        self.assertTrue(self.os.memory.add("note", "Lahore weather is hot")["ok"])
        results = self.os.memory.search("weather")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["key"], "note")
        self.assertTrue(self.os.memory.delete("note"))
        self.assertIsNone(self.os.memory.get("note"))

    def test_memory_requires_key(self):
        with self.assertRaises(ValueError):
            self.os.memory.add("", "x")

    def test_tool_manager_call_and_audit(self):
        result = self.os.tools.call("sum", a=2, b=3)
        self.assertEqual(result["sum"], 5.0)
        self.assertEqual(self.os.tools.audit[-1]["status"], "ok")
        with self.assertRaises(KeyError):
            self.os.tools.call("missing")

    def test_scheduler_dependencies(self):
        first = self.os.scheduler.submit(aios_kernel.KernelTask(
            name="first", action="tool",
            payload={"tool": "echo", "args": {"text": "one"}}))
        second = self.os.scheduler.submit(aios_kernel.KernelTask(
            name="second", action="tool",
            payload={"tool": "echo", "args": {"text": "two"}},
            depends_on=[first["task"]["task_id"]]))
        self.assertEqual(len(self.os.scheduler.ready()), 1)
        outcome = self.os.scheduler.run_all()
        self.assertEqual(outcome["count"], 2)
        self.assertTrue(all(r["task"]["status"] == "done" for r in outcome["runs"]))

    def test_scheduler_priority(self):
        low = self.os.scheduler.submit(aios_kernel.KernelTask(
            name="low", action="noop", priority=1))
        high = self.os.scheduler.submit(aios_kernel.KernelTask(
            name="high", action="noop", priority=9))
        ready = self.os.scheduler.ready()
        self.assertEqual(ready[0].task_id, high["task"]["task_id"])

    def test_scheduler_failure_is_recorded(self):
        self.os.scheduler.submit(aios_kernel.KernelTask(
            name="bad", action="tool", payload={"tool": "missing"}))
        outcome = self.os.scheduler.run_all()
        self.assertEqual(outcome["runs"][0]["task"]["status"], "failed")
        self.assertIn("unknown tool", outcome["runs"][0]["task"]["error"])

    def test_context_trimming(self):
        messages = [{"role": "system", "content": "rules"},
                    {"role": "user", "content": "x" * 2000},
                    {"role": "assistant", "content": "y" * 2000},
                    {"role": "user", "content": "latest"}]
        result = self.os.context.set("agent", messages, max_chars=1200)
        self.assertTrue(result["ok"])
        kept = self.os.context.get("agent")
        self.assertLessEqual(len(kept), len(messages))
        self.assertEqual(kept[0]["role"], "system")
        self.assertEqual(kept[-1]["content"], "latest")

    def test_syscall_status_and_unknown(self):
        status = self.os.syscall("a", "kernel.status")
        self.assertTrue(status["ok"])
        unknown = self.os.syscall("a", "nope")
        self.assertFalse(unknown["ok"])
        self.assertTrue(self.os.audit)


class ROMATests(unittest.TestCase):
    def test_plan_builds_tree(self):
        tree = roma.plan("Inspect the bug; fix the bug; verify the fix",
                         max_depth=1, breadth=3)
        self.assertEqual(tree.kind, "plan")
        self.assertEqual(len(tree.children), 3)

    def test_plan_requires_goal(self):
        with self.assertRaises(ValueError):
            roma.plan("  ")

    def test_run_success(self):
        result = roma.run("Inspect\nFix\nVerify",
                          executor=lambda node: {"ok": True, "step": node.goal},
                          max_depth=1, breadth=3)
        self.assertTrue(result["ok"])
        self.assertTrue(result["executed"])
        self.assertGreaterEqual(result["nodes"], 4)

    def test_run_failure_propagates(self):
        result = roma.run("Inspect\nFix\nVerify",
                          executor=lambda node: {"ok": False, "error": "boom"},
                          max_depth=1, breadth=3)
        self.assertFalse(result["ok"])
        self.assertTrue(result["failed"])

    def test_plan_only_without_executor(self):
        result = roma.run("One\nTwo", max_depth=1)
        self.assertTrue(result["ok"])
        self.assertFalse(result["executed"])

    def test_verifier_can_reject(self):
        result = roma.run("One",
                          executor=lambda node: "text",
                          verifier=lambda node: (False, "not enough"),
                          max_depth=1)
        self.assertFalse(result["ok"])


class AgentLiteTests(unittest.TestCase):
    def test_planner_creates_graph(self):
        graph = agentlite.Planner().plan("Inspect\nExecute\nVerify")
        tasks = graph.topo()
        self.assertEqual(len(tasks), 3)
        self.assertEqual(tasks[0].action, "inspect")
        self.assertEqual(tasks[-1].action, "verify")

    def test_graph_rejects_unknown_dependency(self):
        graph = agentlite.TaskGraph()
        with self.assertRaises(ValueError):
            graph.add(agentlite.GraphTask(name="x", depends_on=["missing"]))

    def test_graph_detects_cycle(self):
        graph = agentlite.TaskGraph()
        first = graph.add(agentlite.GraphTask(name="one"))
        second = graph.add(agentlite.GraphTask(name="two", depends_on=[first]))
        graph.get(first).depends_on = [second]
        with self.assertRaises(ValueError):
            graph.topo()

    def test_run_completes(self):
        result = tool_agentlite(op="run", goal="Inspect\nExecute\nVerify")
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["pending"], [])

    def test_unknown_action_fails(self):
        graph = agentlite.TaskGraph()
        graph.add(agentlite.GraphTask(name="x", action="nope"))
        result = graph.run(agentlite.Executor().run)
        self.assertFalse(result["ok"])

    def test_trace_recorded(self):
        tool_agentlite(op="reset")
        tool_agentlite(op="run", goal="One\nTwo")
        trace = tool_agentlite(op="trace")
        self.assertTrue(trace["ok"])
        self.assertGreaterEqual(trace["count"], 1)


class DeepAgentsTests(unittest.TestCase):
    def setUp(self):
        self.agent = PlanDelegateAgent()

    def test_virtual_fs_round_trip(self):
        self.assertTrue(self.agent.fs.write("notes/a.txt", "salaam")["ok"])
        self.assertEqual(self.agent.fs.read("notes/a.txt")["content"], "salaam")
        self.assertEqual(self.agent.fs.list("notes")["count"], 1)
        self.assertTrue(self.agent.fs.delete("notes/a.txt")["ok"])
        self.assertFalse(self.agent.fs.read("notes/a.txt")["ok"])

    def test_virtual_fs_blocks_traversal(self):
        with self.assertRaises(ValueError):
            self.agent.fs.write("../escape.txt", "x")

    def test_plan_and_run(self):
        plan = self.agent.plan("One\nTwo")
        self.assertEqual(plan, ["One", "Two"])
        result = self.agent.run("One\nTwo", executor=lambda task: {"ok": True,
                                                                  "goal": task.goal})
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["tasks"]), 2)

    def test_plan_only(self):
        result = self.agent.run("One\nTwo")
        self.assertTrue(result["ok"])
        self.assertFalse(result["executed"])

    def test_upstream_info_shape(self):
        info = upstream_info()
        self.assertEqual(info["package"], "deepagents")
        self.assertIn("installed", info)

    def test_tool_dispatcher_reset_and_fs(self):
        tool_deepagents(op="reset")
        self.assertTrue(tool_deepagents(op="fs_write", path="a.txt",
                                        content="x")["ok"])
        self.assertTrue(tool_deepagents(op="fs_list")["ok"])
        self.assertTrue(tool_deepagents(op="reset")["ok"])
        self.assertEqual(tool_deepagents(op="fs_list")["count"], 0)


class DispatcherTests(unittest.TestCase):
    def test_aios_tool_status_and_submit(self):
        tool_aios(op="reset")
        submitted = tool_aios(op="submit", name="echo", action="tool",
                              payload={"tool": "echo", "args": {"text": "hi"}})
        self.assertTrue(submitted["ok"])
        run = tool_aios(op="run")
        self.assertTrue(run["ok"])

    def test_roma_tool(self):
        self.assertTrue(tool_roma(op="plan", goal="One\nTwo")["ok"])
        self.assertTrue(tool_roma(op="run", goal="One\nTwo")["ok"])

    def test_unknown_ops_are_honest(self):
        self.assertFalse(tool_aios(op="nope")["ok"])
        self.assertFalse(tool_roma(op="nope")["ok"])
        self.assertFalse(tool_agentlite(op="nope")["ok"])
        self.assertFalse(tool_deepagents(op="nope")["ok"])


if __name__ == "__main__":
    unittest.main()
