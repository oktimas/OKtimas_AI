"""Offline tests — batch 12 (CopyDetect #597/600-list, OpenLEADR #304)."""
from __future__ import annotations

import unittest

from brain import copydetect_integration as cd
from brain import openleadr_integration as oadr

BASE = '''import math

def normalize(values):
    total = sum(values)
    if total == 0:
        return [0.0 for _ in values]
    return [v / total for v in values]

def distance(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

def main():
    data = [1, 2, 3]
    weights = normalize(data)
    print(weights, distance((0, 0), (3, 4)))

if __name__ == "__main__":
    main()
'''
NEAR = BASE.replace("normalize", "normalise").replace("weights", "w")
FAR = '''def hello():
    print("hi")

def other():
    return 42

def third(x):
    return x * 2

def fourth():
    return "text here"
'''


class CopyDetectTests(unittest.TestCase):
    def test_similarity_near(self) -> None:
        out = cd.similarity(BASE, NEAR)
        self.assertTrue(out["ok"], out)
        self.assertGreater(out["matched_tokens"], 50)
        self.assertGreater(out["average"], 0.5)

    def test_identical_high(self) -> None:
        out = cd.similarity(BASE, BASE)
        self.assertTrue(out["ok"], out)
        self.assertGreater(out["average"], 0.9)

    def test_different_low(self) -> None:
        out = cd.similarity(BASE, FAR)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["matched_tokens"], 0)

    def test_compare_many(self) -> None:
        out = cd.compare_many([
            {"name": "base", "code": BASE},
            {"name": "near", "code": NEAR},
            {"name": "far", "code": FAR},
        ])
        self.assertTrue(out["ok"], out)
        self.assertEqual(len(out["pairs"]), 3)
        self.assertEqual(out["pairs"][0]["first"], "base")
        self.assertEqual(out["pairs"][0]["second"], "near")

    def test_errors(self) -> None:
        self.assertFalse(cd.similarity(1, "x")["ok"])
        self.assertFalse(cd.compare_many([{"code": "x"}])["ok"])
        tiny = cd.similarity("x = 1", "y = 2")
        self.assertFalse(tiny["ok"])
        self.assertIn("too small", tiny["error"])


class OpenAdrTests(unittest.TestCase):
    def test_event(self) -> None:
        out = oadr.distribute_event("ven-1", "req-1", [
            {"event_id": "ev-1", "start": "2024-06-01T10:00:00Z",
             "duration": "PT2H",
             "signals": [{"name": "SIMPLE", "value": "0", "unit": "x"}]},
        ])
        self.assertTrue(out["ok"], out)
        payload = out["payload"]
        self.assertEqual(payload["type"], "oadrDistributeEvent")
        self.assertEqual(payload["venID"], "ven-1")
        self.assertEqual(payload["events"][0]["duration"], "PT2H")

    def test_event_validation(self) -> None:
        self.assertFalse(oadr.distribute_event("", "r", [])["ok"])
        self.assertFalse(oadr.distribute_event("v", "r", [])["ok"])
        self.assertFalse(oadr.distribute_event("v", "r", [{"start": "x"}])["ok"])
        self.assertFalse(oadr.distribute_event(
            "v", "r", [{"event_id": "e", "start": "x", "duration": "2 hours"}])["ok"])

    def test_roundtrip(self) -> None:
        built = oadr.distribute_event("ven-1", "req-1", [
            {"event_id": "ev-1", "start": "2024-06-01T10:00:00Z", "duration": "PT2H"},
        ])["payload"]
        parsed = oadr.parse_events(built)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["ven_id"], "ven-1")
        self.assertEqual(parsed["events"][0]["event_id"], "ev-1")
        self.assertFalse(oadr.parse_events("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(cd.info()["license"], "MIT")
        self.assertEqual(cd.info()["number"], 597)
        self.assertEqual(cd.info()["list"], "600")
        self.assertEqual(oadr.info()["license"], "Apache-2.0")


if __name__ == "__main__":
    unittest.main()
