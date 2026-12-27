import unittest
from brain.repo684_360_frida import info, tool_attach


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 360)
        self.assertIn('wxWindows', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_attach_without_approval(self):
        x = tool_attach(approved=False, confirmed=False, target_process='notepad')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_tier3_second_confirmation_required(self):
        x = tool_attach(approved=True, confirmed=False, target_process='notepad')
        self.assertFalse(x['ok'])
        self.assertIn('confirmed', x['error'])

    def test_attach_fails_clean_without_package(self):
        x = tool_attach(approved=True, confirmed=True, target_process='notepad')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('frida', x['error'])


if __name__ == '__main__':
    unittest.main()
