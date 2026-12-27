import unittest
from brain.repo684_522_video2x import info, tool_upscale


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 522)
        self.assertEqual(x['license'], 'AGPL-3.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_upscale_without_approval(self):
        x = tool_upscale(approved=False, input_path='v.mp4', scale=2)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_backend_rejected(self):
        x = tool_upscale(approved=True, input_path='v.mp4', backend='bogus')
        self.assertFalse(x['ok'])
        self.assertIn('backend', x['error'])


if __name__ == '__main__':
    unittest.main()
