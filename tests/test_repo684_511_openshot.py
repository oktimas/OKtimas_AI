import unittest
from brain.repo684_511_openshot import info, tool_launch


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 511)
        self.assertIn('GPL-3.0', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_launch_without_approval(self):
        x = tool_launch(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_launch_prepares_clean(self):
        x = tool_launch(approved=True)
        self.assertTrue(x['ok'])
        self.assertTrue(x['result']['prepared'])


if __name__ == '__main__':
    unittest.main()
