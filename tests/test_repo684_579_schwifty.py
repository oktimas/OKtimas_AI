import unittest
from brain.repo684_579_schwifty import info, tool_check


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 579)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_check_without_approval(self):
        x = tool_check(approved=False, iban_or_bic='GB82WEST12345698765432')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_check_fails_clean_without_package(self):
        x = tool_check(approved=True, iban_or_bic='GB82WEST12345698765432')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('schwifty', x['error'])


if __name__ == '__main__':
    unittest.main()
