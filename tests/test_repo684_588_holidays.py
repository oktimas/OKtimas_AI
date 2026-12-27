import unittest
from brain.repo684_588_holidays import info, tool_check


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 588)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_check_without_approval(self):
        x = tool_check(approved=False, country='PK')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_check_real(self):
        x = tool_check(approved=True, country='PK', year=2026)
        self.assertIn('ok', x)
        if x['ok']:
            self.assertGreaterEqual(x['result']['holiday_count'], 1)
        else:
            self.assertIn('holidays', x['error'])


if __name__ == '__main__':
    unittest.main()
