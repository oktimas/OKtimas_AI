"""Instructor integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import instructor_integration as instructor


class InstructorIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = instructor._INSTRUCTOR_AVAILABLE

    def tearDown(self):
        instructor._INSTRUCTOR_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        instructor._INSTRUCTOR_AVAILABLE = False
        self.assertFalse(instructor.is_instructor_available())

    def test_get_info_returns_dict(self):
        info = instructor.instructor_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Instructor")
        self.assertEqual(info["repo"], "https://github.com/567-labs/instructor")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = instructor.instructor_memory_add("Instructor test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = instructor.instructor_memory_search("Instructor test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = instructor.instructor_get_info()
        caps = info["capabilities"]
        self.assertIn("is_instructor_available", caps)
        self.assertIn("instructor_memory_add", caps)
        self.assertIn("instructor_memory_search", caps)


if __name__ == "__main__":
    unittest.main()