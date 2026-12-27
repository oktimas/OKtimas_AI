import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from brain.agent_swarm import (
    parse_tasks,
    decompose,
    decompose_dag,
    swarm_command,
    swarm_dag_run,
    SWARM_ROLES,
)


class AgentSwarmV100Tests(unittest.TestCase):
    def test_parse_tasks_numbered_list(self):
        text = "1. Research topic\n2. Write code\n3. Test solution"
        tasks = parse_tasks(text)
        self.assertEqual(tasks, ["Research topic", "Write code", "Test solution"])

    def test_parse_tasks_semicolon(self):
        text = "task A; task B; task C"
        tasks = parse_tasks(text)
        self.assertEqual(tasks, ["task A", "task B", "task C"])

    def test_parse_tasks_aur_separator(self):
        text = "bazaar jao aur saman lao aur hisaab likho"
        tasks = parse_tasks(text)
        self.assertEqual(tasks, ["bazaar jao", "saman lao", "hisaab likho"])

    def test_decompose_uses_llm_json(self):
        mock_llm = Mock()
        mock_llm.ask.return_value = {"tasks": ["Subtask 1", "Subtask 2"]}
        with patch("brain.universal_llm.UniversalLLM", return_value=mock_llm):
            tasks = decompose("Make an app", n=2)
            self.assertEqual(tasks, ["Subtask 1", "Subtask 2"])

    def test_decompose_fallback_on_error(self):
        mock_llm = Mock()
        mock_llm.ask.side_effect = RuntimeError("Offline")
        with patch("brain.universal_llm.UniversalLLM", return_value=mock_llm):
            tasks = decompose("Build a spaceship", n=3)
            self.assertEqual(len(tasks), 3)
            self.assertIn("Step 1:", tasks[0])

    def test_decompose_dag_returns_structured_graph(self):
        mock_llm = Mock()
        mock_dag = [
            {"id": 1, "role": "researcher", "task": "Task 1", "depends_on": []},
            {"id": 2, "role": "coder", "task": "Task 2", "depends_on": [1]},
        ]
        mock_llm.ask.return_value = {"dag": mock_dag}
        with patch("brain.universal_llm.UniversalLLM", return_value=mock_llm):
            dag = decompose_dag("Create API")
            self.assertEqual(dag, mock_dag)

    def test_swarm_command_roles(self):
        res = swarm_command("swarm roles")
        self.assertIn("CODER", res)
        self.assertIn("RESEARCHER", res)
        self.assertIn("AUDITOR", res)

    def test_swarm_command_status(self):
        mock_manager = Mock()
        mock_manager.status.return_value = {
            "uptime_s": 120.0,
            "max_workers": 10,
            "counts": {"done": 5},
            "running": [],
            "queued": [],
            "recent": [{
                "id": "abcd1234",
                "status": "done",
                "title": "finished task",
            }],
        }
        with patch("brain.backend_agent.agent_manager", mock_manager):
            res = swarm_command("swarm status")
            self.assertIn("SWARM STATUS v100", res)
            self.assertIn("uptime 120s", res)
            self.assertIn("swarm trace <id>", res)
            self.assertIn("abcd1234", res)

    def test_swarm_trace_shows_step_actions_without_private_outputs(self):
        mock_manager = Mock()
        mock_manager.tasks = {
            "abcd1234": {
                "status": "done",
                "prompt": "private user prompt",
                "steps": [
                    {
                        "n": 1,
                        "action": "be_file_read",
                        "ok": True,
                        "thought": "private reasoning",
                        "observation": "private file contents",
                    },
                ],
            },
            "child5678": {
                "status": "running",
                "parent_id": "abcd1234",
                "steps": [],
            },
        }
        with patch("brain.backend_agent.agent_manager", mock_manager):
            trace = swarm_command("swarm trace abcd")

        self.assertIn("Agent trace abcd1234 — done", trace)
        self.assertIn("[1] be_file_read — OK", trace)
        self.assertNotIn("private user prompt", trace)
        self.assertNotIn("private reasoning", trace)
        self.assertNotIn("private file contents", trace)
        self.assertIn("Child agents: child5678", trace)

    def test_swarm_trace_rejects_missing_or_ambiguous_ids(self):
        mock_manager = Mock()
        mock_manager.tasks = {
            "abcd1234": {"status": "done", "steps": []},
            "abcd5678": {"status": "failed", "steps": []},
        }
        with patch("brain.backend_agent.agent_manager", mock_manager):
            self.assertIn("ambiguous", swarm_command("swarm trace abcd"))
            self.assertIn("nahi mila", swarm_command("swarm trace ffff"))

    def test_swarm_dag_run_executes_dependencies_and_synthesizes(self):
        mock_manager = Mock()
        mock_manager.tasks = {
            "tid-1": {"status": "done", "result": "Research Complete"},
            "tid-2": {"status": "done", "result": "Code Built"},
        }
        mock_manager.submit_task.side_effect = ["tid-1", "tid-2"]

        mock_llm = Mock()
        mock_llm.ask.return_value = "Executive Dossier: Everything is ready and tested."

        test_dag = [
            {"id": 1, "role": "researcher", "task": "Do research", "depends_on": []},
            {"id": 2, "role": "coder", "task": "Write code", "depends_on": [1]},
        ]

        with patch("brain.backend_agent.agent_manager", mock_manager):
            with patch("brain.universal_llm.UniversalLLM", return_value=mock_llm):
                report = swarm_dag_run("Launch Website", dag=test_dag, wait=True)
                self.assertIn("OKTIMAS COGNITIVE SWARM v100 ACTIVATED", report)
                self.assertIn("EXECUTIVE DOSSIER", report)
                self.assertIn("Executive Dossier: Everything is ready", report)


if __name__ == "__main__":
    unittest.main()
