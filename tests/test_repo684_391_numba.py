import unittest
from brain.repo684_391_numba import info, tool_jit_check


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 391)
        self.assertEqual(x['license'], 'BSD-2-Clause')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_jit_check_without_approval(self):
        x = tool_jit_check(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_jit_check_fails_clean_without_package(self):
        x = tool_jit_check(approved=True)
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('numba', x['error'])


if __name__ == '__main__':
    unittest.main()
