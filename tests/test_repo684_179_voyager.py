import unittest
from brain.repo684_179_voyager import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 179)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, curriculum_goal='craft wooden pickaxe')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_fails_clean_without_package(self):
        x = tool_run(approved=True, curriculum_goal='craft wooden pickaxe')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('voyager', x['error'])


if __name__ == '__main__':
    unittest.main()
