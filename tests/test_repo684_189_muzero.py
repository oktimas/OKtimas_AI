import unittest
from brain.repo684_189_muzero import info, tool_train


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 189)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_train_without_approval(self):
        x = tool_train(approved=False, game='cartpole')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_game_rejected_before_package_import(self):
        x = tool_train(approved=True, game='bogus_game')
        self.assertFalse(x['ok'])
        self.assertIn('unknown game', x['error'])


if __name__ == '__main__':
    unittest.main()
