import unittest
from brain.repo684_182_nle import info, tool_reset


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 182)
        self.assertIn('NetHack', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_reset_without_approval(self):
        x = tool_reset(approved=False, env='NetHackScore-v0')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_env_rejected_before_package_import(self):
        x = tool_reset(approved=True, env='NotNetHack-v9')
        self.assertFalse(x['ok'])
        self.assertIn('NetHack', x['error'])


if __name__ == '__main__':
    unittest.main()
