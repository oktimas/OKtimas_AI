import unittest
from brain.repo684_578_stdnum import info, tool_validate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 578)
        self.assertIn('LGPL', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_validate_without_approval(self):
        x = tool_validate(approved=False, number='GB82WEST12345698765432', kind='iban')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_validate_fails_clean_without_package(self):
        x = tool_validate(approved=True, number='GB82WEST12345698765432', kind='iban')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertTrue('stdnum' in x['error'] or 'iban' in x['error'])


if __name__ == '__main__':
    unittest.main()
