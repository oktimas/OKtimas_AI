import unittest
from brain.repo684_377_rust_analyzer import info, tool_locate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 377)
        self.assertIn('Apache-2.0', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_locate_without_approval(self):
        x = tool_locate(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_locate_clean_when_binary_missing(self):
        x = tool_locate(approved=True)
        self.assertTrue(x['ok'])
        self.assertIn('result', x)


if __name__ == '__main__':
    unittest.main()
