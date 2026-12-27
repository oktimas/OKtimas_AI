import unittest
from brain.repo684_047_ollama import info, tool_generate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 47)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_generate_without_approval(self):
        x = tool_generate(approved=False, model='llama3', prompt='hi')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_generate_needs_model_and_prompt(self):
        x = tool_generate(approved=True)
        self.assertFalse(x['ok'])
        self.assertIn('model', x['error'])


if __name__ == '__main__':
    unittest.main()
