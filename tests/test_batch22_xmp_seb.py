"""Offline tests — batch 22 (darktable XMP #541, Safe Exam Browser #589/#590)."""
from __future__ import annotations

import plistlib
import unittest

from brain import darktable_integration as dt
from brain import seb_integration as seb

XMP = """<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:xmp="http://ns.adobe.com/xap/1.0/"
    xmlns:darktable="http://darktable.sf.net/">
   <xmp:Rating>4</xmp:Rating>
   <xmp:Label>Red</xmp:Label>
   <darktable:history_end>3</darktable:history_end>
   <darktable:history>
     <rdf:Seq>
       <rdf:li rdf:parseType="Resource">
         <darktable:operation>colorin</darktable:operation>
       </rdf:li>
       <rdf:li rdf:parseType="Resource">
         <darktable:operation>exposure</darktable:operation>
       </rdf:li>
       <rdf:li rdf:parseType="Resource">
         <darktable:operation>denoiseprofile</darktable:operation>
       </rdf:li>
     </rdf:Seq>
   </darktable:history>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
"""

SEB_CONFIG = {
    "startURL": "https://exam.example.edu/start",
    "allowQuit": False,
    "URLFilterEnable": True,
    "URLFilterRules": [{"expression": "example.edu", "active": True}],
    "browserExamKey": "SUPERSECRETKEY",
    "configKey": "ALSO_SECRET",
    "originatorVersion": "3.6.0",
}


class DarktableTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = dt.parse_xmp(XMP)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rating"], 4)
        self.assertEqual(out["label"], "Red")
        self.assertEqual(out["history_end"], 3)
        self.assertEqual(out["operations"], ["colorin", "exposure", "denoiseprofile"])
        self.assertEqual(out["modules"], 3)

    def test_errors(self) -> None:
        self.assertFalse(dt.parse_xmp(42)["ok"])
        self.assertFalse(dt.parse_xmp("<not-xml")["ok"])


class SebTests(unittest.TestCase):
    def test_parse_config(self) -> None:
        raw = plistlib.dumps(SEB_CONFIG)
        out = seb.parse_config(raw)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["start_url"], "https://exam.example.edu/start")
        self.assertFalse(out["allow_quit"])
        self.assertTrue(out["url_filter_enabled"])
        self.assertEqual(out["url_filter_rules"], 1)
        self.assertTrue(out["has_browser_exam_key"])
        self.assertTrue(out["has_config_key"])
        self.assertEqual(out["originator_version"], "3.6.0")
        # secrets must never leak into the summary
        dumped = repr(out)
        self.assertNotIn("SUPERSECRETKEY", dumped)
        self.assertNotIn("ALSO_SECRET", dumped)

    def test_text_payload(self) -> None:
        out = seb.parse_config(plistlib.dumps({"startURL": "https://x"}).decode("utf-8"))
        self.assertEqual(out["start_url"], "https://x")

    def test_errors(self) -> None:
        self.assertFalse(seb.parse_config(123)["ok"])
        self.assertFalse(seb.parse_config(b"not a plist")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(dt.info()["license"], "GPL-3.0")
        self.assertEqual(seb.info()["license"], "MPL-2.0")
        self.assertEqual(seb.info()["numbers"], [589, 590])


if __name__ == "__main__":
    unittest.main()
