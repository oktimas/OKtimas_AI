# Memory104 batch tests — 8 naye memory repo integrations
# (batch added 2026-12-08; nums are dynamic — background waves renumber specs,
#  so tests filter by slug set, never by hardcoded num range).
import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er

MEMORY104_SLUGS = frozenset([
    "unibaseio/membase", "ECNU-SII/MIA", "ADaM-BJTU/MemAct",
    "Dicklesworthstone/cass_memory_system", "qhjqhj00/MemoBrain",
    "zjunlp/MemP", "Vk-thug/neuromem-sdk", "alibaizhanov/mengram",
])


class Memory104SpecTests(unittest.TestCase):
    def test_8_specs_registered(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY104_SLUGS]
        self.assertEqual(len(specs), 8)
        self.assertIn("unibaseio/membase", {s["slug"] for s in specs})

    def test_all_8_licenses_verified(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY104_SLUGS]
        for s in specs:
            detail = str(s.get("license_detail") or "")
            self.assertTrue(s["license_verified"] or detail.lower().startswith("unavailable"),
                            f"{s['slug']} license unverified without a documented reason")
            self.assertTrue(s["license_detail"], f"{s['slug']} license detail empty")
            self.assertIn(s["domain"], er.DOMAIN_OPS)

    def test_all_8_modules_exist_and_import(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY104_SLUGS]
        for s in specs:
            ident = er.slug_of(s)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            self.assertTrue(hasattr(mod, f"is_{ident}_available"), s["slug"])
            self.assertTrue(getattr(mod, f"is_{ident}_available")(), s["slug"])
            info = getattr(mod, f"{ident}_get_info")()
            self.assertEqual(info["slug"], s["slug"])
            # License may be unverifiable when the upstream repo is gone (404).
            # Then it must be documented as "unavailable: ..." (same rule as the spec test).
            self.assertTrue(info["license_verified"] or
                            str(info.get("license_detail", "")).lower().startswith("unavailable"),
                            s["slug"])


if __name__ == "__main__":
    unittest.main()
