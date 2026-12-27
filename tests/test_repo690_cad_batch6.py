# -*- coding: utf-8 -*-
"""Tests for CAD/CNC 690-list batch 6 adapters (2026-12-08).

Covers: repo #115 OpenMDAO, #178 thermo — packages project-local
`_pylibs/` mein installed aur LIVE-verified. Pattern follows
test_repo690_cad_batch5.py: info schema, approval gate, REAL functional
output, clean-fail. All computation LOCAL (no network, no LLM).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_115_openmdao import info as om_info, tool_minimize as om_tool
from brain.repo690_178_thermo import info as th_info, tool_chemical_props as th_tool


class OpenmdaoAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = om_info()
        self.assertEqual(x['number'], 115)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['package_available'])
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = om_tool()
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_optimization(self):
        # known optimum ~ x=5.333, y=-4.667, f=-12.333
        x = om_tool(approved=True)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertAlmostEqual(r['f'], -12.3333, delta=0.01)
        self.assertAlmostEqual(r['x'], 5.333, delta=0.01)
        self.assertAlmostEqual(r['y'], -4.667, delta=0.01)


class ThermoAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = th_info()
        self.assertEqual(x['number'], 178)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = th_tool(name='water')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_water_props(self):
        # cross-verified with CoolProp: rho@300K = 996.56 kg/m3
        x = th_tool(approved=True, name='water', T=300)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertAlmostEqual(r['rho'], 996.56, delta=1.5)
        self.assertIn('l', r['phase'].lower())  # liquid

    def test_bad_chemical_fails_clean(self):
        x = th_tool(approved=True, name='not-a-real-chemical-xyz')
        self.assertFalse(x['ok'])


if __name__ == '__main__':
    unittest.main()
