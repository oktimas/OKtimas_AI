"""Offline tests — batch 28 (Green Button #306, RAPID #307)."""
from __future__ import annotations

import unittest

from brain import greenbutton_integration as gb
from brain import rapid_integration as rapid

XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:espi="http://naesb.org/espi">
  <entry>
    <content>
      <espi:IntervalBlock>
        <espi:IntervalReading>
          <espi:timePeriod>
            <espi:start>1700000000</espi:start>
            <espi:duration>3600</espi:duration>
          </espi:timePeriod>
          <espi:value>1500</espi:value>
        </espi:IntervalReading>
        <espi:IntervalReading>
          <espi:timePeriod>
            <espi:start>1700003600</espi:start>
            <espi:duration>3600</espi:duration>
          </espi:timePeriod>
          <espi:value>2500</espi:value>
        </espi:IntervalReading>
      </espi:IntervalBlock>
    </content>
  </entry>
</feed>
"""

NAMELIST = """! RAPID namelist
&NLFORCING
  QIN_PATH = 'qin/',
  QIN_NC = 'qin.nc',
/
&NLROUTE
  ZS_PATH = 'zs/',
  ZS_NC = 'zs.nc',
  RIV_ROUTE = 1,
/
"""


class GreenButtonTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = gb.parse_usage(XML)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["readings"], 2)
        self.assertEqual(out["total"], 4000.0)
        self.assertEqual(out["min"], 1500.0)
        self.assertEqual(out["max"], 2500.0)
        self.assertEqual(out["first_start"], "1700000000")

    def test_errors(self) -> None:
        self.assertFalse(gb.parse_usage("<feed/>")["ok"])
        self.assertFalse(gb.parse_usage("not xml")["ok"])


class RapidTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = rapid.parse_namelist(NAMELIST)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["group_count"], 2)
        forcing = out["groups"]["nlforcing"]
        self.assertEqual(forcing["qin_path"], "qin/")
        self.assertEqual(forcing["qin_nc"], "qin.nc")
        route = out["groups"]["nlroute"]
        self.assertEqual(route["riv_route"], 1)
        self.assertIn("qin_path", out["keys"])

    def test_errors(self) -> None:
        self.assertFalse(rapid.parse_namelist("nothing here")["ok"])
        self.assertFalse(rapid.parse_namelist(None)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(gb.info()["license"], "Apache-2.0")
        self.assertIn("NOASSERTION", rapid.info()["license"])


if __name__ == "__main__":
    unittest.main()
