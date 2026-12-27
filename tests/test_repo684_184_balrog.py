import unittest
from brain.repo684_184_balrog import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 184)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, game='babyai')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_game_rejected_before_package_import(self):
        x = tool_run(approved=True, game='bogus_game')
        self.assertFalse(x['ok'])
        self.assertIn('unknown game', x['error'])


if __name__ == '__main__':
    unittest.main()
