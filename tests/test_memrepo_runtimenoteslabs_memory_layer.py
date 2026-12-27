import unittest
from brain.memrepo_runtimenoteslabs_memory_layer import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], 'runtimenoteslabs__memory-layer')
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_info_action(self):
        x = tool_run(approved=True, action='info')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('missing', x['error'])
