import unittest
from brain.repo684_634_autoevals import info, tool_heuristic


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 634)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_heuristic_without_approval(self):
        x = tool_heuristic(approved=False, kind='exact_match', expected='a', output='a')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_exact_match_score(self):
        x = tool_heuristic(approved=True, kind='exact_match', expected='yes', output='yes')
        self.assertIn('ok', x)
        if x['ok']:
            self.assertEqual(x['result']['score'], 1.0)
            self.assertFalse(x['result']['llm_call_made'])

    def test_unknown_heuristic_rejected(self):
        x = tool_heuristic(approved=True, kind='bogus', expected='a', output='a')
        self.assertFalse(x['ok'])
        self.assertIn('unknown heuristic', x['error'])


if __name__ == '__main__':
    unittest.main()
