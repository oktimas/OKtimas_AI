"""CrewAI layer tests — crew create/member/task/kickoff lifecycle."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_os, crew_layer


class CrewLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.crews_file = Path(self.tmp.name) / "crew_state.json"
        self.os_file = Path(self.tmp.name) / "agent_os_state.json"
        patcher_cs = patch.object(crew_layer, "STATE_FILE", str(self.crews_file))
        patcher_os = patch.object(agent_os, "STATE_FILE", str(self.os_file))
        patcher_cs.start()
        patcher_os.start()
        self.addCleanup(patcher_cs.stop)
        self.addCleanup(patcher_os.stop)

    def test_create_member_task_list(self):
        self.assertIn("CREW BANA", crew_layer.crew_create("launch", "sequential"))
        self.assertIn("AGENT HIRED", agent_os.hire("Bilal", "coder"))
        r = crew_layer.crew_member_add("C-1", "Bilal", "", "")
        self.assertIn("MEMBER", r)
        self.assertIn("Bilal", crew_layer.crew_show("C-1"))
        r = crew_layer.crew_task_add("C-1", "Build login page", "Working HTML")
        self.assertIn("TASK #1", r)
        self.assertIn("C-1", crew_layer.crew_list())

    def test_create_validates_process_and_name(self):
        self.assertIn("❌", crew_layer.crew_create("x"))
        self.assertIn("process", crew_layer.crew_create("ok-name", "chaos"))

    def test_member_requires_existing_agent(self):
        crew_layer.crew_create("c2")
        self.assertIn("❌", crew_layer.crew_member_add("C-1", "Ghost"))
        self.assertIn("❌", crew_layer.crew_member_add("C-99", "Ghost"))

    def test_kickoff_dry_run_does_not_call_llm(self):
        crew_layer.crew_create("copy-crew")
        agent_os.hire("Sana", "writer")
        crew_layer.crew_member_add("C-1", "Sana")
        crew_layer.crew_task_add("C-1", "Write landing copy", "Copy text")
        r = crew_layer.crew_kickoff("C-1", dry_run=True)
        self.assertIn("dry-run", r)
        self.assertIn("Write landing copy", r)
        crew = crew_layer._crew_decode(
            crew_layer._load_crews()["crews"]["C-1"])
        self.assertEqual(crew.tasks[0].status, "pending")

    def test_kickoff_house_engine_runs_tasks(self):
        crew_layer.crew_create("sales-crew")
        agent_os.hire("Umar", "analyst")
        crew_layer.crew_member_add("C-1", "Umar")
        crew_layer.crew_task_add("C-1", "Analyze sales", "Insight list")
        with patch.object(crew_layer, "Agent", None), patch(
            "brain.universal_llm.universal_llm.ask",
            staticmethod(lambda prompt: "INSIGHT: revenue up 12%"),
        ):
            r = crew_layer.crew_kickoff("C-1", dry_run=False)
        self.assertIn("KICKOFF COMPLETE", r)
        self.assertIn("INSIGHT", r)
        crew = crew_layer._crew_decode(
            crew_layer._load_crews()["crews"]["C-1"])
        self.assertEqual(crew.tasks[0].status, "done")

    def test_handle_crew_command_dispatch(self):
        self.assertIsNone(crew_layer.handle_crew_command("aos hire x"))
        self.assertIn("CREW BANA", crew_layer.handle_crew_command(
            "crew create deploy | hierarchical"))
        self.assertIn("Crews:", crew_layer.handle_crew_command("crew list"))
        self.assertIn("Crew commands", crew_layer.handle_crew_command(
            "crew bogus"))


if __name__ == "__main__":
    unittest.main()
