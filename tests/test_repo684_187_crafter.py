import unittest
from brain.repo684_187_crafter import info, tool_reset


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 187)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_reset_without_approval(self):
        x = tool_reset(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_reset_fails_clean_without_package(self):
        x = tool_reset(approved=True)
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('crafter', x['error'])


if __name__ == '__main__':
    unittest.main()
