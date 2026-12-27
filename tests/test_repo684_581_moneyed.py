import unittest
from brain.repo684_581_moneyed import info, tool_calc


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 581)
        self.assertIn('BSD', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_calc_without_approval(self):
        x = tool_calc(approved=False, amount=10, operation='add', other=5)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_calc_fails_clean_without_package(self):
        x = tool_calc(approved=True, amount=10, operation='add', other=5)
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('moneyed', x['error'])


if __name__ == '__main__':
    unittest.main()
