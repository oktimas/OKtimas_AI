import unittest
from brain.repo684_037_tokenizers import info, tool_pretokenize


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 37)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_pretokenize_without_approval(self):
        x = tool_pretokenize(approved=False, text='hello world')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_pretokenize_real_or_clean(self):
        x = tool_pretokenize(approved=True, text='hello world')
        self.assertIn('ok', x)
        if x['ok']:
            self.assertGreaterEqual(x['result']['count'], 2)
        else:
            self.assertIn('tokenizers', x['error'])


if __name__ == '__main__':
    unittest.main()
