import unittest
from brain.repo684_186_procgen import info, tool_reset


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 186)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_reset_without_approval(self):
        x = tool_reset(approved=False, game='coinrun')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_game_rejected_before_package_import(self):
        x = tool_reset(approved=True, game='bogus_game')
        self.assertFalse(x['ok'])
        self.assertIn('unknown game', x['error'])


if __name__ == '__main__':
    unittest.main()
