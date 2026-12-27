"""Milvus native layer tests — Apache-2.0 port (repo #26 upgrade).

Covers the Milvus contract: schema/type validation, insert/upsert/delete, get,
query, the boolean expression language, metrics (COSINE/L2/IP), search with
filters and output fields, range search, partitions, aliases, load/release,
sparse vectors, BM25 full-text search, hybrid rerankers, persistence,
hash-chained audit, registry tool and router.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_milvus_native_")
os.environ["OKTIMAS_MILVUS_NATIVE_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_MILVUS_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import milvus_native as M


def new_client(name="t") -> "M.MilvusClient":
    path = Path(tempfile.mkdtemp(prefix="oktimas_milvus_%s_" % name)) / "state.json"
    return M.MilvusClient(uri=str(path))


DEMO_SCHEMA = [
    {"name": "id", "type": "INT64", "primary": True},
    {"name": "title", "type": "VARCHAR", "max_length": 256},
    {"name": "year", "type": "INT64"},
    {"name": "score", "type": "DOUBLE"},
    {"name": "active", "type": "BOOL"},
    {"name": "vector", "type": "FLOAT_VECTOR", "dim": 4},
]


class Base(unittest.TestCase):
    def setUp(self):
        M.reset_client()
        self.client = new_client(self._testMethodName[:18])
        self.client.create_collection("docs", schema=DEMO_SCHEMA,
                                      metric_type="COSINE")

    def seed(self):
        rows = [
            {"id": 1, "title": "dell xps laptop review", "year": 2024,
             "score": 9.5, "active": True, "vector": [1.0, 0.0, 0.0, 0.0]},
            {"id": 2, "title": "oktimas offline agent memory", "year": 2026,
             "score": 8.0, "active": True, "vector": [0.0, 1.0, 0.0, 0.0]},
            {"id": 3, "title": "lahore weather report", "year": 2025,
             "score": 3.0, "active": False, "vector": [0.0, 0.0, 1.0, 0.0]},
            {"id": 4, "title": "dell laptop screen repair", "year": 2023,
             "score": 7.0, "active": True, "vector": [0.7, 0.7, 0.0, 0.0]},
        ]
        self.client.insert("docs", rows)
        return rows


# ---------------------------------------------------------------------------
# module metadata
# ---------------------------------------------------------------------------
class ModuleTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(M.VERSION, "1.0.0-oktimas-port")

    def test_license(self):
        self.assertEqual(M.LICENSE, "Apache-2.0")

    def test_source(self):
        self.assertIn("milvus-io/milvus", M.SOURCE)

    def test_no_pymilvus_import(self):
        self.assertNotIn("pymilvus", sys.modules)

    def test_info_shape(self):
        info = M.milvus_native_get_info()
        self.assertEqual(info["name"], "Milvus (native)")
        self.assertTrue(info["available"])
        self.assertIn("milvus_native", info["tools"])

    def test_check_view(self):
        self.assertIn("MILVUS NATIVE", M.check_view())

    def test_stats_text_json(self):
        self.assertIn("collections", json.loads(M.stats_text()))

    def test_all_exports(self):
        for name in ("MilvusClient", "RRFReranker", "WeightedRanker", "parse_expr"):
            self.assertIn(name, M.__all__)


# ---------------------------------------------------------------------------
# expression language
# ---------------------------------------------------------------------------
class ExprTests(unittest.TestCase):
    row = {"id": 1, "title": "dell xps laptop", "year": 2024,
           "score": 9.5, "active": True}

    def ok(self, expr, row=None):
        return M.eval_expr(M.parse_expr(expr), row or self.row)

    def test_empty_expr_matches(self):
        self.assertTrue(M.eval_expr(M.parse_expr(""), self.row))

    def test_equality(self):
        self.assertTrue(self.ok("id == 1"))
        self.assertFalse(self.ok("id == 2"))

    def test_not_equal(self):
        self.assertTrue(self.ok("id != 2"))
        self.assertTrue(self.ok("id <> 2"))

    def test_comparisons(self):
        self.assertTrue(self.ok("year >= 2024"))
        self.assertTrue(self.ok("year > 2023"))
        self.assertTrue(self.ok("year <= 2024"))
        self.assertTrue(self.ok("year < 2025"))
        self.assertFalse(self.ok("year < 2024"))

    def test_string_comparison(self):
        self.assertTrue(self.ok('title == "dell xps laptop"'))

    def test_bool_literal(self):
        self.assertTrue(self.ok("active == true"))
        self.assertFalse(self.ok("active == false"))

    def test_in_and_not_in(self):
        self.assertTrue(self.ok("id in [1, 5]"))
        self.assertFalse(self.ok("id in [5, 6]"))
        self.assertTrue(self.ok("id not in [5, 6]"))
        self.assertFalse(self.ok("id not in [1]"))

    def test_in_with_strings(self):
        self.assertTrue(self.ok('title in ["dell xps laptop", "x"]'))

    def test_like_prefix(self):
        self.assertTrue(self.ok('title like "dell%"'))
        self.assertFalse(self.ok('title like "hp%"'))

    def test_like_contains(self):
        self.assertTrue(self.ok('title like "%laptop%"'))
        self.assertTrue(self.ok('title like "%xps%laptop%"'))

    def test_not_like(self):
        self.assertTrue(self.ok('title not like "hp%"'))
        self.assertFalse(self.ok('title not like "dell%"'))

    def test_is_null(self):
        self.assertTrue(self.ok("missing is null"))
        self.assertFalse(self.ok("id is null"))
        self.assertTrue(self.ok("id is not null"))

    def test_and_or_precedence(self):
        self.assertTrue(self.ok("id == 1 and year == 2024"))
        self.assertTrue(self.ok('id == 9 or title like "dell%"'))
        self.assertFalse(self.ok("id == 9 and year == 2024 or id == 1"
                               ) is False)

    def test_parentheses(self):
        self.assertFalse(self.ok("(id == 9 or id == 8) and year == 2024"))
        self.assertTrue(self.ok("(id == 1 or id == 8) and year == 2024"))

    def test_not_group(self):
        self.assertTrue(self.ok("not (id == 5)"))
        self.assertFalse(self.ok("not (id == 1)"))

    def test_missing_field_false(self):
        self.assertFalse(self.ok("nope == 1"))

    def test_type_mismatch_false(self):
        self.assertFalse(self.ok('year > "abc"'))

    def test_bool_vs_int(self):
        self.assertTrue(self.ok("active == true"))
        self.assertFalse(self.ok("active == 1"))

    def test_bad_expression_raises(self):
        with self.assertRaises(M.MilvusError):
            M.parse_expr("id ==")

    def test_unknown_token_raises(self):
        with self.assertRaises(M.MilvusError):
            M.parse_expr("id @ 3")

    def test_empty_expr_is_match_all(self):
        self.assertIsNone(M.parse_expr("   "))
        self.assertTrue(M.eval_expr(None, self.row))

    def test_float_literal(self):
        self.assertTrue(self.ok("score > 9.0"))

    def test_trailing_tokens_raise(self):
        with self.assertRaises(M.MilvusError):
            M.parse_expr("id == 1 id")


# ---------------------------------------------------------------------------
# metrics + maths
# ---------------------------------------------------------------------------
class MetricTests(unittest.TestCase):
    def test_cosine_identical(self):
        self.assertAlmostEqual(M.metric_score("COSINE", [1.0, 0.0], [1.0, 0.0]), 1.0)

    def test_cosine_orthogonal(self):
        self.assertAlmostEqual(M.metric_score("COSINE", [1.0, 0.0], [0.0, 1.0]), 0.0)

    def test_ip(self):
        self.assertAlmostEqual(M.metric_score("IP", [1.0, 2.0], [3.0, 4.0]), 11.0)

    def test_l2_squared(self):
        self.assertAlmostEqual(M.metric_score("L2", [0.0, 0.0], [3.0, 4.0]), 25.0)

    def test_unknown_metric(self):
        with self.assertRaises(M.MilvusError):
            M.metric_score("HAMMING", [1.0], [1.0])

    def test_rank_descending_cosine(self):
        ranked = M.rank_hits([(0.2, "a"), (0.9, "b")], 2, "COSINE")
        self.assertEqual([doc for _, doc in ranked], ["b", "a"])

    def test_rank_ascending_l2(self):
        ranked = M.rank_hits([(4.0, "a"), (1.0, "b")], 2, "L2")
        self.assertEqual([doc for _, doc in ranked], ["b", "a"])

    def test_rank_limit(self):
        self.assertEqual(len(M.rank_hits([(0.1, "a"), (0.2, "b")], 1, "COSINE")), 1)

    def test_sparse_dot(self):
        self.assertAlmostEqual(M.sparse_dot({"1": 2.0}, {"1": 3.0, "2": 9.0}), 6.0)


# ---------------------------------------------------------------------------
# k-means
# ---------------------------------------------------------------------------
class KMeansTests(unittest.TestCase):
    def test_two_clusters(self):
        centroids, assign = M.kmeans([[0.0, 0.0], [0.1, 0.0],
                                      [9.0, 9.0], [9.1, 9.0]], 2)
        self.assertEqual(len(centroids), 2)
        self.assertEqual(assign[0], assign[1])
        self.assertEqual(assign[2], assign[3])
        self.assertNotEqual(assign[0], assign[2])

    def test_empty(self):
        self.assertEqual(M.kmeans([], 2), ([], []))

    def test_k_clamped(self):
        centroids, _ = M.kmeans([[0.0], [1.0]], 5)
        self.assertEqual(len(centroids), 2)

    def test_deterministic(self):
        data = [[float(i % 3), float(i % 5)] for i in range(20)]
        self.assertEqual(M.kmeans(data, 3), M.kmeans(data, 3))


# ---------------------------------------------------------------------------
# collection lifecycle + schema
# ---------------------------------------------------------------------------
class CollectionTests(Base):
    def test_created(self):
        self.assertTrue(self.client.has_collection("docs"))

    def test_duplicate_create_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.create_collection("docs", dimension=4)

    def test_list_collections(self):
        self.client.create_collection("other", dimension=4)
        self.assertEqual(self.client.list_collections(), ["docs", "other"])

    def test_drop(self):
        self.client.drop_collection("docs")
        self.assertFalse(self.client.has_collection("docs"))

    def test_missing_collection_raises(self):
        with self.assertRaises(M.CollectionNotExistError):
            self.client.describe_collection("ghost")

    def test_describe(self):
        info = self.client.describe_collection("docs")
        self.assertEqual(info["dim"], 4)
        self.assertEqual(info["metric_type"], "COSINE")
        self.assertEqual(info["primary_field"], "id")

    def test_needs_dimension_without_schema(self):
        with self.assertRaises(M.SchemaError):
            self.client.create_collection("nodim")

    def test_bad_metric(self):
        with self.assertRaises(M.MilvusError):
            self.client.create_collection("badmetric", dimension=4,
                                          metric_type="JACCARD")

    def test_bad_index_type(self):
        with self.assertRaises(M.MilvusError):
            self.client.create_collection("badindex", dimension=4,
                                          index_type="IVF_PQ_MAGIC")

    def test_unknown_field_type(self):
        with self.assertRaises(M.SchemaError):
            self.client.create_collection("badschema", schema=[
                {"name": "id", "type": "INT64", "primary": True},
                {"name": "vector", "type": "FLOAT_VECTOR", "dim": 4},
                {"name": "weird", "type": "DATE"},
            ])

    def test_schema_needs_primary(self):
        with self.assertRaises(M.SchemaError):
            self.client.create_collection("noprimary", schema=[
                {"name": "vector", "type": "FLOAT_VECTOR", "dim": 4}])

    def test_varchar_id_auto(self):
        self.client.create_collection("strid", dimension=3, id_type="str")
        self.assertTrue(self.client.describe_collection("strid")["auto_id"])

    def test_stats_empty(self):
        self.assertEqual(self.client.get_collection_stats("docs")["row_count"], 0)


# ---------------------------------------------------------------------------
# insert / upsert / validation
# ---------------------------------------------------------------------------
class WriteTests(Base):
    def test_insert_single(self):
        result = self.client.insert("docs", [{"id": 1, "title": "a", "year": 1,
                                              "score": 1.0, "active": True,
                                              "vector": [1, 0, 0, 0]}])
        self.assertEqual(result["insert_count"], 1)

    def test_insert_dict_single(self):
        self.client.insert("docs", {"id": 1, "title": "a", "year": 1,
                                    "score": 1.0, "active": True,
                                    "vector": [1, 0, 0, 0]})
        self.assertEqual(self.client.get_collection_stats("docs")["row_count"], 1)

    def test_insert_duplicate_primary(self):
        self.seed()
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 1, "title": "dup", "year": 1,
                                         "score": 1.0, "active": True,
                                         "vector": [1, 0, 0, 0]}])

    def test_missing_primary_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"title": "x", "year": 1, "score": 1.0,
                                         "active": True,
                                         "vector": [1, 0, 0, 0]}])

    def test_missing_vector_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 9, "title": "x", "year": 1,
                                         "score": 1.0, "active": True}])

    def test_wrong_dim_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 9, "title": "x", "year": 1,
                                         "score": 1.0, "active": True,
                                         "vector": [1, 2]}])

    def test_wrong_scalar_type_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 9, "title": 5, "year": 1,
                                         "score": 1.0, "active": True,
                                         "vector": [1, 0, 0, 0]}])

    def test_bool_rejected_as_int(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 9, "title": "x", "year": True,
                                         "score": 1.0, "active": True,
                                         "vector": [1, 0, 0, 0]}])

    def test_max_length_enforced(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 9, "title": "x" * 300, "year": 1,
                                         "score": 1.0, "active": True,
                                         "vector": [1, 0, 0, 0]}])

    def test_dynamic_field_stored(self):
        self.client.insert("docs", [{"id": 9, "title": "x", "year": 1,
                                     "score": 1.0, "active": True,
                                     "vector": [1, 0, 0, 0], "extra": "kept"}])
        self.assertEqual(self.client.get("docs", [9])[0]["extra"], "kept")

    def test_upsert_insert_then_update(self):
        self.seed()
        result = self.client.upsert("docs", [{"id": 99, "title": "new", "year": 1,
                                              "score": 1.0, "active": True,
                                              "vector": [1, 0, 0, 0]},
                                             {"id": 1, "title": "changed",
                                              "year": 2, "score": 2.0,
                                              "active": False,
                                              "vector": [0, 1, 0, 0]}])
        self.assertEqual(result["insert_count"], 1)
        self.assertEqual(result["update_count"], 1)
        self.assertEqual(self.client.get("docs", [1])[0]["title"], "changed")

    def test_auto_id(self):
        self.client.create_collection("auto", dimension=3, auto_id=True)
        result = self.client.insert("auto", [{"vector": [1, 0, 0]},
                                            {"vector": [0, 1, 0]}])
        self.assertEqual(len(result["ids"]), 2)
        self.assertEqual(result["ids"], ["1", "2"])

    def test_insert_empty_raises(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [])


# ---------------------------------------------------------------------------
# delete / get / query
# ---------------------------------------------------------------------------
class ReadWriteTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_get_by_id(self):
        self.assertEqual(self.client.get("docs", [2])[0]["title"],
                         "oktimas offline agent memory")

    def test_get_multiple(self):
        self.assertEqual(len(self.client.get("docs", [1, 2])), 2)

    def test_get_keeps_requested_order(self):
        self.assertEqual([row["id"] for row in self.client.get("docs", [4, 1])],
                         [4, 1])

    def test_get_missing(self):
        self.assertEqual(self.client.get("docs", [42]), [])

    def test_query_all(self):
        self.assertEqual(len(self.client.query("docs")), 4)

    def test_query_filter(self):
        found = self.client.query("docs", expr="year >= 2025")
        self.assertEqual(sorted(row["id"] for row in found), [2, 3])

    def test_query_limit_offset(self):
        self.assertEqual([row["id"] for row in self.client.query("docs", limit=2)],
                         [1, 2])
        self.assertEqual([row["id"] for row in self.client.query("docs", limit=2,
                                                                 offset=2)],
                         [3, 4])

    def test_query_output_fields(self):
        row = self.client.query("docs", expr="id == 1", output_fields=["title"])[0]
        self.assertEqual(set(row), {"title"})

    def test_query_star_fields(self):
        row = self.client.query("docs", expr="id == 1", output_fields=["*"])[0]
        self.assertIn("vector", row)

    def test_delete_by_ids(self):
        self.assertEqual(self.client.delete("docs", ids=[1])["delete_count"], 1)
        self.assertEqual(self.client.get_collection_stats("docs")["row_count"], 3)

    def test_delete_by_expr(self):
        removed = self.client.delete("docs", expr="active == false")
        self.assertEqual(removed["delete_count"], 1)

    def test_delete_needs_selector(self):
        with self.assertRaises(M.MilvusError):
            self.client.delete("docs")

    def test_delete_missing_is_zero(self):
        self.assertEqual(self.client.delete("docs", ids=[999])["delete_count"], 0)


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------
class SearchTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_top_hit(self):
        hits = self.client.search("docs", [[1.0, 0.0, 0.0, 0.0]], limit=1)[0]
        self.assertEqual(hits[0]["id"], "1")

    def test_cosine_descending(self):
        hits = self.client.search("docs", [[1.0, 0.1, 0.0, 0.0]], limit=4)[0]
        scores = [hit["distance"] for hit in hits]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_limit(self):
        self.assertEqual(len(self.client.search("docs", [[1.0, 0, 0, 0]],
                                                limit=2)[0]), 2)

    def test_offset(self):
        first = self.client.search("docs", [[1.0, 0, 0, 0]], limit=1)[0][0]
        shifted = self.client.search("docs", [[1.0, 0, 0, 0]], limit=1,
                                     offset=1)[0][0]
        self.assertNotEqual(first["id"], shifted["id"])

    def test_filter(self):
        hits = self.client.search("docs", [[0.0, 0.0, 1.0, 0.0]], limit=4,
                                  filter='title like "%weather%"')[0]
        self.assertEqual([hit["id"] for hit in hits], ["3"])

    def test_multiple_queries(self):
        hits = self.client.search("docs", [[1.0, 0, 0, 0], [0, 0, 1.0, 0]],
                                  limit=1)
        self.assertEqual(len(hits), 2)

    def test_output_fields(self):
        hit = self.client.search("docs", [[1.0, 0, 0, 0]], limit=1,
                                 output_fields=["id", "title"])[0][0]
        self.assertEqual(set(hit["entity"]), {"id", "title"})

    def test_entity_contains_primary(self):
        hit = self.client.search("docs", [[1.0, 0, 0, 0]], limit=1)[0][0]
        self.assertEqual(hit["entity"]["id"], 1)

    def test_dimension_mismatch(self):
        with self.assertRaises(M.MilvusError):
            self.client.search("docs", [[1.0, 0.0]], limit=1)

    def test_l2_ordering(self):
        self.client.create_collection("l2docs", schema=DEMO_SCHEMA, metric_type="L2")
        self.client.insert("l2docs", [
            {"id": 1, "title": "a", "year": 1, "score": 1.0, "active": True,
             "vector": [1.0, 0.0, 0.0, 0.0]},
            {"id": 2, "title": "b", "year": 1, "score": 1.0, "active": True,
             "vector": [5.0, 0.0, 0.0, 0.0]}])
        hits = self.client.search("l2docs", [[1.0, 0, 0, 0]], limit=2)[0]
        self.assertEqual(hits[0]["id"], "1")
        self.assertLess(hits[0]["distance"], hits[1]["distance"])

    def test_ip_metric(self):
        self.client.create_collection("ipdocs", schema=DEMO_SCHEMA, metric_type="IP")
        self.client.insert("ipdocs", [
            {"id": 1, "title": "a", "year": 1, "score": 1.0, "active": True,
             "vector": [1.0, 0.0, 0.0, 0.0]},
            {"id": 2, "title": "b", "year": 1, "score": 1.0, "active": True,
             "vector": [3.0, 0.0, 0.0, 0.0]}])
        hits = self.client.search("ipdocs", [[2.0, 0, 0, 0]], limit=2)[0]
        self.assertEqual(hits[0]["id"], "2")
        self.assertAlmostEqual(hits[0]["distance"], 6.0)

    def test_range_search_cosine(self):
        hits = self.client.search("docs", [[1.0, 0.0, 0.0, 0.0]], limit=10,
                                  radius=0.5)[0]
        self.assertTrue(all(hit["distance"] >= 0.5 for hit in hits))
        self.assertTrue(hits)

    def test_range_search_l2(self):
        self.client.create_collection("l2range", schema=DEMO_SCHEMA, metric_type="L2")
        self.client.insert("l2range", [
            {"id": 1, "title": "a", "year": 1, "score": 1.0, "active": True,
             "vector": [0.1, 0.0, 0.0, 0.0]},
            {"id": 2, "title": "b", "year": 1, "score": 1.0, "active": True,
             "vector": [9.0, 0.0, 0.0, 0.0]}])
        hits = self.client.search("l2range", [[0.0, 0, 0, 0]], limit=10,
                                  radius=1.0)[0]
        self.assertEqual([hit["id"] for hit in hits], ["1"])

    def test_search_empty_collection(self):
        self.client.create_collection("empty", schema=DEMO_SCHEMA)
        self.assertEqual(self.client.search("empty", [[1.0, 0, 0, 0]],
                                            limit=3)[0], [])

    def test_release_blocks_search(self):
        self.client.release_collection("docs")
        with self.assertRaises(M.MilvusError):
            self.client.search("docs", [[1.0, 0, 0, 0]], limit=1)
        self.client.load_collection("docs")
        self.assertTrue(self.client.search("docs", [[1.0, 0, 0, 0]], limit=1)[0])


# ---------------------------------------------------------------------------
# partitions + aliases
# ---------------------------------------------------------------------------
class PartitionTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()
        self.client.create_partition("docs", "warm")

    def test_create_partition(self):
        self.assertIn("warm", self.client.list_partitions("docs"))

    def test_duplicate_partition(self):
        with self.assertRaises(M.MilvusError):
            self.client.create_partition("docs", "warm")

    def test_insert_into_partition(self):
        self.client.insert("docs", [{"id": 20, "title": "p", "year": 1,
                                     "score": 1.0, "active": True,
                                     "vector": [0, 0, 0, 1.0]}],
                           partition_name="warm")
        hits = self.client.search("docs", [[0, 0, 0, 1.0]], limit=5,
                                  partition_names=["warm"])[0]
        self.assertEqual([hit["id"] for hit in hits], ["20"])

    def test_unknown_partition(self):
        with self.assertRaises(M.MilvusError):
            self.client.insert("docs", [{"id": 21, "title": "p", "year": 1,
                                         "score": 1.0, "active": True,
                                         "vector": [0, 0, 0, 1.0]}],
                               partition_name="ghost")

    def test_has_partition(self):
        self.assertTrue(self.client.has_partition("docs", "warm"))
        self.assertFalse(self.client.has_partition("docs", "cold"))

    def test_drop_partition(self):
        self.client.drop_partition("docs", "warm")
        self.assertNotIn("warm", self.client.list_partitions("docs"))

    def test_default_partition_protected(self):
        with self.assertRaises(M.MilvusError):
            self.client.drop_partition("docs", "_default")

    def test_drop_partition_removes_rows(self):
        self.client.insert("docs", [{"id": 22, "title": "p", "year": 1,
                                     "score": 1.0, "active": True,
                                     "vector": [0, 0, 0, 1.0]}],
                           partition_name="warm")
        self.client.drop_partition("docs", "warm")
        self.assertEqual(self.client.get_collection_stats("docs")["row_count"], 4)

    def test_alias_read(self):
        self.client.create_alias("docs", "alias1")
        self.assertEqual(self.client.get_collection_stats("alias1")["row_count"], 4)

    def test_has_alias(self):
        self.client.create_alias("docs", "alias1")
        self.assertTrue(self.client.has_alias("alias1"))

    def test_list_aliases(self):
        self.client.create_alias("docs", "alias1")
        self.assertEqual(self.client.list_aliases("docs")["aliases"], ["alias1"])

    def test_alter_alias(self):
        self.client.create_collection("other", schema=DEMO_SCHEMA)
        self.client.create_alias("docs", "alias1")
        self.client.alter_alias("other", "alias1")
        self.assertEqual(self.client.list_aliases("other")["aliases"], ["alias1"])

    def test_alter_missing_alias(self):
        with self.assertRaises(M.MilvusError):
            self.client.alter_alias("docs", "nope")

    def test_drop_alias(self):
        self.client.create_alias("docs", "alias1")
        self.client.drop_alias("alias1")
        self.assertFalse(self.client.has_alias("alias1"))

    def test_drop_collection_drops_alias(self):
        self.client.create_alias("docs", "alias1")
        self.client.drop_collection("docs")
        self.assertFalse(self.client.has_alias("alias1"))


# ---------------------------------------------------------------------------
# sparse + BM25 + hybrid
# ---------------------------------------------------------------------------
class HybridTests(Base):
    def setUp(self):
        super().setUp()
        self.seed()

    def test_bm25_ranking(self):
        hits = self.client.full_text_search("docs", "title", "dell laptop",
                                            limit=2)[0]
        self.assertIn(hits[0]["id"], ("1", "4"))

    def test_bm25_filter(self):
        hits = self.client.full_text_search("docs", "title", "dell", limit=5,
                                            expr="year >= 2024")[0]
        self.assertEqual([hit["id"] for hit in hits], ["1"])

    def test_bm25_no_match(self):
        self.assertEqual(self.client.full_text_search("docs", "title",
                                                      "zzzzz", limit=3)[0], [])

    def test_bm25_needs_varchar(self):
        with self.assertRaises(M.MilvusError):
            self.client.full_text_search("docs", "score", "1", limit=2)

    def test_hybrid_rrf(self):
        hits = self.client.hybrid_search(
            "docs", [{"data": [[1.0, 0, 0, 0]], "limit": 2},
                     {"data": [[0, 1.0, 0, 0]], "limit": 2}],
            ranker=M.RRFReranker(60), limit=3)[0]
        self.assertEqual(len(hits), 3)
        self.assertEqual(hits[0]["rank"], 0)

    def test_hybrid_weighted(self):
        hits = self.client.hybrid_search(
            "docs", [{"data": [[1.0, 0, 0, 0]], "limit": 2},
                     {"data": [[0, 1.0, 0, 0]], "limit": 2}],
            ranker=M.WeightedRanker(0.9, 0.1), limit=2)[0]
        self.assertEqual(hits[0]["id"], "1")

    def test_hybrid_needs_requests(self):
        with self.assertRaises(M.MilvusError):
            self.client.hybrid_search("docs", [])

    def test_hybrid_ranker_dict(self):
        hits = self.client.hybrid_search(
            "docs", [{"data": [[1.0, 0, 0, 0]], "limit": 2}],
            ranker={"ranker": "weighted", "weights": [1.0]}, limit=1)[0]
        self.assertEqual(len(hits), 1)

    def test_sparse_collection(self):
        self.client.create_collection(
            "sparse", schema=[{"name": "id", "type": "INT64", "primary": True},
                              {"name": "s", "type": "SPARSE_FLOAT_VECTOR"}],
            metric_type="IP")
        self.client.insert("sparse", [{"id": 1, "s": {1: 1.0, 2: 0.5}},
                                      {"id": 2, "s": {3: 2.0}}])
        hits = self.client.search("sparse", [{1: 1.0}], anns_field="s", limit=2)[0]
        self.assertEqual(hits[0]["id"], "1")

    def test_sparse_bad_payload(self):
        self.client.create_collection(
            "sparse2", schema=[{"name": "id", "type": "INT64", "primary": True},
                               {"name": "s", "type": "SPARSE_FLOAT_VECTOR"}])
        with self.assertRaises(M.MilvusError):
            self.client.insert("sparse2", [{"id": 1, "s": [1.0, 2.0]}])

    def test_ranker_describe(self):
        self.assertEqual(M.RRFReranker(20).describe()["k"], 20)
        self.assertEqual(M.WeightedRanker(0.5, 0.5).describe()["ranker"], "weighted")

    def test_ranker_rejects_garbage(self):
        with self.assertRaises(M.MilvusError):
            M._ranker_of(object(), 2)

    def test_bm25_scores_empty(self):
        self.assertEqual(M.bm25_scores("x", []), {})
        self.assertEqual(M.bm25_scores("", [("a", "text")]), {})


# ---------------------------------------------------------------------------
# persistence + audit
# ---------------------------------------------------------------------------
class PersistenceTests(Base):
    def test_reload_keeps_rows(self):
        self.seed()
        other = M.MilvusClient(uri=str(self.client.path))
        self.assertEqual(other.get_collection_stats("docs")["row_count"], 4)

    def test_reload_keeps_search(self):
        self.seed()
        other = M.MilvusClient(uri=str(self.client.path))
        hits = other.search("docs", [[1.0, 0, 0, 0]], limit=1)[0]
        self.assertEqual(hits[0]["id"], "1")

    def test_reload_keeps_aliases(self):
        self.client.create_alias("docs", "a1")
        other = M.MilvusClient(uri=str(self.client.path))
        self.assertTrue(other.has_alias("a1"))

    def test_state_version(self):
        state = json.loads(self.client.path.read_text(encoding="utf-8"))
        self.assertEqual(state["version"], M.VERSION)

    def test_corrupt_state_recovers(self):
        self.client.path.write_text("{bad", encoding="utf-8")
        self.assertEqual(M.MilvusClient(uri=str(self.client.path)).list_collections(), [])

    def test_audit_ok(self):
        self.seed()
        self.client.search("docs", [[1.0, 0, 0, 0]], limit=1)
        self.assertTrue(M.verify_audit()["ok"])

    def test_audit_has_ops(self):
        self.seed()
        ops = {row["op"] for row in M.audit_tail(50)}
        self.assertIn("insert", ops)
        self.assertIn("search", ops)

    def test_flush(self):
        self.client.flush("docs")
        self.assertTrue(self.client.path.exists())


# ---------------------------------------------------------------------------
# tool + router
# ---------------------------------------------------------------------------
class ToolTests(unittest.TestCase):
    def setUp(self):
        M.reset_client()
        M.get_client()._save(M._blank_state())
        M._drop_index_cache()

    def test_check(self):
        self.assertIn("MILVUS NATIVE", M.tool_milvus_native("check"))

    def test_bad_op(self):
        self.assertTrue(M.tool_milvus_native("nope").startswith("❌"))

    def test_create_insert_search(self):
        M.tool_milvus_native("create", collection="t1", dim=4)
        vec = M.embed_text("hello world", 4)
        payload = json.dumps([{"id": 1, "vector": vec}])
        self.assertIn("inserted 1", M.tool_milvus_native("insert", collection="t1",
                                                         rows=payload))
        found = M.tool_milvus_native("search", collection="t1",
                                     vector=json.dumps(vec), k=1)
        self.assertIn('"1"', found)

    def test_create_duplicate_message(self):
        M.tool_milvus_native("create", collection="t2", dim=4)
        self.assertIn("❌", M.tool_milvus_native("create", collection="t2", dim=4))

    def test_query_tool(self):
        M.tool_milvus_native("create", collection="t3", dim=4)
        M.tool_milvus_native("insert", collection="t3",
                             rows=json.dumps([{"id": 1, "vector": [1, 0, 0, 0]}]))
        out = M.tool_milvus_native("query", collection="t3", expr="id == 1")
        self.assertIn('"id": 1', out)

    def test_count_tool(self):
        M.tool_milvus_native("create", collection="t4", dim=4)
        self.assertIn("count(t4)=0", M.tool_milvus_native("count", collection="t4"))

    def test_describe_tool(self):
        M.tool_milvus_native("create", collection="t5", dim=4)
        self.assertIn("FLOAT_VECTOR",
                      M.tool_milvus_native("describe", collection="t5"))

    def test_delete_tool(self):
        M.tool_milvus_native("create", collection="t6", dim=4)
        M.tool_milvus_native("insert", collection="t6",
                             rows=json.dumps([{"id": 1, "vector": [1, 0, 0, 0]}]))
        self.assertIn("deleted 1", M.tool_milvus_native("delete", collection="t6",
                                                        ids=[1]))

    def test_verify_tool(self):
        self.assertTrue(json.loads(M.tool_milvus_native("verify"))["ok"])

    def test_stats_tool(self):
        self.assertIn("collections", json.loads(M.tool_milvus_native("stats")))

    def test_demo_tool(self):
        self.assertIn("checks", M.tool_milvus_native("demo"))

    def test_router_none_for_other_text(self):
        self.assertIsNone(M.handle_milvus_native_command("hello"))

    def test_router_check(self):
        self.assertIn("MILVUS NATIVE", M.handle_milvus_native_command("milvus_native"))

    def test_router_create_search(self):
        M.handle_milvus_native_command("milvusdb create rc1 4")
        vec = M.embed_text("hello", 4)
        M.handle_milvus_native_command(
            "milvus_vec insert rc1 " + json.dumps([{"id": 1, "vector": vec}]))
        out = M.handle_milvus_native_command(
            "milvus_vec search rc1 " + json.dumps(vec) + " 1")
        self.assertIn("1", out)

    def test_router_inserttext(self):
        M.handle_milvus_native_command("milvus_native createtext rc2 4")
        out = M.handle_milvus_native_command(
            "milvus_native inserttext rc2 7 hassan likes cricket")
        self.assertIn("✅", out)

    def test_router_count_and_get(self):
        M.handle_milvus_native_command("milvus_native createtext rc3 4")
        M.handle_milvus_native_command("milvus_native inserttext rc3 1 hello")
        self.assertIn("count(rc3)=1", M.handle_milvus_native_command(
            "milvus_native count rc3"))
        self.assertIn('"id": 1', M.handle_milvus_native_command(
            "milvus_native get rc3 1"))

    def test_router_query(self):
        M.handle_milvus_native_command("milvus_native createtext rc4 4")
        M.handle_milvus_native_command("milvus_native inserttext rc4 1 hello")
        self.assertIn('"id": 1', M.handle_milvus_native_command(
            'milvus_native query rc4 id == 1'))

    def test_router_fulltext(self):
        M.handle_milvus_native_command("milvus_native createtext rc5 4")
        M.handle_milvus_native_command(
            "milvus_native inserttext rc5 1 hassan likes cricket")
        out = M.handle_milvus_native_command(
            "milvus_native fulltext rc5 title cricket")
        self.assertIn("1", out)

    def test_router_collections(self):
        M.handle_milvus_native_command("milvus_native create rc6 4")
        self.assertIn("rc6", M.handle_milvus_native_command(
            "milvus_native collections"))

    def test_inserttext_needs_text_field(self):
        M.handle_milvus_native_command("milvus_native create rc7 4")
        self.assertIn("❌", M.handle_milvus_native_command(
            "milvus_native inserttext rc7 1 hello"))

    def test_router_unknown(self):
        self.assertIn("commands:", M.handle_milvus_native_command(
            "milvus_native teleport"))


# ---------------------------------------------------------------------------
# demo / bench
# ---------------------------------------------------------------------------
class DemoBenchTests(unittest.TestCase):
    def test_demo_all_checks(self):
        text = M.demo()
        self.assertIn("31/31", text)
        self.assertNotIn("❌", text)

    def test_bench_keys(self):
        payload = M.bench(30, 2)
        for key in ("rows", "insert_ms_per_row", "search_ms", "state_mb"):
            self.assertIn(key, payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
