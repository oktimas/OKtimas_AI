import unittest
from brain.repo684_647_evalscope import info, tool_eval


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 647)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_eval_without_approval(self):
        x = tool_eval(approved=False, benchmark='mmlu')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_unknown_benchmark_rejected_before_package_import(self):
        x = tool_eval(approved=True, benchmark='bogus_bench')
        self.assertFalse(x['ok'])
        self.assertIn('unknown benchmark', x['error'])


if __name__ == '__main__':
    unittest.main()
