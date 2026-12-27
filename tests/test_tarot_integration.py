# -*- coding: utf-8 -*-
"""Tests for the native Tarot Notes integration (daman-ovo-0404/tarot-skill).

Covers: installed skill tree, license notice, real draw/prepare/reveal/replay
engine, deterministic seed vectors, all 6 spreads, visual deck verification,
skill_hub discovery and registry tool wiring.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import tarot_integration as tarot


class TarotSkillFilesTests(unittest.TestCase):
    def test_skill_installed_with_license_and_notices(self):
        d = tarot.skill_dir()
        self.assertTrue((d / "SKILL.md").is_file())
        self.assertTrue((d / "LICENSE").is_file())
        self.assertTrue((d / "README.md").is_file())
        lic = (d / "LICENSE").read_text(encoding="utf-8", errors="replace")
        self.assertIn("MIT + NO CLAUDE", lic)
        self.assertIn("Excluded Party", lic)
        art = d / "assets" / "deck-v0.1" / "ARTWORK.md"
        self.assertTrue(art.is_file())
        self.assertIn("Artwork notice", art.read_text(encoding="utf-8", errors="replace"))

    def test_skill_frontmatter_and_deck(self):
        d = tarot.skill_dir()
        head = (d / "SKILL.md").read_text(encoding="utf-8", errors="replace")[:300]
        self.assertIn("name: tarot", head)
        deck = d / "assets" / "deck-v0.1"
        jpgs = list(deck.glob("*.jpg"))
        self.assertEqual(len(jpgs), 78)
        manifest = json.loads((deck / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["cards"]), 78)

    def test_info_and_spreads(self):
        info = tarot.tarot_run("info")
        self.assertTrue(info["ok"])
        self.assertEqual(info["upstream"], "https://github.com/daman-ovo-0404/tarot-skill")
        self.assertIn("MITNC-1.0", info["license"])
        self.assertEqual(info["card_count"], 78)
        self.assertEqual(info["spread_count"], 6)
        self.assertFalse(info["network"])

        sp = tarot.tarot_run("spreads")["spreads"]
        expected = {"single": 1, "three": 3, "diamond": 5, "moon": 4,
                    "horseshoe": 7, "celtic": 10}
        self.assertEqual({k: v["count"] for k, v in sp.items()}, expected)
        self.assertEqual(sp["three"]["positions"], ["过去", "现在", "未来"])
        self.assertEqual(sp["three"]["name"], "三牌阵")

    def test_cards_78_unique(self):
        res = tarot.tarot_run("cards")
        self.assertTrue(res["ok"])
        self.assertEqual(res["count"], 78)
        self.assertEqual(len(set(res["cards"])), 78)


class TarotEngineTests(unittest.TestCase):
    def test_upstream_legacy_vector_reproduced(self):
        # Upstream known vector: draw_cards("three", "事业", 123, "night")
        res = tarot.tarot_run("draw", spread="three", question="事业", seed=123,
                              mode="", time_factor="night", deck="text")
        self.assertTrue(res["ok"], res.get("error"))
        cards = [c["card"] for c in res["result"]["cards"]]
        self.assertEqual(cards, ["女皇", "太阳", "星币七"])
        self.assertEqual(res["result"]["seed"], 123)
        self.assertEqual(res["result"]["time_factor"], "night")
        self.assertNotIn("mode", res["result"])

    def test_uniform_draw_contract_and_determinism(self):
        a = tarot.tarot_run("draw", spread="three", question="direction",
                            seed=42, mode="uniform", time_factor="morning",
                            deck="text")
        b = tarot.tarot_run("draw", spread="three", question="direction",
                            seed=42, mode="uniform", time_factor="morning",
                            deck="text")
        self.assertTrue(a["ok"], a.get("error"))
        self.assertEqual(a["result"], b["result"])
        cards = a["result"]["cards"]
        self.assertEqual(len(cards), 3)
        self.assertEqual(len({c["card"] for c in cards}), 3)
        self.assertEqual(a["result"]["mode"], "uniform")
        self.assertEqual([c["position"] for c in cards], ["过去", "现在", "未来"])
        for c in cards:
            self.assertIn(c["orientation"], ("正位", "逆位"))

    def test_all_spreads_draw_expected_counts(self):
        for spread, count in (("single", 1), ("three", 3), ("diamond", 5),
                              ("moon", 4), ("horseshoe", 7), ("celtic", 10)):
            res = tarot.tarot_run("draw", spread=spread, seed=11, mode="uniform",
                                  time_factor="afternoon", deck="text")
            self.assertTrue(res["ok"], (spread, res.get("error")))
            self.assertEqual(len(res["result"]["cards"]), count, spread)
            self.assertEqual(len({c["card"] for c in res["result"]["cards"]}),
                             count, spread)

    def test_visual_deck_verifies_artwork_and_url(self):
        res = tarot.tarot_run("draw", spread="three", seed=7, mode="uniform",
                              time_factor="night", deck="visual")
        self.assertTrue(res["ok"], res.get("error"))
        result = res["result"]
        self.assertEqual(result.get("deck"), "deck-v0.1")
        self.assertTrue(result.get("spread_url", "").startswith(
            "https://tarot-notes.pages.dev/#v1/three/"))
        for c in result["cards"]:
            img = c.get("image")
            self.assertIsNotNone(img, c)
            self.assertTrue(Path(img["path"]).is_file())
            self.assertIn(img["rotation_degrees"], (0, 180))

    def test_invalid_inputs_return_honest_errors(self):
        self.assertFalse(tarot.tarot_run("draw", spread="nope")["ok"])
        self.assertFalse(tarot.tarot_run("draw", spread="three", mode="weird")["ok"])
        self.assertFalse(tarot.tarot_run("draw", spread="three", time_factor="dawn")["ok"])
        self.assertFalse(tarot.tarot_run("unknown-op")["ok"])
        self.assertFalse(tarot.tarot_run("reveal", commitment="not-a-hash", picks="1")["ok"])


class TarotSelfDrawTests(unittest.TestCase):
    def test_prepare_reveal_replay_roundtrip(self):
        prep = tarot.tarot_run("prepare", spread="three")
        self.assertTrue(prep["ok"], prep.get("error"))
        receipt = prep["receipt"]
        commitment = receipt["commitment"]
        self.assertEqual(len(commitment), 64)
        self.assertEqual(receipt["count"], 3)
        self.assertEqual(receipt["positions"], ["过去", "现在", "未来"])
        self.assertNotIn("seed", receipt)  # seed stays hidden until reveal
        state_file = Path(tempfile.gettempdir()) / ("tarot-pick-v1-%s.json" % commitment)
        self.assertTrue(state_file.is_file())
        self.addCleanup(lambda: state_file.unlink() if state_file.exists() else None)

        rev = tarot.tarot_run("reveal", commitment=commitment, picks="17,3,52",
                              question="test", deck="text")
        self.assertTrue(rev["ok"], rev.get("error"))
        result = rev["result"]
        self.assertEqual(result["picks"], [17, 3, 52])
        self.assertEqual(len(result["cards"]), 3)
        self.assertFalse(state_file.exists(), "session blob must be consumed on reveal")
        self.assertIn("seed", result)
        self.assertIn("time_factor", result)

        rep = tarot.tarot_run("replay", spread="three", seed=result["seed"],
                              time_factor=result["time_factor"],
                              commitment=commitment, picks="17,3,52",
                              question="test", deck="text")
        self.assertTrue(rep["ok"], rep.get("error"))
        self.assertEqual([c["card"] for c in rep["result"]["cards"]],
                         [c["card"] for c in result["cards"]])
        self.assertEqual([c["orientation"] for c in rep["result"]["cards"]],
                         [c["orientation"] for c in result["cards"]])

        again = tarot.tarot_run("reveal", commitment=commitment, picks="17,3,52")
        self.assertFalse(again["ok"])
        self.assertIn("Session unavailable", again["error"])

    def test_reveal_rejects_bad_picks(self):
        prep = tarot.tarot_run("prepare", spread="three")
        commitment = prep["receipt"]["commitment"]
        state_file = Path(tempfile.gettempdir()) / ("tarot-pick-v1-%s.json" % commitment)
        self.addCleanup(lambda: state_file.unlink() if state_file.exists() else None)

        dup = tarot.tarot_run("reveal", commitment=commitment, picks="17,17,3")
        self.assertFalse(dup["ok"])
        self.assertIn("distinct", dup["error"])

        short = tarot.tarot_run("reveal", commitment=commitment, picks="17,3")
        self.assertFalse(short["ok"])

        oob = tarot.tarot_run("reveal", commitment=commitment, picks="17,3,99")
        self.assertFalse(oob["ok"])


class TarotDiscoveryTests(unittest.TestCase):
    def test_skill_hub_indexes_tarot(self):
        from brain import skill_hub

        skill_hub.invalidate()
        hits = skill_hub.search("tarot", limit=10)
        names = [str(h.get("name", "")).lower() for h in hits]
        self.assertIn("tarot", names, names)

    def test_registry_tool_is_discoverable_and_parses(self):
        from brain import tool_registry as tr

        self.assertIn("tarot", tr.TOOLS)
        spec = tr.TOOLS["tarot"]
        self.assertIn("op", spec["params"])
        raw = tr.run_tool("tarot", op="info")
        if not isinstance(raw, str):
            raw = json.dumps(raw)
        parsed = json.loads(raw)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["card_count"], 78)


if __name__ == "__main__":
    unittest.main()
