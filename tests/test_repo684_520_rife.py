import unittest
from brain.repo684_520_rife import info, tool_interpolate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 520)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_interpolate_without_approval(self):
        x = tool_interpolate(approved=False, video_path='v.mp4', multiplier=2)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_multiplier_rejected(self):
        x = tool_interpolate(approved=True, video_path='v.mp4', multiplier=3)
        self.assertFalse(x['ok'])
        self.assertIn('multiplier', x['error'])


if __name__ == '__main__':
    unittest.main()
