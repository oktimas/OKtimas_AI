import unittest
from brain.repo684_079_backtrader import info, tool_backtest


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 79)
        self.assertIn('GPL-3.0', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_backtest_without_approval(self):
        x = tool_backtest(approved=False, data=[{'o': 1}])
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_backtest_needs_data(self):
        x = tool_backtest(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('data', x['error'])


if __name__ == '__main__':
    unittest.main()
