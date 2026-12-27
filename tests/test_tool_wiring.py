import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import tool_registry
from brain.subagent_tracker import SubagentTracker


class TestRegistryWiring(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        os.environ["OKTIMAS_AUTOMATION_STORE"] = str(self.dir / "automation.json")

    def tearDown(self):
        os.environ.pop("OKTIMAS_AUTOMATION_STORE", None)
        self.tmp.cleanup()

    def test_skills_tool(self):
        listing = tool_registry.run_tool("skills", op="list")
        self.assertIn("pdf", listing)
        hits = tool_registry.run_tool("skills", op="search", query="form fields pdf")
        self.assertIn("pdf", hits)

    def test_research_and_brief(self):
        plan = tool_registry.run_tool("research", op="plan", topic="AI agents",
                                      max_researchers=3)
        self.assertIn("angles", plan)
        brief = tool_registry.run_tool(
            "brief", topic="Launch", bottom_line="Ship on Friday",
            findings=["Demand is high"], sources=["https://example.com/a"])
        self.assertIn("BOTTOM LINE", brief)
        self.assertIn("Launch", brief)

    def test_xlsx_create_read_recalc(self):
        path = str(self.dir / "book.xlsx")
        created = tool_registry.run_tool(
            "xlsx", op="create", path=path,
            sheets=[{"name": "Model", "rows": [["A", 2], ["B", 3], ["Total", "=B1+B2"]]}])
        self.assertIn("Model", created)
        read = tool_registry.run_tool("xlsx", op="read", path=path)
        self.assertIn("Total", read)
        recalc = tool_registry.run_tool("xlsx", op="recalc", path=path,
                                        out=str(self.dir / "values.xlsx"))
        self.assertIn("5", recalc)

    def test_docx_roundtrip(self):
        path = str(self.dir / "doc.docx")
        tool_registry.run_tool(
            "docx", op="create", path=path, title="Brief",
            blocks=[{"type": "paragraph", "text": "Hello Hassan"}])
        text = tool_registry.run_tool("docx", op="read", path=path)
        self.assertIn("Hello Hassan", text)

    def test_pdf_create_info_extract(self):
        from fpdf import FPDF
        path = str(self.dir / "sample.pdf")
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, "OKTIMAS PDF")
        pdf.output(path)
        info = json.loads(tool_registry.run_tool("pdf", op="info", path=path))
        self.assertEqual(info["pages"], 1)
        text = json.loads(tool_registry.run_tool("pdf", op="extract", path=path))
        self.assertIn("OKTIMAS", text["text"])

    def test_automation_create_run(self):
        note = self.dir / "note.txt"
        action = json.loads(tool_registry.run_tool(
            "automation", op="create", name="Ping",
            steps=[{"op": "write_file", "path": str(note),
                    "content": "hello {name}"}]))
        action_id = action["id"]
        result = tool_registry.run_tool("automation", op="run",
                                        action_id=action_id, payload={"name": "Hassan"})
        self.assertIn("Ping", result)
        self.assertEqual(note.read_text(encoding="utf-8"), "hello Hassan")
        listing = tool_registry.run_tool("automation", op="list")
        self.assertIn("Ping", listing)

    def test_invalid_arguments_are_rejected(self):
        bad = tool_registry.run_tool("pdf", op="info")
        self.assertIn("path", bad)
        unknown = tool_registry.run_tool("pdf", op="info", bogus=1)
        self.assertIn("Invalid arguments", unknown)

    def test_subagents_tool(self):
        out = tool_registry.run_tool("subagents", op="summary")
        self.assertIn("SUBAGENT TRACKER", out)

    def test_cu_v3_tool(self):
        # bina command ke help list
        listing = tool_registry.run_tool("cu_v3")
        self.assertIn("COMPUTER USE v3", listing)
        self.assertIn("Perception", listing)
        # live command
        r = tool_registry.run_tool("cu_v3", command="screen_size")
        self.assertIn("Screen", r)
        # unknown command rejected
        r = tool_registry.run_tool("cu_v3", command="bogus_123")
        self.assertIn("Unknown", r)
        # destructive op confirm ke bina rejected
        r = tool_registry.run_tool("cu_v3", command="delete_file",
                                   kwargs={"path": "xyz.txt"})
        self.assertIn("CONFIRM", r)
        # confirm ke sath exec
        r = tool_registry.run_tool("cu_v3", command="delete_file",
                                   kwargs={"path": "xyz.txt", "confirm": True})
        self.assertIn("xyz.txt", r)


class _FakeManager:
    def __init__(self):
        self.tasks = {}
        self.count = 0

    def submit_task(self, task, **kwargs):
        self.count += 1
        task_id = f"task-{self.count}"
        self.tasks[task_id] = {"status": "done", "result": f"done: {task}"}
        return task_id


class TestSwarmTracking(unittest.TestCase):

    def test_swarm_run_writes_tracker_log(self):
        from brain.agent_swarm import swarm_run
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tracker = SubagentTracker(session_dir=tmp.name)
        self.addCleanup(tracker.close)

        fake = types.SimpleNamespace(agent_manager=_FakeManager())
        previous = sys.modules.get("brain.backend_agent")
        sys.modules["brain.backend_agent"] = fake
        try:
            report = swarm_run(["research A", "research B"], tracker=tracker)
        finally:
            if previous is None:
                sys.modules.pop("brain.backend_agent", None)
            else:
                sys.modules["brain.backend_agent"] = previous

        self.assertIn("SWARM", report)
        summary = tracker.summary()
        self.assertEqual(summary["totals"]["sessions"], 2)
        self.assertEqual(summary["totals"]["calls"], 2)
        events = [
            json.loads(line)
            for line in (Path(tmp.name) / "tool_calls.jsonl").read_text(
                encoding="utf-8").splitlines()
        ]
        kinds = [event["event"] for event in events]
        self.assertEqual(kinds.count("subagent_spawn"), 2)
        self.assertEqual(kinds.count("tool_call_start"), 2)
        self.assertEqual(kinds.count("tool_call_complete"), 2)
        self.assertTrue(all(event["success"] for event in events
                            if event["event"] == "tool_call_complete"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
