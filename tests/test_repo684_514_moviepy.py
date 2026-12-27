import unittest
from brain.repo684_514_moviepy import info, tool_clip_info


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 514)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_clip_info_without_approval(self):
        x = tool_clip_info(approved=False, video_path='v.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_missing_file_clean_error(self):
        x = tool_clip_info(approved=True, video_path='no_such_video_xyz.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('not found', x['error'])


if __name__ == '__main__':
    unittest.main()
