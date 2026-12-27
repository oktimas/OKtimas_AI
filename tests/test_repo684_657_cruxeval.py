import unittest
from brain.repo684_657_cruxeval import info, tool_eval


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 657)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_eval_without_approval(self):
        x = tool_eval(approved=False, task='output_prediction')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_task_rejected_before_package_import(self):
        x = tool_eval(approved=True, task='bogus_task')
        self.assertFalse(x['ok'])
        self.assertIn('task must be', x['error'])


if __name__ == '__main__':
    unittest.main()
