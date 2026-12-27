import unittest
from brain.repo684_221_nicegui import info, tool_launch


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 221)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_launch_without_approval(self):
        x = tool_launch(approved=False, port=8080)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_port_rejected(self):
        x = tool_launch(approved=True, port=80)
        self.assertFalse(x['ok'])
        self.assertIn('port', x['error'])


if __name__ == '__main__':
    unittest.main()
