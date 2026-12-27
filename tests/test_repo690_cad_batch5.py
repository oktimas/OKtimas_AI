# -*- coding: utf-8 -*-
"""Tests for CAD/CNC 690-list batch 5 adapters (2026-12-08).

Covers: repo #177 CoolProp, #108 UTide — sab packages project-local
`_pylibs/` mein installed aur LIVE-verified. Pattern follows
test_repo690_cad_batch4.py: info schema, approval gate, REAL functional
output, clean-fail. All computation LOCAL (no network, no LLM).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_177_coolprop import info as cp_info, tool_props as cp_tool
from brain.repo690_108_utide import info as ut_info, tool_fit as ut_tool


class CoolPropAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = cp_info()
        self.assertEqual(x['number'], 177)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = cp_tool(output='T', name='Water', state={'P': 101325, 'Q': 0})
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_water_boiling_point(self):
        # textbook value: 373.12 K at 1 atm
        x = cp_tool(approved=True, output='T', name='Water',
                    state={'P': 101325, 'Q': 0})
        self.assertTrue(x['ok'], x.get('error'))
        self.assertAlmostEqual(x['result']['value_SI'], 373.124, delta=0.5)

    def test_real_density(self):
        x = cp_tool(approved=True, output='D', name='Water',
                    state={'P': 101325, 'T': 300})
        self.assertTrue(x['ok'], x.get('error'))
        self.assertAlmostEqual(x['result']['value_SI'], 996.56, delta=1.5)

    def test_bad_state_fails_clean(self):
        x = cp_tool(approved=True, output='T', name='Water',
                    state={'P': 101325})
        self.assertFalse(x['ok'])
        self.assertIn('2', x['error'])


class UtideAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = ut_info()
        self.assertEqual(x['number'], 108)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = ut_tool(t=list(range(2000)), h=[0.0] * 2000)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_harmonic_fit(self):
        import math
        t = list(range(0, 24 * 60))  # hours
        h = [1.2 * math.sin(2 * math.pi * i / 12.4206)
             + 0.5 * math.sin(2 * math.pi * i / 12.0) for i in t]
        x = ut_tool(approved=True, t=t, h=h)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertIn('M2', r['constituents'])
        self.assertIn('S2', r['constituents'])
        amps = dict(zip(r['constituents'], r['amplitudes']))
        self.assertAlmostEqual(amps['M2'], 1.2, delta=0.05)
        self.assertAlmostEqual(amps['S2'], 0.5, delta=0.05)
        self.assertLess(r['reconstruct_max_err'], 0.05)

    def test_too_short_fails_clean(self):
        x = ut_tool(approved=True, t=list(range(5)), h=[0.0] * 5)
        self.assertFalse(x['ok'])
        self.assertIn('24', x['error'])


if __name__ == '__main__':
    unittest.main()
