# -*- coding: utf-8 -*-
"""Tests for CAD/CNC 690-list batch adapters (2026-12-07).

Covers: repo #361 hijri-converter, #89 salabim, #90 Ciw.
Pattern follows tests/test_repo684_588_holidays.py: info schema,
approval gate, aur REAL functional output (jab package installed ho).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_361_hijridate import info as hijri_info, tool_convert as hijri_tool
from brain.repo690_89_salabim import info as salabim_info, tool_simulate_station as salabim_tool
from brain.repo690_90_ciw import info as ciw_info, tool_simulate_queue as ciw_tool


class HijridateAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = hijri_info()
        self.assertEqual(x['number'], 361)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])
        self.assertEqual(len(x['native_tools']), 2)

    def test_gate_blocks_without_approval(self):
        x = hijri_tool()
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_conversion_roundtrip(self):
        x = hijri_tool(approved=True, date='2026-12-07')
        self.assertTrue(x['ok'])
        h = x['result']['hijri']
        self.assertEqual(h, '1448-06-27')
        back = hijri_tool(approved=True, hijri=h)
        self.assertTrue(back['ok'])
        self.assertEqual(back['result']['gregorian'], '2026-12-07')


class SalabimAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = salabim_info()
        self.assertEqual(x['number'], 89)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = salabim_tool()
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_simulation_deterministic(self):
        a = salabim_tool(approved=True, seed=42)
        self.assertTrue(a['ok'], a.get('error'))
        res = a['result']
        self.assertEqual(res['items_created'], 100)
        self.assertGreaterEqual(res['mean_waiting_time'], 0)
        self.assertEqual(res['items_still_waiting'], 0)
        b = salabim_tool(approved=True, seed=42)
        self.assertEqual(res, b['result'], 'same seed -> same result (reproducible)')


class CiwAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = ciw_info()
        self.assertEqual(x['number'], 90)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = ciw_tool()
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_simulation_deterministic(self):
        a = ciw_tool(approved=True, seed=42)
        self.assertTrue(a['ok'], a.get('error'))
        res = a['result']
        self.assertGreater(res['customers_served'], 1000)
        self.assertLess(res['server_utilization'], 1.0)
        b = ciw_tool(approved=True, seed=42)
        self.assertEqual(res, b['result'], 'same seed -> same result (reproducible)')


if __name__ == '__main__':
    unittest.main()
