import unittest
from brain.repo684_104_yfinance import info, tool_download


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 104)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_download_without_approval(self):
        x = tool_download(approved=False, tickers=['AAPL'])
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_download_needs_tickers(self):
        x = tool_download(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('tickers', x['error'])


if __name__ == '__main__':
    unittest.main()
