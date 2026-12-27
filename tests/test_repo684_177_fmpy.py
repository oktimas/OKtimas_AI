import unittest
from brain.repo684_177_fmpy import info, tool_simulate


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 177)
        self.assertEqual(x['license'], 'BSD-3-Clause')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_simulate_without_approval(self):
        x = tool_simulate(approved=False, fmu_path='x.fmu')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_simulate_fails_clean_without_package(self):
        x = tool_simulate(approved=True, fmu_path='does_not_exist.fmu')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertTrue('fmpy' in x['error'] or 'FMU' in x['error'])


if __name__ == '__main__':
    unittest.main()
