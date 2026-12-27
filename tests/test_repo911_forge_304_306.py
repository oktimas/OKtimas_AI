# -*- coding: utf-8 -*-
"""Tests for repo911 forge adapters #304 Mesen2 + #306 FCEUX (2026-12-09).

Forge style (declaration-only, brain/repo911_core.py delegation).
Licenses verified from clones 2026-12-09: Mesen2 GPL-3.0, FCEUX GPL-2.0
-> adapter-only, koi upstream code copy nahi. Tests: info schema +
approval gate + clone-read.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo911_304_mesen2 import info as m_info, tool_catalog as m_tool
from brain.repo911_306_fceux import info as f_info, tool_catalog as f_tool


class Mesen2Tests(unittest.TestCase):
    def test_info_schema(self):
        x = m_info()
        self.assertEqual(x['number'], 304)
        self.assertEqual(x['license'], 'GPL-3.0')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_gate_blocks_without_approval(self):
        x = m_tool(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_catalog_reads_clone(self):
        x = m_tool(approved=True)
        self.assertTrue(x['ok'], x.get('error'))
        # forge catalog: README links index (entries + links)
        self.assertGreaterEqual(x['result']['total_links'], 0)
        self.assertIn('readme_bytes', x['result'])


class FceuxTests(unittest.TestCase):
    def test_info_schema(self):
        x = f_info()
        self.assertEqual(x['number'], 306)
        self.assertEqual(x['license'], 'GPL-2.0')
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = f_tool(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_catalog_reads_clone(self):
        x = f_tool(approved=True)
        self.assertTrue(x['ok'], x.get('error'))
        self.assertGreaterEqual(x['result']['total_links'], 0)
        self.assertIn('readme_bytes', x['result'])


if __name__ == '__main__':
    unittest.main()
