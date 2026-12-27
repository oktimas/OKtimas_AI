import unittest
from brain.repo684_580_forex import info, tool_convert


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 580)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_convert_without_approval(self):
        x = tool_convert(approved=False, from_currency='USD', to_currency='PKR')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_convert_needs_currencies(self):
        x = tool_convert(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('currency', x['error'])


if __name__ == '__main__':
    unittest.main()
