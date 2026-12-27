"""FAISS layer tests — MIT native port (repo #30).

Verifies the ANN engine end-to-end: exact Flat parity with brute force,
IVF/HNSW recall on clustered data, PQ compression + ADC error, JSON
persistence for every index kind, metadata filtering, range search,
deterministic k-means and the hash-chained audit.
"""
import json
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import faiss_layer as F


def clustered(n=200, dim=8, clusters=4, sigma=0.12, seed=7):
    rng = random.Random(seed)
    centers = [[rng.uniform(-1, 1) for _ in range(dim)]
               for _ in range(clusters)]
    vectors, ids = [], []
    for i in range(n):
        c = centers[i % clusters]
        vectors.append([c[j] + rng.gauss(0, sigma) for j in range(dim)])
        ids.append(f"p{i:04d}")
    return vectors, ids, centers


def recall(index, truths, k=5):
    hit = 0.0
    for q, truth in truths:
        got = {i for i, _ in index.search(q, k)}
        hit += len(got & truth) / max(1, len(truth))
    return hit / max(1, len(truths))


class FaissLayerTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        p = patch.dict(os.environ, {
            "OKTIMAS_FAISS_STATE": str(root / "state.json"),
            "OKTIMAS_FAISS_AUDIT": str(root / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)


class VectorMathTests(FaissLayerTestCase):
    def test_as_vector_formats(self):
        self.assertEqual(F.as_vector([1, 2.5]), [1.0, 2.5])
        self.assertEqual(F.as_vector("1, 2,3"), [1.0, 2.0, 3.0])
        self.assertEqual(F.as_vector("[4, 5]"), [4.0, 5.0])
        self.assertEqual(F.as_vector(""), [])

    def test_as_vector_rejects_garbage(self):
        with self.assertRaises(ValueError):
            F.as_vector("1,two,3")
        with self.assertRaises(ValueError):
            F.as_vector([float("nan")])

    def test_metrics(self):
        a, b = [1.0, 0.0], [1.0, 0.0]
        self.assertAlmostEqual(F.l2sq(a, b), 0.0)
        self.assertAlmostEqual(F.dot(a, b), 1.0)
        self.assertAlmostEqual(F.score("cosine", a, b), 1.0)
        self.assertAlmostEqual(F.score("cosine", [1, 0], [0, 1]), 0.0)

    def test_metric_validation(self):
        with self.assertRaises(ValueError):
            F.IndexFlat(4, "manhattan")

    def test_dim_validation(self):
        with self.assertRaises(ValueError):
            F.IndexFlat(0)
        with self.assertRaises(ValueError):
            F.IndexFlat(F.MAX_DIM + 1)

    def test_topk_tie_break_is_stable(self):
        rows = [("b", 0.0), ("a", 0.0), ("c", 0.0)]
        self.assertEqual([r[0] for r in F.top_k(rows, 3, "l2")], ["a", "b", "c"])


class KMeansTests(FaissLayerTestCase):
    def test_deterministic_same_seed(self):
        vectors, _, _ = clustered(n=60, dim=4, clusters=3)
        c1, a1 = F.kmeans(vectors, 3, seed=42)
        c2, a2 = F.kmeans(vectors, 3, seed=42)
        self.assertEqual(c1, c2)
        self.assertEqual(a1, a2)

    def test_k_clamped_to_n(self):
        centroids, assign = F.kmeans([[0.0, 1.0], [1.0, 0.0]], 9)
        self.assertEqual(len(centroids), 2)
        self.assertEqual(sorted(assign), [0, 1])

    def test_empty_input(self):
        self.assertEqual(F.kmeans([], 4), ([], []))


class FlatIndexTests(FaissLayerTestCase):
    def test_exact_parity_with_brute_force(self):
        vectors, ids, _ = clustered(n=80, dim=6)
        index = F.IndexFlat(6, "l2")
        index.add(vectors, ids)
        q = vectors[3]
        expected = sorted(((ids[p], F.l2sq(q, v)) for p, v in enumerate(vectors)),
                          key=lambda r: (r[1], r[0]))[:5]
        self.assertEqual(index.search(q, 5), expected)

    def test_cosine_ranks_similar_first(self):
        index = F.IndexFlat(2, "cosine")
        index.add([[1, 0], [0.9, 0.1], [0, 1], [-1, 0]],
                  ["east", "near", "north", "west"])
        rows = index.search([1, 0], 4)
        self.assertEqual(rows[0][0], "east")
        self.assertEqual(rows[-1][0], "west")

    def test_dimension_mismatch_rejected(self):
        index = F.IndexFlat(3)
        with self.assertRaises(ValueError):
            index.add([[1, 2]], ["x"])

    def test_query_dimension_mismatch_rejected(self):
        index = F.IndexFlat(3)
        index.add([[1, 2, 3]], ["x"])
        with self.assertRaises(ValueError):
            index.search([1, 2], 1)

    def test_duplicate_id_updates_vector(self):
        index = F.IndexFlat(2)
        index.add([[0, 0]], ["a"])
        index.add([[5, 5]], ["a"])
        self.assertEqual(index.ntotal, 1)
        self.assertEqual(index.reconstruct("a"), [5.0, 5.0])

    def test_remove_and_reconstruct(self):
        index = F.IndexFlat(2)
        index.add([[0, 0], [1, 1], [2, 2]], ["a", "b", "c"])
        self.assertEqual(index.remove(["b"]), 1)
        self.assertEqual(index.ntotal, 2)
        self.assertIsNone(index.reconstruct("b"))

    def test_metadata_filter(self):
        index = F.IndexFlat(2)
        index.add([[0, 0], [1, 0], [2, 0]], ["a", "b", "c"],
                  [{"lang": "py"}, {"lang": "js"}, {"lang": "py"}])
        rows = index.search([0, 0], 3, {"lang": "py"})
        self.assertEqual([r[0] for r in rows], ["a", "c"])

    def test_filter_list_membership(self):
        index = F.IndexFlat(2)
        index.add([[0, 0], [1, 0], [2, 0]], ["a", "b", "c"],
                  [{"tag": 1}, {"tag": 2}, {"tag": 3}])
        rows = index.search([0, 0], 3, {"tag": [1, 3]})
        self.assertEqual(sorted(r[0] for r in rows), ["a", "c"])

    def test_range_search(self):
        index = F.IndexFlat(2, "l2")
        index.add([[0, 0], [1, 0], [5, 5]], ["a", "b", "c"])
        rows = index.range_search([0, 0], 1.5)
        self.assertEqual([r[0] for r in rows], ["a", "b"])

    def test_empty_index_search(self):
        self.assertEqual(F.IndexFlat(4).search([0, 0, 0, 0], 3), [])


class IvfIndexTests(FaissLayerTestCase):
    def test_train_sets_centroids(self):
        vectors, _, _ = clustered(n=60, dim=4)
        index = F.IndexIVFFlat(4, nlist=4)
        self.assertFalse(index.is_trained)
        info = index.train(vectors)
        self.assertTrue(index.is_trained)
        self.assertEqual(info["nlist"], 4)

    def test_auto_train_on_first_add(self):
        vectors, ids, _ = clustered(n=40, dim=4)
        index = F.IndexIVFFlat(4, nlist=4)
        index.add(vectors, ids)
        self.assertTrue(index.is_trained)
        self.assertEqual(index.ntotal, 40)

    def test_recall_against_flat(self):
        vectors, ids, centers = clustered(n=240, dim=8, clusters=6)
        flat = F.IndexFlat(8, "l2")
        flat.add(vectors, ids)
        truths = [(c, {i for i, _ in flat.search(c, 5)}) for c in centers]
        ivf = F.IndexIVFFlat(8, nlist=6, nprobe=2)
        ivf.train(vectors)
        ivf.add(vectors, ids)
        self.assertGreaterEqual(recall(ivf, truths), 0.85)

    def test_nprobe_is_clamped(self):
        index = F.IndexIVFFlat(4, nlist=4, nprobe=99)
        self.assertEqual(index.nprobe, 4)

    def test_stats_expose_list_metadata(self):
        vectors, ids, _ = clustered(n=30, dim=4)
        index = F.IndexIVFFlat(4, nlist=4, nprobe=2)
        index.add(vectors, ids)
        stats = index.stats()
        self.assertEqual(stats["nlist"], 4)
        self.assertEqual(stats["ntotal"], 30)

    def test_remove_keeps_assignments_aligned(self):
        vectors, ids, _ = clustered(n=20, dim=4)
        index = F.IndexIVFFlat(4, nlist=4)
        index.add(vectors, ids)
        index.remove([ids[0], ids[1]])
        self.assertEqual(len(index.assign), len(index.flat.ids))
        self.assertEqual(index.ntotal, 18)


class HnswIndexTests(FaissLayerTestCase):
    def test_recall_against_flat(self):
        vectors, ids, centers = clustered(n=240, dim=8, clusters=6)
        flat = F.IndexFlat(8, "l2")
        flat.add(vectors, ids)
        truths = [(c, {i for i, _ in flat.search(c, 5)}) for c in centers]
        hnsw = F.IndexHNSWFlat(8, M=8, ef_construction=64, ef_search=64)
        hnsw.add(vectors, ids)
        self.assertGreaterEqual(recall(hnsw, truths), 0.85)

    def test_graph_has_layers_and_edges(self):
        vectors, ids, _ = clustered(n=80, dim=6)
        hnsw = F.IndexHNSWFlat(6, M=6, ef_construction=32, ef_search=24)
        hnsw.add(vectors, ids)
        stats = hnsw.stats()
        self.assertGreaterEqual(stats["layers"], 1)
        self.assertGreater(stats["edges"], 0)
        self.assertTrue(hnsw.entry)

    def test_cosine_metric_search(self):
        hnsw = F.IndexHNSWFlat(2, M=4, metric="cosine")
        hnsw.add([[1, 0], [0.95, 0.05], [0, 1], [-1, 0]],
                 ["east", "near", "north", "west"])
        self.assertEqual(hnsw.search([1, 0], 3)[0][0], "east")

    def test_metadata_filter(self):
        vectors, ids, _ = clustered(n=60, dim=4)
        metas = [{"grp": "a" if p % 2 == 0 else "b"} for p in range(len(ids))]
        hnsw = F.IndexHNSWFlat(4, M=4, ef_search=32)
        hnsw.add(vectors, ids, metas)
        rows = hnsw.search(vectors[0], 5, {"grp": "a"})
        self.assertTrue(rows)
        self.assertTrue(all(hnsw.meta[hnsw.ids.index(i)]["grp"] == "a"
                            for i, _ in rows))

    def test_remove_updates_entry_point(self):
        vectors, ids, _ = clustered(n=20, dim=4)
        hnsw = F.IndexHNSWFlat(4, M=4)
        hnsw.add(vectors, ids)
        entry = hnsw.entry
        hnsw.remove([entry])
        self.assertNotEqual(hnsw.entry, entry)
        self.assertEqual(hnsw.ntotal, 19)
        self.assertTrue(hnsw.search(vectors[5], 3))

    def test_duplicate_ids_in_batch_rejected(self):
        hnsw = F.IndexHNSWFlat(2)
        with self.assertRaises(ValueError):
            hnsw.add([[0, 0], [1, 1]], ["dup", "dup"])


class PqIndexTests(FaissLayerTestCase):
    def test_pq_dimension_split(self):
        pq = F.ProductQuantizer(12, m=4, nbits=4)
        self.assertEqual(pq.m, 4)
        self.assertEqual(pq.dsub, 3)

    def test_pq_m_not_dividing_dim_is_reduced(self):
        pq = F.ProductQuantizer(10, m=4)
        self.assertEqual(pq.m, 2)
        self.assertEqual(pq.dsub, 5)

    def test_encode_decode_roundtrip_is_close(self):
        vectors, _, _ = clustered(n=120, dim=8)
        pq = F.ProductQuantizer(8, m=4, nbits=4)
        pq.train(vectors)
        err = 0.0
        for vec in vectors[:20]:
            err += F.l2sq(vec, pq.decode(pq.encode(vec)))
        self.assertLess(err / 20, 0.05)

    def test_index_pq_compresses_and_searches(self):
        vectors, ids, centers = clustered(n=200, dim=8)
        flat = F.IndexFlat(8, "l2")
        flat.add(vectors, ids)
        truths = [(c, {i for i, _ in flat.search(c, 5)}) for c in centers]
        pq = F.IndexPQ(8, m=4, nbits=4)
        pq.train(vectors)
        pq.add(vectors, ids)
        stats = pq.stats()
        self.assertGreater(stats["compression"], 5.0)
        self.assertGreaterEqual(recall(pq, truths), 0.5)

    def test_pq_rejects_non_l2_metric(self):
        with self.assertRaises(ValueError):
            F.IndexPQ(8, metric="cosine")

    def test_pq_requires_training_before_encode(self):
        pq = F.ProductQuantizer(4, m=2)
        with self.assertRaises(ValueError):
            pq.encode([0, 0, 0, 0])


class PersistenceTests(FaissLayerTestCase):
    def test_flat_roundtrip(self):
        vectors, ids, _ = clustered(n=30, dim=4)
        index = F.IndexFlat(4, "cosine")
        index.add(vectors, ids, [{"n": p} for p in range(30)])
        restored = F.IndexFlat.from_dict(json.loads(json.dumps(index.to_dict())))
        self.assertEqual(restored.stats(), index.stats())
        self.assertEqual(restored.search(vectors[0], 5),
                         index.search(vectors[0], 5))
        self.assertEqual(restored.meta[0], {"n": 0})

    def test_ivf_roundtrip(self):
        vectors, ids, _ = clustered(n=60, dim=4)
        index = F.IndexIVFFlat(4, nlist=4, nprobe=2)
        index.add(vectors, ids)
        restored = F.IndexIVFFlat.from_dict(
            json.loads(json.dumps(index.to_dict())))
        self.assertEqual(restored.stats()["nlist"], 4)
        self.assertEqual(restored.search(vectors[0], 3),
                         index.search(vectors[0], 3))

    def test_hnsw_roundtrip(self):
        vectors, ids, _ = clustered(n=60, dim=4)
        index = F.IndexHNSWFlat(4, M=6, ef_search=24)
        index.add(vectors, ids)
        restored = F.IndexHNSWFlat.from_dict(
            json.loads(json.dumps(index.to_dict())))
        self.assertEqual(restored.ntotal, index.ntotal)
        self.assertEqual(restored.entry, index.entry)
        self.assertEqual(len(restored.search(vectors[0], 3)), 3)

    def test_pq_roundtrip(self):
        vectors, ids, _ = clustered(n=60, dim=8)
        index = F.IndexPQ(8, m=4, nbits=4)
        index.add(vectors, ids)
        restored = F.IndexPQ.from_dict(json.loads(json.dumps(index.to_dict())))
        self.assertEqual(restored.stats()["m"], 4)
        self.assertEqual(restored.search(vectors[0], 3),
                         index.search(vectors[0], 3))

    def test_store_save_load(self):
        vectors, ids, _ = clustered(n=20, dim=4)
        st = F.store()
        st.create("alpha", "flat", 4)
        st.indexes["alpha"].add(vectors, ids)
        st.save()
        again = F.store()
        self.assertEqual(again.names(), ["alpha"])
        self.assertEqual(again.get("alpha").ntotal, 20)

    def test_store_rejects_duplicate_and_unknown(self):
        st = F.store()
        st.create("a", "flat", 2)
        with self.assertRaises(ValueError):
            st.create("a", "flat", 2)
        with self.assertRaises(KeyError):
            st.get("missing")

    def test_store_rejects_traversal_names(self):
        st = F.store()
        for bad in ("", "../x", "a/b", "a\\b"):
            with self.assertRaises(ValueError):
                st.create(bad, "flat", 2)


class FacadeAndToolTests(FaissLayerTestCase):
    def test_create_add_search_flow(self):
        F.create_index("docs", "flat", 3, "cosine")
        F.add_vectors("docs", ["d1", "d2"], [[1, 0, 0], [0, 1, 0]],
                      [{"src": "a"}, {"src": "b"}])
        rows = F.search("docs", [1, 0, 0], 2)
        self.assertEqual(rows[0][0], "d1")
        self.assertEqual(F.remove_vectors("docs", ["d1"]), 1)

    def test_range_facade(self):
        F.create_index("r", "flat", 2)
        F.add_vectors("r", ["a", "b"], [[0, 0], [3, 0]])
        rows = F.range_search("r", [0, 0], 1.0)
        self.assertEqual([r[0] for r in rows], ["a"])

    def test_tool_check_and_stats(self):
        self.assertIn("FAISS LAYER", F.tool_faiss_index("check"))
        payload = json.loads(F.tool_faiss_index("stats"))
        self.assertEqual(payload["license"], "MIT")

    def test_tool_create_add_search(self):
        out = F.tool_faiss_index("create", name="t", kind="ivf", dim=4,
                                 params='{"nlist": 2, "nprobe": 2}')
        self.assertIn("created", out)
        out = F.tool_faiss_index("add", name="t", id="x1",
                                 vector="1,2,3,4", meta='{"k": 1}')
        self.assertIn("added=1", out)
        F.tool_faiss_index("add", name="t", id="x2", vector="4,3,2,1",
                           meta='{"k": 2}')
        rows = json.loads(F.tool_faiss_index(
            "search", name="t", vector="1,2,3,4", k=1).replace("✅ ", ""))
        self.assertEqual(rows[0]["id"], "x1")

    def test_tool_filter_and_get(self):
        F.create_index("m", "flat", 2)
        F.add_vectors("m", ["a", "b"], [[0, 0], [9, 9]],
                      [{"g": 1}, {"g": 2}])
        rows = json.loads(F.tool_faiss_index(
            "search", name="m", vector="0,0", k=2, meta='{"g": 2}')
            .replace("✅ ", ""))
        self.assertEqual([r["id"] for r in rows], ["b"])
        got = json.loads(F.tool_faiss_index("get", name="m", id="a")
                         .replace("✅ ", ""))
        self.assertEqual(got["vector"], [0.0, 0.0])

    def test_tool_errors_never_raise(self):
        self.assertIn("❌", F.tool_faiss_index("search", name="nope",
                                              vector="1,2"))
        self.assertIn("❌", F.tool_faiss_index("create", name="bad", kind="x"))
        self.assertIn("❌", F.tool_faiss_index("unknown-op"))

    def test_command_router(self):
        self.assertIsNone(F.handle_faiss_command("hello"))
        self.assertIn("FAISS LAYER", F.handle_faiss_command("faiss check"))
        self.assertIn("created", F.handle_faiss_command(
            "faiss create c1 flat 3"))
        self.assertIn("added", F.handle_faiss_command(
            "faiss add c1 v1 1,0,0"))
        out = F.handle_faiss_command("faiss search c1 1 1,0,0")
        self.assertIn("v1", out)

    def test_demo_metrics(self):
        out = F.demo(n=120, dim=8, seed=11)
        self.assertEqual(out["n"], 120)
        for kind in ("ivf", "hnsw", "pq"):
            self.assertGreaterEqual(out["recall"][kind], 0.0)
            self.assertLessEqual(out["recall"][kind], 1.0)
        self.assertIn("pq_mse", out)


class AuditTests(FaissLayerTestCase):
    def test_audit_chain_starts_intact(self):
        result = F.verify_audit()
        self.assertTrue(result["ok"])
        self.assertEqual(result["entries"], 0)

    def test_audit_records_operations_without_vectors(self):
        F.create_index("a", "flat", 2)
        F.add_vectors("a", ["p"], [[1.0, 2.0]])
        F.search("a", [1, 2], 1)
        lines = F.audit_path().read_text(encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(lines), 3)
        self.assertNotIn("1.0", "\n".join(lines))
        self.assertTrue(F.verify_audit()["ok"])

    def test_tampered_audit_is_detected(self):
        F.create_index("a", "flat", 2)
        path = F.audit_path()
        rows = path.read_text(encoding="utf-8").splitlines()
        rows[0] = rows[0].replace("flat", "hnsw")
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")
        self.assertFalse(F.verify_audit()["ok"])


if __name__ == "__main__":
    unittest.main()
