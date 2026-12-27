import unittest
from brain.repo684_381_pylsp import info, tool_launch


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 381)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_launch_without_approval(self):
        x = tool_launch(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_launch_fails_clean_without_package(self):
        x = tool_launch(approved=True)
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('pylsp', x['error'])


if __name__ == '__main__':
    unittest.main()
