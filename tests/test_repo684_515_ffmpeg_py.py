import unittest
from brain.repo684_515_ffmpeg_py import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 515)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, input_path='in.mp4', output_path='out.mp4')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_needs_paths(self):
        x = tool_run(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('input_path', x['error'])


if __name__ == '__main__':
    unittest.main()
