import unittest
from brain.repo684_484_rembg import info, tool_remove


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 484)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_remove_without_approval(self):
        x = tool_remove(approved=False, image_path='img.png')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_missing_file_clean_error(self):
        x = tool_remove(approved=True, image_path='no_such_img_xyz.png')
        self.assertFalse(x['ok'])
        self.assertIn('not found', x['error'])


if __name__ == '__main__':
    unittest.main()
