import unittest
from brain.memrepo_agent_memory_atlas_archive_codexofc_kept import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], 'agent-memory-atlas-archive__codexofc--kept')
        self.assertEqual(x['license'], 'Apache-2.0')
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
