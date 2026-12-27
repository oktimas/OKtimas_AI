import unittest
from brain.repo684_190_lightzero import info, tool_train


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 190)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_train_without_approval(self):
        x = tool_train(approved=False, algo='muzero', env='atari')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_algo_rejected_before_package_import(self):
        x = tool_train(approved=True, algo='bogus_algo', env='atari')
        self.assertFalse(x['ok'])
        self.assertIn('unknown algo', x['error'])


if __name__ == '__main__':
    unittest.main()
