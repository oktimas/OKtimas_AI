import unittest
from brain.repo684_443_ace_step import info, tool_generate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 443)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_generate_without_approval(self):
        x = tool_generate(approved=False, prompt='lofi beat')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_generate_needs_prompt(self):
        x = tool_generate(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('prompt', x['error'])


if __name__ == '__main__':
    unittest.main()
