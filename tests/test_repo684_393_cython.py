import unittest
from brain.repo684_393_cython import info, tool_transpile


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 393)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_transpile_without_approval(self):
        x = tool_transpile(approved=False, pyx_source='def f(): pass')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_transpile_fails_clean_without_package(self):
        x = tool_transpile(approved=True, pyx_source='def f(): pass')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('cython', x['error'])


if __name__ == '__main__':
    unittest.main()
