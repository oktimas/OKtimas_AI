import unittest
from brain.repo684_384_ast_grep import info, tool_search


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 384)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_search_without_approval(self):
        x = tool_search(approved=False, pattern='x', source='x')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_search_fails_clean_without_package(self):
        x = tool_search(approved=True, pattern='x', source='x')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('ast_grep_py', x['error'])


if __name__ == '__main__':
    unittest.main()
