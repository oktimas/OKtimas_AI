import unittest
from brain.repo684_051_anthropic import info, tool_prepare


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 51)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_prepare_without_approval(self):
        x = tool_prepare(approved=False, model='claude', prompt='hi')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_prepare_no_network(self):
        x = tool_prepare(approved=True, model='claude-sonnet', prompt='hi')
        self.assertIn('ok', x)
        if x['ok']:
            self.assertFalse(x['result']['network_call_made'])


if __name__ == '__main__':
    unittest.main()
