"""Chroma native layer tests — Apache-2.0 port (repo #27 upgrade).

Covers the Chroma contract: client/collection lifecycle, add/upsert/update/
get/query/delete/count/peek/modify, validation errors, ``include`` handling,
``where`` and ``where_document`` grammars, distances per space, injectable
embedding functions, persistence/reload, hash-chained audit, registry tool,
router commands and honest limits.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_chroma_native_")
os.environ["OKTIMAS_CHROMA_NATIVE_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_CHROMA_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import chroma_native as C


def new_client(name="t") -> "C.Client":
    path = Path(tempfile.mkdtemp(prefix="oktimas_chroma_%s_" % name)) / "state.json"
    return C.Client(path=path)


class Base(unittest.TestCase):
    def setUp(self):
        C.reset_client()
        self.client = new_client(self._testMethodName[:20])
        self.coll = self.client.create_collection("docs",
                                                  metadata={"hnsw:space": "cosine"})

    def seed(self, skip=()):
        rows = [
            ("1", "hassan bought a dell xps 15 laptop", {"kind": "purchase", "score": 5}),
            ("2", "hassan is the founder of oktimas ai", {"kind": "work", "score": 3}),
            ("3", "karachi weather is very hot today", {"kind": "weather", "score": 1}),
            ("4", "dell xps 15 laptop has a 4k screen", {"kind": "purchase", "score": 4}),
            ("5", "the oktimas brain runs offline", {"kind": "work", "score": 2}),
        ]
        for doc_id, doc, meta in rows:
            if doc_id in skip:
                continue
            self.coll.add(ids=[doc_id], documents=[doc], metadatas=[meta])


# ---------------------------------------------------------------------------
# module metadata
# ---------------------------------------------------------------------------
class ModuleTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(C.VERSION, "1.0.0-oktimas-port")

    def test_license(self):
        self.assertEqual(C.LICENSE, "Apache-2.0")

    def test_source(self):
        self.assertIn("chroma-core/chroma", C.SOURCE)

    def test_get_info_shape(self):
        info = C.chroma_native_get_info()
        self.assertEqual(info["name"], "Chroma (native)")
        self.assertTrue(info["available"])
        self.assertIn("chroma_native", info["tools"])

    def test_get_info_has_collections_key(self):
        self.assertIn("collections", C.chroma_native_get_info())

    def test_gpl3_not_used(self):
        self.assertNotIn("chromadb", sys.modules)

    def test_all_exports(self):
        for name in ("Client", "Collection", "HashingEmbedder", "tool_chroma_vec"):
            self.assertIn(name, C.__all__)

    def test_check_view_text(self):
        text = C.check_view()
        self.assertIn("CHROMA NATIVE", text)
        self.assertIn("commands:", text)

    def test_stats_text_json(self):
        payload = json.loads(C.stats_text())
        self.assertIn("collections", payload)


# ---------------------------------------------------------------------------
# embedding function
# ---------------------------------------------------------------------------
class EmbedderTests(unittest.TestCase):
    def test_deterministic_same_text(self):
        ef = C.HashingEmbedder(64)
        self.assertEqual(ef.embed("hello world"), ef.embed("hello world"))

    def test_dimension(self):
        self.assertEqual(len(C.HashingEmbedder(32).embed("abc")), 32)

    def test_unit_norm(self):
        vec = C.HashingEmbedder(64).embed("hassan dell laptop")
        norm = sum(v * v for v in vec) ** 0.5
        self.assertAlmostEqual(norm, 1.0, places=4)

    def test_different_texts_differ(self):
        ef = C.HashingEmbedder(128)
        self.assertNotEqual(ef.embed("cricket"), ef.embed("football"))

    def test_call_matches_embed(self):
        ef = C.HashingEmbedder(48)
        self.assertEqual(ef(["a b"]), [ef.embed("a b")])

    def test_empty_text_zero_vector(self):
        self.assertEqual(sum(abs(v) for v in C.HashingEmbedder(16).embed("")), 0.0)

    def test_name(self):
        self.assertEqual(C.HashingEmbedder(32).name(), "oktimas-hashing-32")

    def test_dim_guard(self):
        with self.assertRaises(C.ChromaError):
            C.HashingEmbedder(4)

    def test_seed_changes_vector(self):
        a = C.HashingEmbedder(64, seed="one").embed("same text")
        b = C.HashingEmbedder(64, seed="two").embed("same text")
        self.assertNotEqual(a, b)

    def test_non_callable_rejected(self):
        with self.assertRaises(C.ChromaError):
            C._as_embedder("not-a-function")

    def test_embed_coerces_bad_vector(self):
        with self.assertRaises(C.ChromaError):
            C._embed(lambda texts: [["x"]], ["a"])

    def test_embed_length_mismatch(self):
        with self.assertRaises(C.ChromaError):
            C._embed(lambda texts: [[0.1]], ["a", "b"])


# ---------------------------------------------------------------------------
# distances
# ---------------------------------------------------------------------------
class DistanceTests(unittest.TestCase):
    def test_l2_zero(self):
        self.assertEqual(C.distance([1.0, 2.0], [1.0, 2.0], "l2"), 0.0)

    def test_l2_squared(self):
        self.assertAlmostEqual(C.distance([0.0, 0.0], [3.0, 4.0], "l2"), 25.0)

    def test_cosine_identical(self):
        self.assertAlmostEqual(C.distance([1.0, 0.0], [1.0, 0.0], "cosine"), 0.0)

    def test_cosine_orthogonal(self):
        self.assertAlmostEqual(C.distance([1.0, 0.0], [0.0, 1.0], "cosine"), 1.0)

    def test_ip_identical(self):
        self.assertAlmostEqual(C.distance([1.0, 0.0], [1.0, 0.0], "ip"), 0.0)

    def test_zero_vector_cosine(self):
        self.assertEqual(C.distance([0.0, 0.0], [1.0, 1.0], "cosine"), 1.0)

    def test_similarity_high_for_close(self):
        self.assertGreater(C.similarity([1.0, 0.0], [0.9, 0.1], "cosine"), 0.9)

    def test_similarity_l2_bounded(self):
        value = C.similarity([0.0], [10.0], "l2")
        self.assertTrue(0.0 < value < 1.0)


# ---------------------------------------------------------------------------
# where grammar
# ---------------------------------------------------------------------------
class WhereTests(unittest.TestCase):
    meta = {"kind": "work", "score": 3, "flag": True}

    def test_empty_matches(self):
        self.assertTrue(C.match_where(self.meta, None))
        self.assertTrue(C.match_where(self.meta, {}))

    def test_implicit_equality(self):
        self.assertTrue(C.match_where(self.meta, {"kind": "work"}))
        self.assertFalse(C.match_where(self.meta, {"kind": "home"}))

    def test_missing_key(self):
        self.assertFalse(C.match_where(self.meta, {"nope": "x"}))

    def test_eq_ne(self):
        self.assertTrue(C.match_where(self.meta, {"score": {"$eq": 3}}))
        self.assertTrue(C.match_where(self.meta, {"score": {"$ne": 4}}))
        self.assertFalse(C.match_where(self.meta, {"score": {"$ne": 3}}))

    def test_ranges(self):
        self.assertTrue(C.match_where(self.meta, {"score": {"$gt": 2}}))
        self.assertTrue(C.match_where(self.meta, {"score": {"$gte": 3}}))
        self.assertFalse(C.match_where(self.meta, {"score": {"$lt": 3}}))
        self.assertTrue(C.match_where(self.meta, {"score": {"$lte": 3}}))

    def test_in_nin(self):
        self.assertTrue(C.match_where(self.meta, {"score": {"$in": [1, 3]}}))
        self.assertFalse(C.match_where(self.meta, {"score": {"$in": [7]}}))
        self.assertTrue(C.match_where(self.meta, {"score": {"$nin": [7]}}))
        self.assertFalse(C.match_where(self.meta, {"score": {"$nin": [3]}}))

    def test_and_or(self):
        self.assertTrue(C.match_where(self.meta, {"$and": [{"kind": "work"},
                                                          {"score": 3}]}))
        self.assertFalse(C.match_where(self.meta, {"$and": [{"kind": "work"},
                                                            {"score": 9}]}))
        self.assertTrue(C.match_where(self.meta, {"$or": [{"kind": "home"},
                                                          {"score": 3}]}))
        self.assertFalse(C.match_where(self.meta, {"$or": [{"kind": "home"},
                                                           {"score": 9}]}))

    def test_nested_logic(self):
        clause = {"$or": [{"$and": [{"kind": "work"}, {"score": {"$gt": 2}}]},
                          {"kind": "home"}]}
        self.assertTrue(C.match_where(self.meta, clause))

    def test_bool_not_number(self):
        self.assertTrue(C.match_where(self.meta, {"flag": True}))
        self.assertFalse(C.match_where(self.meta, {"flag": 1}))

    def test_mixed_type_comparison_is_false(self):
        self.assertFalse(C.match_where(self.meta, {"kind": {"$gt": 1}}))

    def test_unknown_operator(self):
        with self.assertRaises(C.ChromaError):
            C.match_where(self.meta, {"score": {"$between": [1, 2]}})

    def test_unknown_toplevel_operator(self):
        with self.assertRaises(C.ChromaError):
            C.match_where(self.meta, {"$xor": []})

    def test_in_needs_list(self):
        with self.assertRaises(C.ChromaError):
            C.match_where(self.meta, {"score": {"$in": 3}})

    def test_empty_condition(self):
        with self.assertRaises(C.ChromaError):
            C.match_where(self.meta, {"score": {}})


# ---------------------------------------------------------------------------
# where_document grammar
# ---------------------------------------------------------------------------
class WhereDocumentTests(unittest.TestCase):
    text = "oktimas brain runs offline in karachi"

    def test_empty(self):
        self.assertTrue(C.match_where_document(self.text, None))

    def test_contains(self):
        self.assertTrue(C.match_where_document(self.text, {"$contains": "offline"}))
        self.assertFalse(C.match_where_document(self.text, {"$contains": "online"}))

    def test_not_contains(self):
        self.assertTrue(C.match_where_document(self.text, {"$not_contains": "online"}))
        self.assertFalse(C.match_where_document(self.text, {"$not_contains": "brain"}))

    def test_regex(self):
        self.assertTrue(C.match_where_document(self.text, {"$regex": "karachi|lahore"}))
        self.assertFalse(C.match_where_document(self.text, {"$regex": "^weather"}))

    def test_bad_regex(self):
        with self.assertRaises(C.ChromaError):
            C.match_where_document(self.text, {"$regex": "("})

    def test_and_or(self):
        self.assertTrue(C.match_where_document(
            self.text, {"$and": [{"$contains": "brain"}, {"$contains": "offline"}]}))
        self.assertTrue(C.match_where_document(
            self.text, {"$or": [{"$contains": "zzz"}, {"$contains": "brain"}]}))

    def test_unknown_operator(self):
        with self.assertRaises(C.ChromaError):
            C.match_where_document(self.text, {"$startswith": "ok"})

    def test_none_document(self):
        self.assertFalse(C.match_where_document(None, {"$contains": "x"}))


# ---------------------------------------------------------------------------
# collection lifecycle
# ---------------------------------------------------------------------------
class CollectionLifecycleTests(Base):
    def test_create_and_count(self):
        self.assertEqual(self.client.count_collections(), 1)

    def test_duplicate_create_raises(self):
        with self.assertRaises(C.ChromaError):
            self.client.create_collection("docs")

    def test_get_or_create_existing(self):
        coll = self.client.get_or_create_collection("docs")
        self.assertEqual(coll.name, "docs")

    def test_get_or_create_new(self):
        coll = self.client.get_or_create_collection("newone")
        self.assertEqual(coll.count(), 0)

    def test_get_missing_collection(self):
        with self.assertRaises(C.NotFoundError):
            self.client.get_collection("ghost")

    def test_delete_collection(self):
        self.client.delete_collection("docs")
        self.assertEqual(self.client.count_collections(), 0)

    def test_delete_missing_collection(self):
        with self.assertRaises(C.NotFoundError):
            self.client.delete_collection("ghost")

    def test_list_collections(self):
        self.client.create_collection("second")
        names = sorted(c.name for c in self.client.list_collections())
        self.assertEqual(names, ["docs", "second"])

    def test_collection_metadata(self):
        self.assertEqual(self.coll.metadata["hnsw:space"], "cosine")

    def test_collection_id_stable(self):
        self.assertEqual(self.coll.id, self.client.get_collection("docs").id)

    def test_modify_rename(self):
        self.coll.modify(name="renamed")
        self.assertEqual(self.coll.name, "renamed")
        self.assertEqual(self.client.get_collection("renamed").count(), 0)

    def test_modify_to_existing_name_raises(self):
        self.client.create_collection("other")
        with self.assertRaises(C.ChromaError):
            self.coll.modify(name="other")

    def test_modify_metadata_merges(self):
        self.coll.modify(metadata={"owner": "hassan"})
        self.assertEqual(self.coll.metadata["owner"], "hassan")
        self.assertEqual(self.coll.metadata["hnsw:space"], "cosine")

    def test_modify_space_change(self):
        self.coll.modify(metadata={"hnsw:space": "ip"})
        self.coll.add(ids=["x"], documents=["hello world"])
        res = self.coll.query(query_texts=["hello world"], n_results=1)
        self.assertAlmostEqual(res["distances"][0][0], 0.0, places=5)

    def test_reset(self):
        self.client.reset()
        self.assertEqual(self.client.count_collections(), 0)

    def test_heartbeat_integer(self):
        self.assertIsInstance(self.client.heartbeat(), int)

    def test_invalid_space(self):
        with self.assertRaises(C.ChromaError):
            self.client.create_collection("bad", metadata={"hnsw:space": "jaccard"})

    def test_empty_name_rejected(self):
        with self.assertRaises(C.ChromaError):
            self.client.create_collection("")


# ---------------------------------------------------------------------------
# add / upsert / update
# ---------------------------------------------------------------------------
class WriteTests(Base):
    def test_add_single(self):
        self.coll.add(ids=["a"], documents=["hello world"])
        self.assertEqual(self.coll.count(), 1)

    def test_add_batch(self):
        self.coll.add(ids=["a", "b"], documents=["one two", "three four"])
        self.assertEqual(self.coll.count(), 2)

    def test_add_with_metadata(self):
        self.coll.add(ids=["a"], documents=["x"], metadatas=[{"k": 1}])
        self.assertEqual(self.coll.get(ids=["a"])["metadatas"][0]["k"], 1)

    def test_add_with_embeddings(self):
        self.coll.add(ids=["a"], embeddings=[[1.0, 0.0, 0.0]])
        self.assertEqual(self.coll.count(), 1)

    def test_add_duplicate_ids_in_batch(self):
        with self.assertRaises(C.DuplicateIDError):
            self.coll.add(ids=["a", "a"], documents=["x", "y"])

    def test_add_duplicate_existing(self):
        self.coll.add(ids=["a"], documents=["x"])
        with self.assertRaises(C.DuplicateIDError):
            self.coll.add(ids=["a"], documents=["y"])

    def test_add_needs_documents_or_embeddings(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=["a"])

    def test_add_empty_ids(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=[], documents=[])

    def test_add_string_ids_rejected(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids="abc", documents=["x"])

    def test_add_non_string_id_rejected(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=[1], documents=["x"])

    def test_length_mismatch(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=["a", "b"], documents=["only one"])

    def test_bad_metadata_type(self):
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=["a"], documents=["x"], metadatas=[{"k": {"nested": 1}}])

    def test_none_metadata_value_dropped(self):
        self.coll.add(ids=["a"], documents=["x"], metadatas=[{"k": None, "j": 1}])
        meta = self.coll.get(ids=["a"])["metadatas"][0]
        self.assertNotIn("k", meta)

    def test_dimension_guard_on_add(self):
        self.coll.add(ids=["a"], embeddings=[[1.0, 0.0]])
        with self.assertRaises(C.ChromaError):
            self.coll.add(ids=["b"], embeddings=[[1.0, 0.0, 0.0]])

    def test_upsert_inserts(self):
        self.coll.upsert(ids=["a"], documents=["x"])
        self.assertEqual(self.coll.count(), 1)

    def test_upsert_overwrites_document(self):
        self.coll.upsert(ids=["a"], documents=["old text"])
        self.coll.upsert(ids=["a"], documents=["new text"])
        self.assertEqual(self.coll.get(ids=["a"])["documents"][0], "new text")

    def test_upsert_keeps_count(self):
        self.seed()
        self.coll.upsert(ids=["1"], documents=["changed"])
        self.assertEqual(self.coll.count(), 5)

    def test_upsert_keeps_metadata_when_omitted(self):
        self.coll.upsert(ids=["a"], documents=["x"], metadatas=[{"k": 2}])
        self.coll.upsert(ids=["a"], documents=["y"])
        self.assertEqual(self.coll.get(ids=["a"])["metadatas"][0]["k"], 2)

    def test_update_document(self):
        self.coll.add(ids=["a"], documents=["x"])
        self.coll.update(ids=["a"], documents=["z"])
        self.assertEqual(self.coll.get(ids=["a"])["documents"][0], "z")

    def test_update_metadata(self):
        self.coll.add(ids=["a"], documents=["x"], metadatas=[{"n": 1}])
        self.coll.update(ids=["a"], metadatas=[{"n": 2}])
        self.assertEqual(self.coll.get(ids=["a"])["metadatas"][0]["n"], 2)

    def test_update_missing_id(self):
        with self.assertRaises(C.NotFoundError):
            self.coll.update(ids=["ghost"], documents=["x"])

    def test_update_needs_payload(self):
        self.coll.add(ids=["a"], documents=["x"])
        with self.assertRaises(C.ChromaError):
            self.coll.update(ids=["a"])

    def test_update_embeddings(self):
        self.coll.add(ids=["a"], embeddings=[[1.0, 0.0]])
        self.coll.update(ids=["a"], embeddings=[[0.0, 1.0]])
        res = self.coll.query(query_embeddings=[[0.0, 1.0]], n_results=1)
        self.assertAlmostEqual(res["distances"][0][0], 0.0, places=5)


# ---------------------------------------------------------------------------
# get / peek
# ---------------------------------------------------------------------------
class GetTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_get_all(self):
        self.assertEqual(len(self.coll.get()["ids"]), 5)

    def test_get_by_ids(self):
        self.assertEqual(self.coll.get(ids=["2"])["ids"], ["2"])

    def test_get_insertion_order(self):
        self.assertEqual(self.coll.get()["ids"], ["1", "2", "3", "4", "5"])

    def test_get_limit(self):
        self.assertEqual(len(self.coll.get(limit=2)["ids"]), 2)

    def test_get_offset(self):
        self.assertEqual(self.coll.get(offset=3)["ids"], ["4", "5"])

    def test_get_limit_offset(self):
        self.assertEqual(self.coll.get(limit=1, offset=2)["ids"], ["3"])

    def test_get_where(self):
        got = self.coll.get(where={"kind": "work"})
        self.assertEqual(sorted(got["ids"]), ["2", "5"])

    def test_get_where_document(self):
        got = self.coll.get(where_document={"$contains": "dell"})
        self.assertEqual(sorted(got["ids"]), ["1", "4"])

    def test_get_include_embeddings(self):
        got = self.coll.get(ids=["1"], include=["embeddings"])
        self.assertTrue(got["embeddings"][0])

    def test_get_include_unknown(self):
        with self.assertRaises(C.ChromaError):
            self.coll.get(include=["unicorns"])

    def test_peek_default_limit(self):
        self.assertEqual(len(self.coll.peek()["ids"]), 5)

    def test_peek_limit(self):
        self.assertEqual(len(self.coll.peek(2)["ids"]), 2)


# ---------------------------------------------------------------------------
# query
# ---------------------------------------------------------------------------
class QueryTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_query_top_hit_is_relevant(self):
        res = self.coll.query(query_texts=["dell xps laptop"], n_results=2)
        self.assertIn(res["ids"][0][0], ("1", "4"))

    def test_query_nested_shape(self):
        res = self.coll.query(query_texts=["dell"], n_results=3)
        self.assertIsInstance(res["ids"][0], list)

    def test_query_n_results_cap(self):
        res = self.coll.query(query_texts=["dell"], n_results=2)
        self.assertEqual(len(res["ids"][0]), 2)

    def test_query_n_results_larger_than_collection(self):
        res = self.coll.query(query_texts=["dell"], n_results=50)
        self.assertEqual(len(res["ids"][0]), 5)

    def test_query_distances_sorted(self):
        res = self.coll.query(query_texts=["hassan oktimas"], n_results=5)
        self.assertEqual(res["distances"][0], sorted(res["distances"][0]))

    def test_query_multiple_texts(self):
        res = self.coll.query(query_texts=["dell", "weather"], n_results=2)
        self.assertEqual(len(res["ids"]), 2)

    def test_query_with_where(self):
        res = self.coll.query(query_texts=["hassan"], n_results=5,
                              where={"kind": "purchase"})
        self.assertEqual(sorted(res["ids"][0]), ["1", "4"])

    def test_query_with_where_document(self):
        res = self.coll.query(query_texts=["oktimas"], n_results=5,
                              where_document={"$contains": "founder"})
        self.assertEqual(res["ids"][0], ["2"])

    def test_query_with_embeddings(self):
        vec = C.HashingEmbedder().embed("karachi weather hot")
        res = self.coll.query(query_embeddings=[vec], n_results=1)
        self.assertEqual(res["ids"][0][0], "3")

    def test_query_flat_embedding_autowrapped(self):
        vec = C.HashingEmbedder().embed("karachi weather hot")
        res = self.coll.query(query_embeddings=vec, n_results=1)
        self.assertEqual(res["ids"][0][0], "3")

    def test_query_needs_input(self):
        with self.assertRaises(C.ChromaError):
            self.coll.query()

    def test_query_empty_texts(self):
        with self.assertRaises(C.ChromaError):
            self.coll.query(query_texts=[])

    def test_query_dimension_mismatch(self):
        with self.assertRaises(C.ChromaError):
            self.coll.query(query_embeddings=[[1.0, 2.0]], n_results=1)

    def test_query_empty_collection(self):
        empty = self.client.create_collection("empty")
        res = empty.query(query_texts=["anything"], n_results=3)
        self.assertEqual(res["ids"], [[]])

    def test_query_include_documents_only(self):
        res = self.coll.query(query_texts=["dell"], n_results=1,
                              include=["documents"])
        self.assertIn("documents", res["include"])

    def test_query_scores_are_floats(self):
        res = self.coll.query(query_texts=["dell"], n_results=1)
        self.assertIsInstance(res["distances"][0][0], float)

    def test_query_unknown_where_key_returns_empty(self):
        res = self.coll.query(query_texts=["dell"], n_results=3,
                              where={"kind": "does-not-exist"})
        self.assertEqual(res["ids"][0], [])


# ---------------------------------------------------------------------------
# delete
# ---------------------------------------------------------------------------
class DeleteTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_delete_by_ids(self):
        self.assertEqual(self.coll.delete(ids=["1"]), ["1"])
        self.assertEqual(self.coll.count(), 4)

    def test_delete_missing_id_is_noop(self):
        self.assertEqual(self.coll.delete(ids=["ghost"]), [])

    def test_delete_by_where(self):
        removed = self.coll.delete(where={"kind": "work"})
        self.assertEqual(sorted(removed), ["2", "5"])

    def test_delete_by_where_document(self):
        removed = self.coll.delete(where_document={"$contains": "dell"})
        self.assertEqual(sorted(removed), ["1", "4"])

    def test_delete_needs_selector(self):
        with self.assertRaises(C.ChromaError):
            self.coll.delete()

    def test_delete_all_via_where(self):
        self.coll.delete(where={"score": {"$gte": 0}})
        self.assertEqual(self.coll.count(), 0)


# ---------------------------------------------------------------------------
# persistence + audit
# ---------------------------------------------------------------------------
class PersistenceTests(Base):
    def test_reload_keeps_documents(self):
        self.seed()
        again = C.Client(path=self.client.path).get_collection("docs")
        self.assertEqual(again.count(), 5)

    def test_reload_keeps_metadata(self):
        self.seed()
        again = C.Client(path=self.client.path).get_collection("docs")
        self.assertEqual(again.metadata["hnsw:space"], "cosine")

    def test_reload_keeps_vectors_searchable(self):
        self.seed()
        again = C.Client(path=self.client.path).get_collection("docs")
        res = again.query(query_texts=["karachi weather"], n_results=1)
        self.assertEqual(res["ids"][0][0], "3")

    def test_state_file_versioned(self):
        self.seed()
        state = json.loads(self.client.path.read_text(encoding="utf-8"))
        self.assertEqual(state["version"], C.VERSION)

    def test_state_file_no_tmp_leftover(self):
        self.seed()
        leftovers = list(self.client.path.parent.glob("*.tmp"))
        self.assertEqual(leftovers, [])

    def test_corrupt_state_recovers_empty(self):
        self.client.path.write_text("{not json", encoding="utf-8")
        client = C.Client(path=self.client.path)
        self.assertEqual(client.count_collections(), 0)

    def test_audit_chain_ok(self):
        self.seed()
        self.coll.query(query_texts=["dell"], n_results=1)
        self.assertTrue(C.verify_audit()["ok"])

    def test_audit_records_ops(self):
        self.seed()
        ops = {row["op"] for row in C.audit_tail(50)}
        self.assertIn("add", ops)

    def test_audit_redacts_long_text(self):
        self.coll.add(ids=["a"], documents=["x" * 400])
        row = C.audit_tail(1)[0]
        self.assertLessEqual(len(json.dumps(row)), 800)


# ---------------------------------------------------------------------------
# registry tool + router
# ---------------------------------------------------------------------------
class ToolTests(Base):
    def setUp(self):
        super().setUp()
        C.tool_chroma_vec("reset")

    def test_tool_check(self):
        self.assertIn("CHROMA NATIVE", C.tool_chroma_vec("check"))

    def test_tool_never_raises_on_bad_op(self):
        self.assertTrue(C.tool_chroma_vec("nope").startswith("❌"))

    def test_tool_missing_collection_message(self):
        out = C.tool_chroma_vec("query", collection="ghost", query="x")
        self.assertIn("❌", out)

    def test_tool_create_and_count(self):
        C.tool_chroma_vec("create", collection="toolc")
        self.assertIn("count(toolc)=0", C.tool_chroma_vec("count", collection="toolc"))

    def test_tool_add_and_query(self):
        C.tool_chroma_vec("create", collection="toolc")
        C.tool_chroma_vec("add", collection="toolc", ids=["a"],
                          documents=["hassan likes cricket"])
        out = C.tool_chroma_vec("query", collection="toolc", query="cricket")
        self.assertIn('"a"', out)

    def test_tool_delete(self):
        C.tool_chroma_vec("create", collection="toolc")
        C.tool_chroma_vec("add", collection="toolc", ids=["a"], documents=["x"])
        self.assertIn("deleted 1", C.tool_chroma_vec("delete", collection="toolc",
                                                     ids=["a"]))

    def test_tool_stats_json(self):
        payload = json.loads(C.tool_chroma_vec("stats"))
        self.assertIn("collections", payload)

    def test_tool_audit_json(self):
        self.assertIsInstance(json.loads(C.tool_chroma_vec("audit")), list)

    def test_tool_verify(self):
        payload = json.loads(C.tool_chroma_vec("verify"))
        self.assertTrue(payload["ok"])

    def test_tool_reset(self):
        C.tool_chroma_vec("reset")
        self.assertEqual(C.get_client().count_collections(), 0)

    def test_tool_demo_runs(self):
        self.assertIn("checks", C.tool_chroma_vec("demo"))

    def test_router_ignores_other_text(self):
        self.assertIsNone(C.handle_chroma_native_command("hello there"))

    def test_router_check(self):
        self.assertIn("CHROMA NATIVE", C.handle_chroma_native_command("chroma_native"))

    def test_router_create_alias(self):
        self.assertIn("✅", C.handle_chroma_native_command("chromadb create rc1 cosine"))

    def test_router_addtext_and_query(self):
        C.handle_chroma_native_command("chroma_vec create rc2")
        C.handle_chroma_native_command("chroma_vec addtext rc2 a hassan loves cricket")
        out = C.handle_chroma_native_command("chroma_vec query rc2 cricket 1")
        self.assertIn("a", out)

    def test_router_get(self):
        C.handle_chroma_native_command("chroma_native create rc3")
        self.assertIn("📄", C.handle_chroma_native_command("chroma_native get rc3"))

    def test_router_delete(self):
        C.handle_chroma_native_command("chroma_native create rc4")
        C.handle_chroma_native_command("chroma_native addtext rc4 a hello world")
        self.assertIn("deleted 1",
                      C.handle_chroma_native_command("chroma_native delete rc4 a"))

    def test_router_collections(self):
        C.handle_chroma_native_command("chroma_native create rc5")
        self.assertIn("rc5", C.handle_chroma_native_command("chroma_native collections"))

    def test_router_addjson(self):
        C.handle_chroma_native_command("chroma_native create rc6")
        payload = json.dumps({"ids": ["a", "b"],
                              "documents": ["one", "two"]})
        out = C.handle_chroma_native_command("chroma_native addjson rc6 " + payload)
        self.assertIn("✅", out)

    def test_router_unknown_subcommand(self):
        out = C.handle_chroma_native_command("chroma_native teleport")
        self.assertIn("commands:", out)


# ---------------------------------------------------------------------------
# demo / bench contract
# ---------------------------------------------------------------------------
class DemoBenchTests(unittest.TestCase):
    def test_demo_all_checks_pass(self):
        text = C.demo()
        self.assertIn("26/26", text)
        self.assertNotIn("❌", text)

    def test_bench_keys(self):
        payload = C.bench(40, 3)
        for key in ("docs", "add_ms_per_doc", "query_ms", "state_mb"):
            self.assertIn(key, payload)

    def test_bench_clamps_small_n(self):
        self.assertEqual(C.bench(1, 1)["docs"], 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
