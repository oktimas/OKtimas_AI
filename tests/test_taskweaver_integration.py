"""TaskWeaver integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import taskweaver_integration as taskweaver


class TaskWeaverIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = taskweaver._TASKWEAVER_AVAILABLE

    def tearDown(self):
        taskweaver._TASKWEAVER_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        taskweaver._TASKWEAVER_AVAILABLE = False
        self.assertFalse(taskweaver.is_taskweaver_available())

    def test_get_info_returns_dict(self):
        info = taskweaver.taskweaver_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "TaskWeaver")
        self.assertEqual(info["repo"], "https://github.com/microsoft/TaskWeaver")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = taskweaver.taskweaver_memory_add("TaskWeaver test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = taskweaver.taskweaver_memory_search("TaskWeaver test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = taskweaver.taskweaver_get_info()
        caps = info["capabilities"]
        self.assertIn("is_taskweaver_available", caps)
        self.assertIn("taskweaver_memory_add", caps)
        self.assertIn("taskweaver_memory_search", caps)


if __name__ == "__main__":
    unittest.main()