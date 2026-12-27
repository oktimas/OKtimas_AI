import unittest
from brain.repo684_582_babel import info, tool_format


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 582)
        self.assertIn('BSD', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_format_without_approval(self):
        x = tool_format(approved=False, value=1234.5)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_format_fails_clean_without_package(self):
        x = tool_format(approved=True, value=1234.5)
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('babel', x['error'])


if __name__ == '__main__':
    unittest.main()
