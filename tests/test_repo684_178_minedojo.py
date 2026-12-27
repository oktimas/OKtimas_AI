import unittest
from brain.repo684_178_minedojo import info, tool_launch


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 178)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_launch_without_approval(self):
        x = tool_launch(approved=False, task='harvest_milk')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_task_rejected_before_package_import(self):
        x = tool_launch(approved=True, task='nonexistent_task')
        self.assertFalse(x['ok'])
        self.assertIn('unknown task', x['error'])


if __name__ == '__main__':
    unittest.main()
