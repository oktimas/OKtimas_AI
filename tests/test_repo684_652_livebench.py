import unittest
from brain.repo684_652_livebench import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 652)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, category='reasoning')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_category_rejected_before_package_import(self):
        x = tool_run(approved=True, category='bogus_cat')
        self.assertFalse(x['ok'])
        self.assertIn('unknown category', x['error'])


if __name__ == '__main__':
    unittest.main()
