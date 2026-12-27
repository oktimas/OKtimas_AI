import unittest
from brain.repo684_199_smac import info, tool_reset


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 199)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_reset_without_approval(self):
        x = tool_reset(approved=False, map_name='3s5z')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_map_rejected_before_package_import(self):
        x = tool_reset(approved=True, map_name='bad map!!')
        self.assertFalse(x['ok'])
        self.assertIn('bad map_name', x['error'])


if __name__ == '__main__':
    unittest.main()
