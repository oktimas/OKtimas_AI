import unittest
from brain.repo684_134_quantstats import info, tool_metrics


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 134)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_metrics_without_approval(self):
        x = tool_metrics(approved=False, returns=[0.01, -0.02])
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_metrics_real_or_clean(self):
        x = tool_metrics(approved=True, returns=[0.01, 0.02, -0.01, 0.03])
        self.assertIn('ok', x)
        if x['ok']:
            self.assertIn('sharpe', x['result'])
        else:
            self.assertIn('quantstats', x['error'])


if __name__ == '__main__':
    unittest.main()
