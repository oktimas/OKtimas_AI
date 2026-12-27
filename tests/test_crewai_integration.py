"""CrewAI integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import crewai_integration as cr


class CrewAIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_is_crewai_available(self):
        self.assertIsInstance(cr.is_crewai_available(), bool)

    def test_crewai_get_info(self):
        info = cr.crewai_get_info()
        self.assertEqual(info["name"], "CrewAI")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("crewAIInc/crewAI", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_crewai_memory_add_and_search(self):
        import time
        res = cr.crewai_memory_add("CrewAI test entry " + str(time.time()),
                                   namespace="crtest")
        self.assertIn("MEMORY", res)
        rows = cr.crewai_memory_search("CrewAI", namespace="crtest", k=2)
        self.assertIsInstance(rows, list)

    def test_create_crew_none_when_unavailable(self):
        self.assertIsNone(cr.create_crew([], []))

    def test_create_crew_builds_native_agents_tasks_and_crew(self):
        agent_instance = object()
        task_instance = object()
        crew_instance = object()
        agent_factory = MagicMock(return_value=agent_instance)
        task_factory = MagicMock(return_value=task_instance)
        crew_factory = MagicMock(return_value=crew_instance)
        process = SimpleNamespace(sequential=object())
        crewai = SimpleNamespace(
            Agent=agent_factory,
            Task=task_factory,
            Crew=crew_factory,
            Process=process,
        )
        agent_config = {
            "role": "researcher",
            "goal": "Find reliable facts",
            "backstory": "Experienced analyst",
        }
        task_config = {
            "description": "Research the question",
            "expected_output": "A sourced summary",
            "agent": "researcher",
        }

        with patch.object(cr, "_CREWAI_AVAILABLE", True), patch.dict(
            "sys.modules", {"crewai": crewai}
        ):
            result = cr.create_crew([agent_config], [task_config])

        self.assertIs(result, crew_instance)
        agent_factory.assert_called_once_with(**agent_config)
        task_factory.assert_called_once_with(
            description="Research the question",
            expected_output="A sourced summary",
            agent=agent_instance,
        )
        crew_factory.assert_called_once_with(
            agents=[agent_instance],
            tasks=[task_instance],
            process=process.sequential,
            verbose=False,
        )

    def test_create_crew_rejects_unknown_task_agent(self):
        crewai = SimpleNamespace(
            Agent=MagicMock(return_value=object()),
            Task=MagicMock(),
            Crew=MagicMock(),
            Process=SimpleNamespace(sequential=object()),
        )
        with patch.object(cr, "_CREWAI_AVAILABLE", True), patch.dict(
            "sys.modules", {"crewai": crewai}
        ):
            with self.assertRaisesRegex(ValueError, "unknown agent"):
                cr.create_crew(
                    [{"role": "researcher", "goal": "gather", "backstory": "expert"}],
                    [{"description": "task", "agent": "missing"}],
                )

    def test_create_crew_requires_agents_and_tasks(self):
        with patch.object(cr, "_CREWAI_AVAILABLE", True):
            with self.assertRaisesRegex(ValueError, "agents must be"):
                cr.create_crew([], [{"description": "task"}])

    def test_create_crew_rejects_unsupported_process(self):
        crewai = SimpleNamespace(
            Agent=MagicMock(return_value=object()),
            Task=MagicMock(return_value=object()),
            Crew=MagicMock(),
            Process=SimpleNamespace(sequential=object()),
        )
        with patch.object(cr, "_CREWAI_AVAILABLE", True), patch.dict(
            "sys.modules", {"crewai": crewai}
        ):
            with self.assertRaisesRegex(ValueError, "unsupported CrewAI process"):
                cr.create_crew(
                    [{"role": "researcher"}],
                    [{"description": "task"}],
                    process="unexpected",
                )


if __name__ == "__main__":
    unittest.main()
