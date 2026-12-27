# MemoryF batch tests — 28 naye F:-clone memory repo integrations
# (batch added 2026-12-09; nums dynamic hain — slug-set se filter karo).
import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er

MEMORYF_SLUGS = frozenset([
    "AgentBrainHQ/agentbrain-benchmarks",
    "HUST-AI-HYZ/MemoryAgentBench",
    "IAAR-Shanghai/Awesome-AI-Memory",
    "MarkusPfundstein/mcp-obsidian",
    "Mimir/mimir",
    "NirDiamant/Agent_Memory_Techniques",
    "SeokwonJung-Jay/MEME-public",
    "TeleAI-UAGI/Awesome-Agent-Memory",
    "TiMEM-AI/timem",
    "Wellux/awesome-agent-memory",
    "agentic-box/memora",
    "cumabozkurt/super-agent-memory",
    "getzep/zep",
    "hrrrb408/lm-memory",
    "letta-ai/letta",
    "mem0ai/mem0",
    "mnemoverse/mcp-memory-server",
    "plastic-labs/honcho",
    "plur-ai/plur",
    "runtimenoteslabs/memory-layer",
    "skynetcmd/m3-memory",
    "theprodsde/agent-memory-sdk",
    "tonydzi/Awesome-Agent-Memory",
    "topoteretes/awesome-ai-memory",
    "topoteretes/cognee",
    "vbfs/agent-memory-store",
    "vectorize-io/hindsight",
    "yantrikos/yantrikdb-server"
])


class MemoryFSpecTests(unittest.TestCase):
    def test_28_specs_registered(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORYF_SLUGS]
        self.assertEqual(len(specs), 28)

    def test_all_28_licenses_verified(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORYF_SLUGS]
        for s in specs:
            detail = str(s.get("license_detail") or "")
            self.assertTrue(s["license_verified"] or detail.lower().startswith("unavailable"),
                            f"{s['slug']} license unverified without a documented reason")
            self.assertTrue(s["license_detail"], f"{s['slug']} license detail empty")
            self.assertIn(s["domain"], er.DOMAIN_OPS)

    def test_all_28_modules_exist_and_import(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORYF_SLUGS]
        for s in specs:
            ident = er.slug_of(s)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            self.assertTrue(hasattr(mod, f"is_{ident}_available"), s["slug"])
            info = getattr(mod, f"{ident}_get_info")()
            self.assertEqual(info["slug"], s["slug"])
            # License may be unverifiable when the upstream repo is gone (404).
            # Then it must be documented as "unavailable: ..." (same rule as the spec test).
            self.assertTrue(info["license_verified"] or
                            str(info.get("license_detail", "")).lower().startswith("unavailable"),
                            s["slug"])


if __name__ == "__main__":
    unittest.main()
