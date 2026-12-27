import unittest
from brain.repo684_198_ding import info, tool_train


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 198)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_train_without_approval(self):
        x = tool_train(approved=False, algo='ppo', env='cartpole')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_algo_rejected_before_package_import(self):
        x = tool_train(approved=True, algo='bogus_algo', env='cartpole')
        self.assertFalse(x['ok'])
        self.assertIn('unknown algo', x['error'])


if __name__ == '__main__':
    unittest.main()
