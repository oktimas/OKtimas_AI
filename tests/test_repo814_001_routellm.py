import unittest
from brain.repo814_001_routellm import info, tool_route


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertEqual(x['upstream_commit'],
                         '0b64fdafe049e596a3f5657c219329f24af24198')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_route_without_approval(self):
        x = tool_route(approved=False, prompt='hi', strong_model='gpt-4',
                       weak_model='mixtral-8x7b')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_route_fails_clean_without_package(self):
        # approved=true but package missing -> clean error, no crash/leak
        x = tool_route(approved=True, prompt='hi', strong_model='gpt-4',
                       weak_model='mixtral-8x7b')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('routellm', x['error'])


if __name__ == '__main__':
    unittest.main()
