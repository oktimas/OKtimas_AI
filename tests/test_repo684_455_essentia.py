import unittest
from brain.repo684_455_essentia import info, tool_analyze


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 455)
        self.assertEqual(x['license'], 'AGPL-3.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_analyze_without_approval(self):
        x = tool_analyze(approved=False, audio_path='a.mp3')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_analyze_fails_clean_without_package(self):
        x = tool_analyze(approved=True, audio_path='a.mp3')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('essentia', x['error'])


if __name__ == '__main__':
    unittest.main()
