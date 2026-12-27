import unittest
from brain.repo684_450_spleeter import info, tool_separate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 450)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_separate_without_approval(self):
        x = tool_separate(approved=False, audio_path='song.mp3', stems=2)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_stems_rejected(self):
        x = tool_separate(approved=True, audio_path='song.mp3', stems=3)
        self.assertFalse(x['ok'])
        self.assertIn('stems', x['error'])


if __name__ == '__main__':
    unittest.main()
