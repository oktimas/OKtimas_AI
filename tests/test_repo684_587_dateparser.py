import unittest
from brain.repo684_587_dateparser import info, tool_parse


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 587)
        self.assertEqual(x['license'], 'BSD-3-Clause')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_parse_without_approval(self):
        x = tool_parse(approved=False, text='2 days ago')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_parse_real(self):
        x = tool_parse(approved=True, text='12 March 2024')
        self.assertIn('ok', x)
        if x['ok']:
            self.assertTrue(x['result']['success'])
            self.assertIn('2024-03-12', x['result']['parsed'])


if __name__ == '__main__':
    unittest.main()
