# -*- coding: utf-8 -*-
"""Tests for CAD/CNC 690-list batch 4 adapters (2026-12-08).

Covers: repo #55 skidl, #62 opcua-asyncio, #91 PyJobShop, #93 pyais,
#133 py-ecomplexity — sab packages project-local `_pylibs/` mein
installed aur LIVE-verified. Pattern follows test_repo690_cad_batch.py:
info schema, approval gate, REAL functional output, clean-fail.

All computation LOCAL (no network, no LLM); gate consistency maintained.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_55_skidl import info as sk_info, tool_build_circuit as sk_tool
from brain.repo690_62_opcua_asyncio import info as opc_info, tool_server_info as opc_tool
from brain.repo690_91_pyjobshop import info as pj_info, tool_solve_flowshop as pj_tool
from brain.repo690_93_pyais import info as ais_info, tool_decode as ais_tool
from brain.repo690_133_py_ecomplexity import info as ec_info, tool_compute as ec_tool


class SkidlAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = sk_info()
        self.assertEqual(x['number'], 55)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])
        self.assertTrue(x['approval_required'])

    def test_gate_blocks_without_approval(self):
        x = sk_tool(resistors=2)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_circuit_build(self):
        x = sk_tool(approved=True, resistors=3)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertEqual(r['parts'], 3)
        self.assertEqual(r['pins'], 6)
        self.assertEqual(len(r['nets']), 4)

    def test_invalid_input_fails_clean(self):
        x = sk_tool(approved=True, resistors='not-a-number')
        self.assertFalse(x['ok'])


class OpcuaAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = opc_info()
        self.assertEqual(x['number'], 62)
        self.assertEqual(x['license'], 'LGPL-3.0')
        self.assertIn('adapter-only', x['license_note'])
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = opc_tool()
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_server_object_local_only(self):
        x = opc_tool(approved=True)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertFalse(r['bound'])
        self.assertIn('no socket bound', r['note'])


class PyJobShopAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = pj_info()
        self.assertEqual(x['number'], 91)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = pj_tool(durations=(3, 2))
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_solve_optimal(self):
        x = pj_tool(approved=True, durations=(3, 2), time_limit=5)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertEqual(r['tasks'], 2)
        self.assertEqual(r['makespan'], 5.0)

    def test_invalid_durations_fail_clean(self):
        x = pj_tool(approved=True, durations='bad')
        self.assertFalse(x['ok'])


class PyaisAdapterTests(unittest.TestCase):
    def test_info_schema(self):
        x = ais_info()
        self.assertEqual(x['number'], 93)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = ais_tool(sentence='!AIVDM,1,1,,A,13HOI:0P0000VOHLCnMQK7v085>,0*05')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_decode(self):
        x = ais_tool(approved=True,
                     sentence='!AIVDM,1,1,,A,13HOI:0P0000VOHLCnMQK7v085>,0*05')
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertEqual(r['mmsi'], 227006760)
        self.assertEqual(r['msg_type'], 1)

    def test_invalid_sentence_fails_clean(self):
        x = ais_tool(approved=True, sentence='garbage')
        self.assertFalse(x['ok'])


class EcomplexityAdapterTests(unittest.TestCase):
    ROWS = [{'time': 2000, 'loc': 'c%d' % i, 'prod': 'p%d' % j,
             'val': float(v)}
            for i, rv in enumerate([
                [1, 1, 1, 1, 1, 0, 0, 0, 0, 0],
                [1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
                [1, 1, 0, 1, 0, 1, 0, 0, 0, 0],
                [0, 0, 1, 1, 0, 0, 1, 1, 0, 0],
                [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
                [0, 0, 0, 1, 0, 1, 1, 0, 1, 0],
                [0, 0, 0, 0, 1, 0, 0, 1, 1, 1],
                [0, 0, 0, 0, 0, 1, 0, 1, 1, 1]])
            for j, v in enumerate(rv)]

    def test_info_schema(self):
        x = ec_info()
        self.assertEqual(x['number'], 133)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['package_available'])

    def test_gate_blocks_without_approval(self):
        x = ec_tool(rows=self.ROWS)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_real_eci_pci(self):
        x = ec_tool(approved=True, rows=self.ROWS)
        self.assertTrue(x['ok'], x.get('error'))
        r = x['result']
        self.assertEqual(r['rows_in'], 80)
        self.assertEqual(r['rows_out'], 80)
        sample = r['sample'][0]
        self.assertIn('eci', sample)
        self.assertIn('pci', sample)

    def test_bad_rows_fail_clean(self):
        x = ec_tool(approved=True, rows=[])
        self.assertFalse(x['ok'])
        self.assertIn('non-empty', x['error'])


if __name__ == '__main__':
    unittest.main()
