import unittest
from brain.repo684_531_auto_editor import info, tool_cut


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 531)
        self.assertIn('CC0', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_cut_without_approval(self):
        x = tool_cut(approved=False, input_path='v.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_margin_rejected(self):
        x = tool_cut(approved=True, input_path='v.mp4', margin=5)
        self.assertFalse(x['ok'])
        self.assertIn('margin', x['error'])


if __name__ == '__main__':
    unittest.main()
