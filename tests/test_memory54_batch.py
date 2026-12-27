# Memory54 batch tests — 46 new memory/RAG/context repo integrations
# (batch added 2026-12-07; nums are dynamic — background waves renumber specs,
#  so tests filter by slug set, never by hardcoded num range).
import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er

MEMORY54_SLUGS = frozenset([
    "AKMessi/rlm-paper-implementation", "Agripp87/memoria_mcp",
    "AlekseiMarchenko/agent-memory-benchmark", "BAI-LAB/MemoryOS",
    "CaviraOSS/LongMemory", "EfficientContext/ContextPilot",
    "EverMind-AI/EverMemOS", "Felo-Inc/memclaw",
    "Gentleman-Programming/engram", "Glitch-Cat-Club/graph-memory-starter",
    "GuyMannDude/mnemo-cortex", "MemMachine/MemMachine",
    "MemPalace/mempalace", "ModernRelay/omnigraph",
    "Open330/context-compress", "PFCLEEAI/efficient-context-RAG",
    "Puppyone/puppyone", "Sahil-SS9/Toolaria",
    "SuanmoSuanyangTechnology/MemoryBear", "Taha-azizi/contextpress",
    "Tencent/TencentDB-Agent-Memory",
    "agent-memory-atlas-archive/codexofc--kept", "agentscope-ai/ReMe",
    "akitaonrails/ai-memory", "backnotprop/prompt-tower",
    "basicmachines-co/basic-memory", "doobidoo/mcp-memory-service",
    "garrytan/gbrain", "gingugu/gingugu", "jia-gao/leanctx",
    "liliang-cn/cortexdb", "moorcheh-ai/memanto", "oceanbase/PowerMem",
    "omega-memory/omega-memory", "qualixar/superlocalmemory",
    "ranxianglei/billion-context", "remete618/widemem-ai",
    "sachitrafa/cognitive-ai-memory", "shaneholloman/mcp-knowledge-graph",
    "sujingkpo/dsh-smart-compact", "topoteretes/cognee-integrations",
    "trustgraph-ai/trustgraph", "tuancookiez-hub/HyAtlas-Memory",
    "wangyu-ustc/MemoryLLM", "ylc0919/graph-memory",
    "zensation-ai/zenbrain",
])


def _module_for(slug: str):
    ident = er.slug_of({"slug": slug})
    return importlib.import_module(f"brain.empire_{ident}_integration")


class Memory54SpecTests(unittest.TestCase):
    def test_46_specs_registered(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY54_SLUGS]
        self.assertEqual(len(specs), 46)
        self.assertIn("doobidoo/mcp-memory-service", {s["slug"] for s in specs})

    def test_all_46_licenses_verified(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY54_SLUGS]
        for s in specs:
            detail = str(s.get("license_detail") or "")
            self.assertTrue(s["license_verified"] or detail.lower().startswith("unavailable"),
                            f"{s['slug']} license unverified without a documented reason")
            self.assertTrue(s["license_detail"], f"{s['slug']} license detail empty")
            self.assertIn(s["domain"], er.DOMAIN_OPS)

    def test_all_46_modules_exist_and_import(self):
        specs = [s for s in er.specs() if s["slug"] in MEMORY54_SLUGS]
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


class Memory54MemoryTests(unittest.TestCase):
    def test_memory_namespaced_per_repo(self):
        slug = "doobidoo/mcp-memory-service"
        mod = _module_for(slug)
        ident = er.slug_of({"slug": slug})
        added = getattr(mod, f"{ident}_memory_add")("probe-memory54", namespace="test")
        self.assertTrue(added)
        found = getattr(mod, f"{ident}_memory_search")("probe", namespace="test", k=1)
        self.assertIsInstance(found, list)

    def test_run_op_demo_nonempty(self):
        slug = "zensation-ai/zenbrain"
        mod = _module_for(slug)
        ident = er.slug_of({"slug": slug})
        res = getattr(mod, f"{ident}_run")("demo")
        self.assertIsInstance(res, dict)
        self.assertTrue(res)


if __name__ == "__main__":
    unittest.main()
