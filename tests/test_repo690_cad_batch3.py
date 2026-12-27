# -*- coding: utf-8 -*-
"""Tests for CAD/CNC 690-list batch 3 adapters (2026-12-07).

Covers: repo #134 wbdata, #299 price-parser, #547 english-words.
Pattern follows tests/test_repo690_cad_batch.py: info schema, approval
gate, aur REAL functional output (jab package installed ho).
Network note: wbdata fetch EXTERNAL API hai — test sirf gate + graceful
error check karta hai, live call taake CI na toota (approved call live
verify ho chuki hai 2026-12-07: 'pakistan' query -> aggregates rows).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_134_wbdata import info as wb_info, tool_fetch as wb_tool
from brain.repo690_299_price_parser import info as pp_info, tool_parse as pp_tool
from brain.repo690_547_english_words import info as ew_info, tool_lookup as ew_tool


class WbdataAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = wb_info()
        self.assertEqual(x['number'], 134)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])
        self.assertIn('worldbank', x['external_api'])

    def test_gate_blocks_without_approval(self):
        x = wb_tool(what='country')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])


class PriceParserAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = pp_info()
        self.assertEqual(x['number'], 299)
        self.assertEqual(x['license'], 'BSD-3-Clause')
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = pp_tool(text='$5')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_parse(self):
        x = pp_tool(approved=True, text='PKR 2,50,000/-')
        self.assertTrue(x['ok'], x.get('error'))
        res = x['result']
        self.assertGreater(res['amount'], 0)
        self.assertIn(res['currency'], ('PKR', 'Rs', 'Rs.', '₨'))

    def test_invalid_input_fails_clean(self):
        x = pp_tool(approved=True, text='no price here')
        self.assertTrue(x['ok'])
        self.assertIsNone(x['result']['amount'])


class EnglishWordsAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = ew_info()
        self.assertEqual(x['number'], 547)
        self.assertEqual(x['license'], 'Unlicense')
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = ew_tool(word='test')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_lookup(self):
        x = ew_tool(approved=True, word='empire')
        self.assertTrue(x['ok'], x.get('error'))
        self.assertTrue(x['result']['is_english'])
        self.assertGreater(x['result']['list_size'], 200000)
        y = ew_tool(approved=True, word='oktimasxyznotaword')
        self.assertFalse(y['result']['is_english'])


if __name__ == '__main__':
    unittest.main()
