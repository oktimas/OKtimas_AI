import unittest
from brain.memrepo_alekseimarchenko_agent_memory_benchmark import info, tool_search


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], 'AlekseiMarchenko__agent-memory-benchmark')
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['no_implicit_llm_call'])

    def test_search_reads_local_clone(self):
        x = tool_search(query='memory', limit=3)
        self.assertIn('ok', x)
        if x['ok']:
            self.assertTrue(x['result']['count'] >= 0)

    def test_search_without_query_fails_clean(self):
        x = tool_search()
        self.assertFalse(x['ok'])
        self.assertIn('query', x['error'])
