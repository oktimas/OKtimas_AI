import unittest
from brain.repo684_118_mplfinance import info, tool_plot


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 118)
        self.assertEqual(x['license'], 'BSD')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_plot_without_approval(self):
        x = tool_plot(approved=False, ohlcv=[{'Open': 1}])
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_plot_needs_data(self):
        x = tool_plot(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('ohlcv', x['error'])


if __name__ == '__main__':
    unittest.main()
