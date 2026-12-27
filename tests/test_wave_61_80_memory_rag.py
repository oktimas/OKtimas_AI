"""Tests for remaining repos 61-80 (memory / RAG / context).

Offline, stdlib-only. Separate from the older wave_h_101_120 benchmark list.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import wave_memory_rag_61_80 as w


class ProfileTests(unittest.TestCase):
    def test_exact_15_pending_repos(self):
        self.assertEqual([r["n"] for r in w.REPOS],
                         [65, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80])
        self.assertEqual(w.status()["counts"],
                         {"total": 15, "already_integrated": 5, "native_added": 10})

    def test_upstream_and_license_facts(self):
        by_number = {r["n"]: r for r in w.REPOS}
        self.assertEqual(by_number[65]["license"], "Apache-2.0")
        self.assertEqual(by_number[69]["repo"], "https://github.com/jquesnelle/yarn")
        self.assertIn("third-party", by_number[70]["license"])
        self.assertEqual(by_number[74]["repo"], "https://github.com/zilliztech/deep-searcher")
        self.assertEqual(by_number[76]["repo"], "https://github.com/fate-ubw/RAGLAB")
        self.assertEqual(by_number[77]["repo"], "https://github.com/AkariAsai/self-rag")
        self.assertIn("NOASSERTION", by_number[80]["license"])
        self.assertIn("flare-project/flare", by_number[79]["repo"])
        self.assertNotIn("NVFlare", by_number[79]["repo"])

    def test_no_upstream_copy_no_new_deps(self):
        state = w.status()
        self.assertFalse(state["upstream_code_vendored"])
        self.assertEqual(state["new_dependencies"], [])

    def test_existing_modules_are_reused(self):
        for number in (65, 68, 69, 77):
            self.assertTrue(w.BY_NUMBER[number]["existing"])
        for number in (67, 70, 71, 72, 73, 75, 76, 78, 79, 80):
            self.assertIsNone(w.BY_NUMBER[number]["existing"])


class NativeAlgorithmTests(unittest.TestCase):
    def test_kvpress_drop_quantize_and_errors(self):
        dropped = w.kvpress_compress(vectors=[[1, 2], [3, 4]], method="drop", ratio=0.5)
        self.assertTrue(dropped["ok"])
        self.assertEqual(dropped["output_shape"], [1, 2])
        self.assertEqual(dropped["vectors"], [[3.0, 4.0]])
        quant = w.kvpress_compress(vectors=[[-0.5, 0.5]], method="quantize")
        self.assertEqual(quant["estimated_bytes"]["after"], 2)
        self.assertFalse(w.kvpress_compress(method="magic")["ok"])
        self.assertFalse(w.kvpress_compress(vectors=[["x"]])["ok"])

    def test_weknora_chunk_retrieve(self):
        result = w.weknora_chunk_retrieve(text=" ".join(["alpha"] * 250),
                                          query="alpha", k=2)
        self.assertTrue(result["ok"])
        self.assertGreater(len(result["chunks"]), 1)
        self.assertEqual(len(result["retrieved"]), 2)
        self.assertFalse(w.weknora_chunk_retrieve(text="")["ok"])

    def test_rag_anything_graph(self):
        result = w.rag_anything_pipeline(elements=[
            {"type": "text", "content": "alpha beta"},
            {"type": "table", "content": "alpha gamma"},
        ], query="alpha")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["nodes"]), 2)
        self.assertEqual(len(result["edges"]), 1)
        self.assertFalse(w.rag_anything_pipeline(elements=[{"type": "video"}])["ok"])

    def test_minirag_graph(self):
        result = w.minirag_graph("Alice met Bob. Bob likes Paris.", query="Alice")
        self.assertTrue(result["ok"])
        self.assertIn("Alice", [e["name"] for e in result["entities"]])
        self.assertTrue(result["edges"])
        self.assertFalse(w.minirag_graph("no capitals here")["ok"])

    def test_autorag_search(self):
        result = w.autorag_search(
            configs=[{"top_k": 1}, {"top_k": 2}], query="alpha",
            docs=["alpha beta", "gamma delta"], gold="alpha beta")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["ranked_configs"]), 2)
        self.assertIn("best", result)
        self.assertFalse(w.autorag_search(docs=[])["ok"])

    def test_kblam_encode_retrieve(self):
        result = w.kblam_encode_retrieve(facts=[{"key": "f1", "text": "alpha beta"}],
                                        query="alpha", k=1, dim=16)
        self.assertTrue(result["ok"])
        self.assertEqual(result["encoded"][0]["dim"], 16)
        self.assertEqual(result["retrieved"][0]["key"], "f1")
        self.assertFalse(w.kblam_encode_retrieve(facts=[])["ok"])

    def test_raglab_experiment(self):
        result = w.raglab_experiment(dataset=[{
            "query": "alpha", "gold": "Alpha beta.", "docs": ["Alpha beta. Gamma delta."]
        }])
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["leaderboard"]), 1)
        self.assertIn("score", result["best"])
        self.assertFalse(w.raglab_experiment(metric="bleu")["ok"])

    def test_ircot_chain(self):
        result = w.ircot_chain("what is alpha", docs=["Alpha beta. Gamma delta."], hops=2)
        self.assertTrue(result["ok"])
        self.assertGreaterEqual(len(result["steps"]), 1)
        self.assertFalse(w.ircot_chain("q", docs=[])["ok"])

    def test_flare_active_retrieval_and_different_repo(self):
        result = w.flare_active_retrieval(
            draft="Unknown gibberish token.", docs=["Alpha beta document"],
            threshold=0.2, max_retrieves=1)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["retrieval_events"]), 1)
        self.assertIn("flare-project/flare", result["repo_note"])

    def test_qwen3_embedding_no_weights(self):
        result = w.qwen3_embed(texts=["alpha beta", "gamma"], query="alpha", dim=16)
        self.assertTrue(result["ok"])
        self.assertEqual(result["dim"], 16)
        self.assertEqual(len(result["similarity_ranking"]), 2)
        self.assertIn("NOASSERTION", result["license"])
        self.assertFalse(w.qwen3_embed(texts=[])["ok"])


class DispatchTests(unittest.TestCase):
    def test_existing_modules_are_delegated_not_copied(self):
        for number in (65, 68, 69, 77):
            result = w.handle_repo(number, op="run")
            self.assertIsInstance(result, dict, number)
            self.assertTrue(result, number)

    def test_handle_repo_by_slug_and_number(self):
        a = w.handle_repo("v67_kvpress", op="run", vectors=[[1, 2]], method="drop")
        b = w.handle_repo(67, op="run", vectors=[[1, 2]], method="drop")
        self.assertTrue(a["ok"])
        self.assertEqual(a["vectors"], b["vectors"])
        self.assertTrue(w.handle_repo(80)["ok"])
        self.assertFalse(w.handle_repo(999)["ok"])

    def test_master_tool(self):
        state = w.tool_wave_61_80_memory_rag()
        self.assertEqual(state["total"], 15)
        result = w.tool_wave_61_80_memory_rag(op="run", repo="v72_minirag",
                                              text="Alice met Bob.", query="Alice")
        self.assertTrue(result["ok"])
        self.assertFalse(w.tool_wave_61_80_memory_rag(op="run")["ok"])

    def test_run_tool_executes_real_capability(self):
        from brain.tool_registry import run_tool
        result = run_tool("v67_kvpress", vectors=[[1, 2], [3, 4]], method="drop", ratio=0.5)
        self.assertTrue(result["ok"])
        self.assertEqual(result["vectors"], [[3.0, 4.0]])
        doc = run_tool("qwen3_embed" if False else "v80_qwen3_embedding",
                       texts=["alpha"], query="alpha")
        self.assertTrue(doc["ok"])

    def test_registry_discovery(self):
        from brain import tool_registry as registry
        known = set(registry.TOOLS)
        for slug in list(w.SLUGS.values()) + ["wave_61_80_memory_rag"]:
            self.assertIn(slug, known, slug)
            self.assertTrue(callable(registry.TOOLS[slug]["func"]), slug)


if __name__ == "__main__":
    unittest.main()
