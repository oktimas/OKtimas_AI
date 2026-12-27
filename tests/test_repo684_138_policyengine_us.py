import unittest
from brain.repo684_138_policyengine_us import info, tool_simulate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 138)
        self.assertEqual(x['license'], 'AGPL-3.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_simulate_without_approval(self):
        x = tool_simulate(approved=False, household={'people': 1})
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_simulate_fails_clean_without_package(self):
        x = tool_simulate(approved=True, household={'people': 1})
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('policyengine', x['error'])


if __name__ == '__main__':
    unittest.main()
