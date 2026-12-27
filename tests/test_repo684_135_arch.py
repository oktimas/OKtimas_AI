import unittest
from brain.repo684_135_arch import info, tool_garch


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 135)
        self.assertIn('NCSA', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_garch_without_approval(self):
        x = tool_garch(approved=False, returns=[0.01, -0.02])
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_garch_needs_returns(self):
        x = tool_garch(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('returns', x['error'])


if __name__ == '__main__':
    unittest.main()
