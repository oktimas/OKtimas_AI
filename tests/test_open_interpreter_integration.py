"""Open Interpreter integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import open_interpreter_integration as interpreter


class OpenInterpreterIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = interpreter._OPEN_INTERPRETER_AVAILABLE

    def tearDown(self):
        interpreter._OPEN_INTERPRETER_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        interpreter._OPEN_INTERPRETER_AVAILABLE = False
        self.assertFalse(interpreter.is_open_interpreter_available())

    def test_get_info_returns_dict(self):
        info = interpreter.open_interpreter_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Open Interpreter")
        self.assertEqual(info["repo"], "https://github.com/openinterpreter/openinterpreter")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_execute_command_none_when_unavailable(self):
        interpreter._OPEN_INTERPRETER_AVAILABLE = False
        result = interpreter.execute_interpreter_command("test command")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = interpreter.open_interpreter_memory_add("Open Interpreter test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = interpreter.open_interpreter_memory_search("Open Interpreter test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = interpreter.open_interpreter_get_info()
        caps = info["capabilities"]
        self.assertIn("is_open_interpreter_available", caps)
        self.assertIn("execute_interpreter_command", caps)
        self.assertIn("open_interpreter_memory_add", caps)
        self.assertIn("open_interpreter_memory_search", caps)


if __name__ == "__main__":
    unittest.main()