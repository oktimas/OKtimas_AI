import unittest
from brain.repo684_408_mediapipe import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 408)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, solution='face_detection')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_solution_rejected_before_package_import(self):
        x = tool_run(approved=True, solution='bogus_solution')
        self.assertFalse(x['ok'])
        self.assertIn('unknown solution', x['error'])


if __name__ == '__main__':
    unittest.main()
