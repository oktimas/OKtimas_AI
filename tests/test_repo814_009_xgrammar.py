import unittest
from brain.repo814_009_xgrammar import info, tool_compile


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertEqual(x['upstream_commit'],
                         'e9413e1acf88f24c28e11cc9f31862b8411ae19f')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_compile_without_approval(self):
        x = tool_compile(approved=False, json_schema='{"type":"object"}')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_compile_fails_clean_without_package(self):
        # approved=true but package missing -> clean error, no crash/leak
        x = tool_compile(approved=True, json_schema='{"type":"object"}')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('xgrammar', x['error'])


if __name__ == '__main__':
    unittest.main()
