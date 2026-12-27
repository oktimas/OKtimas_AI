import unittest
from brain.repo684_530_scenedetect import info, tool_detect


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 530)
        self.assertEqual(x['license'], 'BSD-3-Clause')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_detect_without_approval(self):
        x = tool_detect(approved=False, video_path='v.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_missing_file_clean_error(self):
        x = tool_detect(approved=True, video_path='no_such_video_xyz.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('not found', x['error'])


if __name__ == '__main__':
    unittest.main()
