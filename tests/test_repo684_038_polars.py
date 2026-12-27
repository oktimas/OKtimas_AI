import unittest
from brain.repo684_038_polars import info, tool_aggregate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 38)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_aggregate_without_approval(self):
        x = tool_aggregate(approved=False, data=[{'a': 1}], group_by='a', agg_col='a')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_aggregate_real(self):
        data = [{'g': 'x', 'v': 1}, {'g': 'x', 'v': 3}, {'g': 'y', 'v': 10}]
        x = tool_aggregate(approved=True, data=data, group_by='g', agg_col='v')
        self.assertIn('ok', x)
        if x['ok']:
            rows = {r['g']: r for r in x['result']['groups']}
            self.assertEqual(rows['x']['sum_v'], 4)


if __name__ == '__main__':
    unittest.main()
