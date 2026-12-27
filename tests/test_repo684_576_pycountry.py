import unittest
from brain.repo684_576_pycountry import info, tool_lookup


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 576)
        self.assertIn('LGPL', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_lookup_without_approval(self):
        x = tool_lookup(approved=False, query='PK')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_lookup_real(self):
        x = tool_lookup(approved=True, query='Pakistan')
        self.assertIn('ok', x)
        if x['ok']:
            self.assertEqual(x['result']['alpha_2'], 'PK')
        else:
            self.assertIn('pycountry', x['error'])


if __name__ == '__main__':
    unittest.main()
