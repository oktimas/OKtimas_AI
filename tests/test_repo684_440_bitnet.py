import unittest
from brain.repo684_440_bitnet import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 440)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False, model_path='m.gguf', prompt='hi')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_fails_clean_without_runtime(self):
        x = tool_run(approved=True, model_path='m.gguf', prompt='hi')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertTrue('BitNet' in x['error'] or 'model_path' in x['error'])


if __name__ == '__main__':
    unittest.main()
