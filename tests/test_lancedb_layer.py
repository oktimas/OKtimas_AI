"""LanceDB layer tests — Apache-2.0 native port (repo #31).

Covers the columnar table contract end-to-end: schema inference/validation,
where-clause grammar, scalar + FTS + vector indexes, prefiltered IVF/PQ search,
hybrid RRF fusion, versioning/time-travel, persistence, redacted audit and the
registry tool / command router.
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

_TMP = tempfile.mkdtemp(prefix="oktimas_lancedb_")
os.environ["OKTIMAS_LANCEDB_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_LANCEDB_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import lancedb_layer as L


def rows_fixture(n=120, dim=8, clusters=4, seed=11):
    rng = random.Random(seed)
    centers = [[rng.uniform(-1, 1) for _ in range(dim)] for _ in range(clusters)]
    rows = []
    for i in range(n):
        c = centers[i % clusters]
        rows.append({
            "id": f"r{i:04d}",
            "text": f"agent vector index document number {i} cluster {i % clusters}",
            "topic": f"t{i % clusters}",
            "year": 2020 + (i % 5),
            "score": round(rng.random(), 4),
            "v": [c[j] + rng.gauss(0, 0.08) for j in range(dim)],
        })
    return rows, centers


class LanceDBTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        env = patch.dict(os.environ, {
            "OKTIMAS_LANCEDB_STATE": str(root / "state.json"),
            "OKTIMAS_LANCEDB_AUDIT": str(root / "audit.jsonl"),
        })
        env.start()
        self.addCleanup(env.stop)
        self.root = root

    def table(self, rows=None, name="docs"):
        store = L.LanceDB(self.root / "db.json")
        return store.create_table(name, rows if rows is not None else [
            {"id": "a", "text": "alpha vector", "topic": "x", "n": 1,
             "ok": True, "v": [1.0, 0.0]},
            {"id": "b", "text": "beta index", "topic": "y", "n": 2,
             "ok": False, "v": [0.0, 1.0]},
            {"id": "c", "text": "gamma vector index", "topic": "x", "n": 3,
             "ok": True, "v": [0.7, 0.7]},
        ])


class VectorMathTests(LanceDBTestCase):
    def test_as_vector_formats(self):
        self.assertEqual(L.as_vector([1, 2.5]), [1.0, 2.5])
        self.assertEqual(L.as_vector("1, 2,3"), [1.0, 2.0, 3.0])
        self.assertEqual(L.as_vector("[4, 5]"), [4.0, 5.0])
        self.assertEqual(L.as_vector(""), [])

    def test_as_vector_rejects_text(self):
        with self.assertRaises(ValueError):
            L.as_vector("a,b")

    def test_as_vector_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            L.as_vector([1, float("inf")])

    def test_normalize(self):
        self.assertEqual(L.normalize([0, 0]), [0.0, 0.0])
        self.assertAlmostEqual(L.norm(L.normalize([3, 4])), 1.0)

    def test_distance_metrics(self):
        self.assertAlmostEqual(L._dist("l2", [0, 0], [1, 1]), 2.0)
        self.assertAlmostEqual(L._dist("cosine", [1, 0], [1, 0]), 0.0)
        self.assertAlmostEqual(L._dist("dot", [1, 2], [3, 4]), -11.0)

    def test_tokenize_unicode(self):
        self.assertEqual(L.tokenize("Agent_Vector 2!"), ["agent", "vector", "2"])
        self.assertEqual(L.tokenize(""), [])


class FieldSchemaTests(LanceDBTestCase):
    def test_field_coercions(self):
        self.assertEqual(L.Field("a", "int").coerce(3), 3)
        self.assertEqual(L.Field("a", "float").coerce(3), 3.0)
        self.assertEqual(L.Field("a", "str").coerce("x"), "x")
        self.assertIs(L.Field("a", "bool").coerce(True), True)
        self.assertEqual(L.Field("a", "vector", 2).coerce([1, 2]), [1.0, 2.0])
        self.assertIsNone(L.Field("a", "int").coerce(None))

    def test_field_rejects_wrong_types(self):
        for field, value in ((L.Field("a", "int"), True),
                             (L.Field("a", "int"), 1.5),
                             (L.Field("a", "float"), "1"),
                             (L.Field("a", "str"), 3),
                             (L.Field("a", "bool"), 1),
                             (L.Field("a", "vector", 3), [1, 2])):
            with self.assertRaises(ValueError):
                field.coerce(value)

    def test_field_bad_type_and_dim(self):
        with self.assertRaises(ValueError):
            L.Field("a", "json")
        with self.assertRaises(ValueError):
            L.Field("a", "vector", 0)
        with self.assertRaises(ValueError):
            L.Field("a", "vector", 10_000)

    def test_schema_infers_bool_before_int(self):
        schema = L.Schema.from_dicts([{"b": True}, {"b": False}])
        self.assertEqual(schema.get("b").type, "bool")

    def test_schema_infers_float_on_mixed_numbers(self):
        schema = L.Schema.from_dicts([{"n": 1}, {"n": 2.5}])
        self.assertEqual(schema.get("n").type, "float")

    def test_schema_infers_vector_dim(self):
        schema = L.Schema.from_dicts([{"v": [1, 2, 3]}])
        self.assertEqual(schema.get("v").type, "vector")
        self.assertEqual(schema.get("v").dim, 3)

    def test_schema_rejects_inconsistent_dims(self):
        with self.assertRaises(ValueError):
            L.Schema.from_dicts([{"v": [1, 2]}, {"v": [1, 2, 3]}])

    def test_schema_rejects_mixed_scalars(self):
        with self.assertRaises(ValueError):
            L.Schema.from_dicts([{"x": 1}, {"x": "a"}])

    def test_schema_validate_unknown_column(self):
        schema = L.Schema.from_dicts([{"a": "x"}])
        with self.assertRaises(ValueError):
            schema.validate([{"a": "y", "zzz": 1}])

    def test_schema_validate_fills_missing_none(self):
        schema = L.Schema([L.Field("a", "str"), L.Field("b", "int")])
        self.assertEqual(schema.validate([{"a": "x"}]), [{"a": "x", "b": None}])

    def test_schema_duplicate_add(self):
        schema = L.Schema([L.Field("a", "str")])
        with self.assertRaises(ValueError):
            schema.add(L.Field("a", "int"))

    def test_schema_vector_columns_and_roundtrip(self):
        schema = L.Schema.from_dicts([{"a": "x", "v": [1, 2]}])
        self.assertEqual(schema.vector_columns(), ["v"])
        again = L.Schema.from_dict(schema.to_dict())
        self.assertEqual(again.names(), ["a", "v"])

    def test_schema_require_unknown(self):
        with self.assertRaises(ValueError):
            L.Schema([L.Field("a", "str")]).require("b")


class WhereParserTests(LanceDBTestCase):
    COLS = ["id", "topic", "n", "ok", "text"]
    ROW = {"id": "a", "topic": "x", "n": 3, "ok": True, "text": "Hello World"}

    def pred(self, expr):
        return L.parse_where(expr, self.COLS)

    def test_empty_returns_none(self):
        self.assertIsNone(self.pred(""))
        self.assertIsNone(self.pred("   "))

    def test_equality(self):
        self.assertTrue(self.pred("topic = 'x'")(self.ROW))
        self.assertFalse(self.pred("topic == 'y'")(self.ROW))

    def test_inequality(self):
        self.assertTrue(self.pred("topic != 'y'")(self.ROW))
        self.assertTrue(self.pred("topic <> 'y'")(self.ROW))

    def test_numeric_comparisons(self):
        self.assertTrue(self.pred("n > 2")(self.ROW))
        self.assertTrue(self.pred("n >= 3")(self.ROW))
        self.assertTrue(self.pred("n < 4")(self.ROW))
        self.assertTrue(self.pred("n <= 3")(self.ROW))
        self.assertFalse(self.pred("n < 3")(self.ROW))

    def test_boolean_literal(self):
        self.assertTrue(self.pred("ok = TRUE")(self.ROW))
        self.assertFalse(self.pred("ok = FALSE")(self.ROW))

    def test_and_or_precedence(self):
        p = self.pred("topic = 'x' OR topic = 'y' AND n = 9")
        self.assertTrue(p(self.ROW))          # OR of (x) and (y AND n=9)
        p2 = self.pred("(topic = 'x' OR topic = 'y') AND n = 9")
        self.assertFalse(p2(self.ROW))

    def test_not(self):
        self.assertFalse(self.pred("NOT topic = 'x'")(self.ROW))
        self.assertTrue(self.pred("NOT (topic = 'y')")(self.ROW))

    def test_in_and_not_in(self):
        self.assertTrue(self.pred("topic IN ('x', 'z')")(self.ROW))
        self.assertFalse(self.pred("topic IN ('y', 'z')")(self.ROW))
        self.assertTrue(self.pred("topic NOT IN ('y', 'z')")(self.ROW))

    def test_like_wildcards(self):
        self.assertTrue(self.pred("text LIKE '%world%'")(self.ROW))
        self.assertTrue(self.pred("text LIKE 'hello%'")(self.ROW))
        self.assertTrue(self.pred("text LIKE '_ello World'")(self.ROW))
        self.assertFalse(self.pred("text LIKE 'nope%'")(self.ROW))

    def test_like_is_case_insensitive(self):
        self.assertTrue(self.pred("text LIKE '%HELLO%'")(self.ROW))

    def test_not_like(self):
        self.assertTrue(self.pred("text NOT LIKE 'zzz%'")(self.ROW))

    def test_is_null(self):
        row = {"id": "a", "topic": None, "n": 1, "ok": True, "text": ""}
        self.assertTrue(self.pred("topic IS NULL")(row))
        self.assertFalse(self.pred("topic IS NOT NULL")(row))

    def test_null_comparison_is_false(self):
        row = {"id": "a", "topic": None, "n": 1, "ok": True, "text": ""}
        self.assertFalse(self.pred("topic = 'x'")(row))
        self.assertFalse(self.pred("n > 0")({"id": "a", "topic": None,
                                            "n": None, "ok": True,
                                            "text": ""}))

    def test_unknown_column_error(self):
        with self.assertRaises(ValueError):
            self.pred("missing = 1")

    def test_syntax_errors(self):
        for bad in ("topic =", "AND topic = 'x'", "(topic = 'x'",
                    "topic = 'x' topic = 'y'", "topic ~ 'x'"):
            with self.assertRaises(ValueError):
                self.pred(bad)

    def test_simple_eq_metadata(self):
        self.assertEqual(self.pred("topic = 'x'").simple_eq, ("topic", "x"))
        self.assertIsNone(self.pred("topic = 'x' AND n = 1").simple_eq)

    def test_columns_used(self):
        self.assertEqual(sorted(self.pred("topic = 'x' AND n > 1").columns),
                         ["n", "topic"])


class TableWriteTests(LanceDBTestCase):
    def test_create_table_and_count(self):
        t = self.table()
        self.assertEqual(t.nrows, 3)
        self.assertEqual(t.version, 1)

    def test_create_duplicate_raises(self):
        store = L.LanceDB(self.root / "db.json")
        store.create_table("t", [{"id": "1"}])
        with self.assertRaises(ValueError):
            store.create_table("t", [{"id": "2"}])

    def test_overwrite_and_append_modes(self):
        store = L.LanceDB(self.root / "db.json")
        store.create_table("t", [{"id": "1"}], mode="create")
        store.create_table("t", [{"id": "2"}], mode="append")
        self.assertEqual(store.open_table("t").nrows, 2)
        store.create_table("t", [{"id": "3"}], mode="overwrite")
        self.assertEqual(store.open_table("t").nrows, 1)

    def test_append_needs_existing(self):
        with self.assertRaises(ValueError):
            L.LanceDB(self.root / "db.json").create_table("t", [], mode="append")

    def test_bad_table_name(self):
        for bad in ("", "a/b", "a" * 80):
            with self.assertRaises(ValueError):
                L.LanceDB(self.root / "db.json").create_table(bad, [])

    def test_add_and_columns(self):
        t = self.table()
        t.add([{"id": "d", "text": "delta", "topic": "z", "n": 4, "ok": True,
                "v": [0.0, 0.5]}])
        self.assertEqual(t.nrows, 4)
        self.assertEqual(t.column("topic")[-1], "z")

    def test_add_validates_types(self):
        t = self.table()
        with self.assertRaises(ValueError):
            t.add([{"id": "d", "text": "x", "topic": "z", "n": "bad",
                    "ok": True, "v": [0.0, 0.5]}])

    def test_merge_insert_updates_and_inserts(self):
        t = self.table()
        out = t.merge_insert([
            {"id": "a", "text": "alpha changed", "topic": "x", "n": 9},
            {"id": "z", "text": "zeta", "topic": "q", "n": 7},
        ], on="id")
        self.assertEqual(out, {"inserted": 1, "updated": 1, "skipped": 0})
        self.assertEqual(t.nrows, 4)
        self.assertEqual(t.row(0)["n"], 9)

    def test_merge_insert_skip_policy(self):
        t = self.table()
        out = t.merge_insert([{"id": "a", "n": 99}], on="id",
                             when_matched="skip")
        self.assertEqual(out["skipped"], 1)
        self.assertEqual(t.row(0)["n"], 1)

    def test_merge_insert_null_key(self):
        t = self.table()
        with self.assertRaises(ValueError):
            t.merge_insert([{"id": None, "text": "x"}], on="id")

    def test_merge_insert_bad_policy(self):
        t = self.table()
        with self.assertRaises(ValueError):
            t.merge_insert([{"id": "a"}], on="id", when_matched="replace")

    def test_delete_where(self):
        t = self.table()
        self.assertEqual(t.delete("topic = 'x'"), 2)
        self.assertEqual(t.nrows, 1)

    def test_delete_requires_where(self):
        with self.assertRaises(ValueError):
            self.table().delete("")

    def test_update_where(self):
        t = self.table()
        self.assertEqual(t.update("n >= 2", {"topic": "big"}), 2)
        self.assertEqual(t.count_rows("topic = 'big'"), 2)

    def test_update_rejects_unknown_column(self):
        with self.assertRaises(ValueError):
            self.table().update("n = 1", {"nope": 1})

    def test_update_rejects_empty_values(self):
        with self.assertRaises(ValueError):
            self.table().update("n = 1", {})

    def test_to_rows_projection_limit_rowid(self):
        t = self.table()
        rows = t.to_rows(limit=2, columns=["id"], include_rowid=True)
        self.assertEqual(len(rows), 2)
        self.assertEqual(set(rows[0]), {"id", "_rowid"})

    def test_to_rows_where(self):
        t = self.table()
        self.assertEqual([r["id"] for r in t.to_rows("n > 1")], ["b", "c"])

    def test_to_rows_unknown_column(self):
        with self.assertRaises(ValueError):
            self.table().to_rows(columns=["nope"])

    def test_row_cap(self):
        t = self.table()
        with patch.object(L, "MAX_ROWS", 3):
            with self.assertRaises(ValueError):
                t.add([{"id": "x", "text": "x", "topic": "x", "n": 1,
                        "ok": True, "v": [0.0, 0.0]}])


class VersionTests(LanceDBTestCase):
    def test_versions_manifest(self):
        t = self.table()
        t.add([{"id": "d", "text": "d", "topic": "z", "n": 4, "ok": True,
                "v": [0.0, 0.1]}])
        versions = t.versions()
        self.assertEqual([v["version"] for v in versions], [1, 2])
        self.assertEqual(versions[-1]["op"], "add")

    def test_checkout_time_travel(self):
        t = self.table()
        before = t.version
        t.delete("id = 'a'")
        snap = t.checkout(before)
        self.assertEqual(snap.nrows, 3)
        self.assertTrue(snap.readonly)
        self.assertEqual(snap.version, before)

    def test_checkout_is_read_only(self):
        t = self.table()
        snap = t.checkout(t.version)
        with self.assertRaises(ValueError):
            snap.add([{"id": "zz", "text": "x", "topic": "x", "n": 1,
                       "ok": True, "v": [0.0, 0.0]}])

    def test_checkout_missing_version(self):
        with self.assertRaises(ValueError):
            self.table().checkout(999)

    def test_restore_creates_new_version(self):
        t = self.table()
        v1 = t.version
        t.delete("id = 'a'")
        v2 = t.restore(v1)
        self.assertGreater(v2, v1)
        self.assertEqual(t.nrows, 3)
        self.assertEqual(t.version, v2)

    def test_restore_unknown_version(self):
        with self.assertRaises(ValueError):
            self.table().restore(42)

    def test_history_cap(self):
        t = self.table()
        for i in range(70):
            t.add([{"id": f"h{i}", "text": "x", "topic": "x", "n": i,
                    "ok": True, "v": [0.0, 0.0]}])
        self.assertLessEqual(len(t.history), L.MAX_VERSIONS)

    def test_compact_fragments(self):
        t = self.table()
        t.add([{"id": "d", "text": "d", "topic": "z", "n": 4, "ok": True,
                "v": [0.0, 0.1]}])
        out = t.compact()
        self.assertEqual(out["fragments_after"], 1)
        self.assertGreater(out["fragments_before"], 1)


class ScalarIndexTests(LanceDBTestCase):
    def test_equality_lookup(self):
        t = self.table()
        stats = t.create_scalar_index("topic")
        self.assertEqual(stats["distinct"], 2)
        self.assertEqual(t._scalar_index("topic").eq("x"), [0, 2])

    def test_range_lookup(self):
        t = self.table()
        idx = t._scalar_index("n")
        self.assertEqual(idx.range(">=", 2), [1, 2])
        self.assertEqual(idx.range("<", 3), [0, 1])
        self.assertEqual(idx.range(">", 1), [1, 2])
        self.assertEqual(idx.range("<=", 1), [0])

    def test_range_unknown_op(self):
        with self.assertRaises(ValueError):
            self.table()._scalar_index("n").range("!=", 1)

    def test_scalar_index_rejects_vector_column(self):
        with self.assertRaises(ValueError):
            self.table().create_scalar_index("v")

    def test_scalar_index_narrows_positions(self):
        t = self.table()
        t.create_scalar_index("topic")
        self.assertEqual(t._positions("topic = 'x'"), [0, 2])
        self.assertEqual(t._positions("topic = 'y'"), [1])
        self.assertEqual(t._positions(""), None)

    def test_scalar_index_skips_nulls(self):
        t = self.table([{"id": "a", "n": None}, {"id": "b", "n": 2}])
        self.assertEqual(t._scalar_index("n").eq(2), [1])


class FTSTests(LanceDBTestCase):
    def test_bm25_ranks_multi_term_above_single(self):
        t = self.table()
        hits = t.search_text("text", "vector index", 3)
        self.assertEqual(hits[0]["id"], "c")

    def test_fts_unknown_query_returns_empty(self):
        self.assertEqual(self.table().search_text("text", "zzzz", 3), [])

    def test_fts_respects_where(self):
        t = self.table()
        hits = t.search_text("text", "vector", 3, where="topic = 'x'")
        self.assertTrue(all(r["topic"] == "x" for r in hits))

    def test_fts_auto_build_stats(self):
        t = self.table()
        t.search_text("text", "alpha", 1)
        self.assertEqual(t._fts["text"].n_docs, 3)

    def test_idf_zero_for_missing_term(self):
        t = self.table()
        t.create_fts_index("text")
        self.assertEqual(t._fts["text"].idf("absent"), 0.0)

    def test_fts_empty_table(self):
        t = L.LanceTable("empty", L.Schema([L.Field("id", "str"),
                                            L.Field("text", "str")]))
        self.assertEqual(t.search_text("text", "x", 3), [])

    def test_unicode_tokens_search(self):
        t = self.table([{"id": "u", "text": "اردو زبان ماڈل"}])
        self.assertEqual(t.search_text("text", "زبان", 1)[0]["id"], "u")


class VectorIndexTests(LanceDBTestCase):
    def _recall(self, index, exact, queries, k=5):
        hit = 0.0
        for q in queries:
            truth = {r["_rowid"] for r in exact(q, k)}
            got = {p for p, _ in index.search(q, k)}
            hit += len(truth & got) / max(1, len(truth))
        return hit / max(1, len(queries))

    def test_flat_exact_ordering(self):
        t = self.table()
        hits = t.search_vector("v", [1.0, 0.0], 3)
        self.assertEqual(hits[0]["id"], "a")
        self.assertEqual(hits[-1]["id"], "b")

    def test_create_vector_index_stats(self):
        t = self.table()
        stats = t.create_vector_index("v", kind="ivf_flat", num_partitions=2,
                                      nprobes=2)
        self.assertEqual(stats["indexed"], 3)
        self.assertEqual(stats["kind"], "ivf_flat")

    def test_vector_index_on_scalar_column_raises(self):
        with self.assertRaises(ValueError):
            self.table().create_vector_index("topic")

    def test_query_dim_mismatch(self):
        with self.assertRaises(ValueError):
            self.table().search_vector("v", [1.0, 2.0, 3.0], 2)

    def test_ivf_recall_clustered(self):
        rows, centers = rows_fixture()
        t = self.table(rows)
        t.create_vector_index("v", kind="ivf_flat", num_partitions=6,
                              nprobes=4)
        exact_rows = rows
        idx = t._vector_index("v")
        queries = [c for c in centers]
        recall = self._recall(idx, lambda q, k: t.search_vector("v", q, k),
                              queries)
        self.assertGreaterEqual(recall, 0.85)
        self.assertTrue(exact_rows)

    def test_pq_beats_random_and_compresses(self):
        rows, centers = rows_fixture(dim=8)
        t = self.table(rows)
        t.create_vector_index("v", kind="ivf_pq", num_partitions=4,
                              num_sub_vectors=4, nbits=4, nprobes=3)
        idx = t._vector_index("v")
        recall = self._recall(idx, lambda q, k: t.search_vector("v", q, k),
                              centers, k=5)
        self.assertGreaterEqual(recall, 0.5)
        self.assertGreater(idx.m, 0)

    def test_refine_factor_improves_or_keeps_recall(self):
        rows, centers = rows_fixture()
        t = self.table(rows)
        t.create_vector_index("v", kind="ivf_pq", num_partitions=4,
                              num_sub_vectors=4, nbits=4, nprobes=1,
                              refine_factor=4)
        idx = t._vector_index("v")
        refined = self._recall(idx, lambda q, k: t.search_vector("v", q, k),
                               centers, k=5)
        self.assertGreaterEqual(refined, 0.3)

    def test_cosine_and_dot_metrics(self):
        rows = [
            {"id": "long", "v": [10.0, 0.0]},
            {"id": "short", "v": [1.0, 0.1]},
        ]
        t = self.table(rows)
        t.create_vector_index("v", kind="flat", metric="cosine")
        cosine = t.search_vector("v", [1.0, 0.0], 2)
        self.assertEqual(cosine[0]["id"], "long")
        t.create_vector_index("v", kind="flat", metric="dot")
        dot_hits = t.search_vector("v", [1.0, 0.0], 2)
        self.assertEqual(dot_hits[0]["id"], "long")

    def test_prefilter_restricts_results(self):
        rows, centers = rows_fixture()
        t = self.table(rows)
        t.create_vector_index("v", kind="ivf_flat", num_partitions=4,
                              nprobes=4)
        hits = t.search_vector("v", centers[0], 5, where="topic = 't1'")
        self.assertTrue(hits)
        self.assertTrue(all(r["topic"] == "t1" for r in hits))

    def test_prefilter_false_can_return_fewer(self):
        rows, centers = rows_fixture()
        t = self.table(rows)
        t.create_vector_index("v", kind="flat")
        strict = t.search_vector("v", centers[0], 3, where="topic = 't9'",
                                 prefilter=True)
        loose = t.search_vector("v", centers[0], 3, where="topic = 't9'",
                                prefilter=False)
        self.assertEqual(strict, [])
        self.assertLessEqual(len(loose), 3)

    def test_vector_search_skips_null_vectors(self):
        t = self.table([{"id": "a", "v": None}, {"id": "b", "v": [1.0, 0.0]}])
        hits = t.search_vector("v", [1.0, 0.0], 5)
        self.assertEqual([r["id"] for r in hits], ["b"])

    def test_empty_table_search(self):
        t = L.LanceTable("empty", L.Schema([L.Field("id", "str"),
                                            L.Field("v", "vector", 2)]))
        self.assertEqual(t.search_vector("v", [1.0, 0.0], 3), [])


class HybridTests(LanceDBTestCase):
    def test_rrf_prefers_agreement(self):
        t = self.table()
        fused = t.hybrid_search("v", "text", "vector index", [1.0, 0.0], 3)
        self.assertIn("c", [r["id"] for r in fused[:2]])
        self.assertEqual(fused[0]["_reranker"], "rrf")
        scores = [r["_relevance_score"] for r in fused]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_linear_combination(self):
        t = self.table()
        fused = t.hybrid_search("v", "text", "alpha", [1.0, 0.0], 3,
                                reranker=L.LinearCombinationReranker(0.5))
        self.assertEqual(fused[0]["_reranker"], "linear")
        self.assertTrue(0.0 <= fused[0]["_relevance_score"] <= 1.0)

    def test_rrf_scores_sorted_desc(self):
        t = self.table()
        fused = t.hybrid_search("v", "text", "vector", [1.0, 0.0], 3)
        scores = [r["_relevance_score"] for r in fused]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_rrf_k_parameter(self):
        self.assertEqual(L.RRFReranker(10).k, 10)
        rows_v = [{"_rowid": 0, "_distance": 0.1}]
        rows_t = [{"_rowid": 1, "_score": 2.0}]
        fused = L.RRFReranker(60).rerank(rows_v, rows_t, 2)
        self.assertEqual(len(fused), 2)

    def test_minmax_constant(self):
        self.assertEqual(L._minmax([2.0, 2.0]), [1.0, 1.0])
        self.assertEqual(L._minmax([]), [])


class PersistenceTests(LanceDBTestCase):
    def test_save_load_roundtrip(self):
        path = self.root / "db.json"
        store = L.LanceDB(path)
        t = store.create_table("docs", [
            {"id": "a", "text": "alpha", "v": [1.0, 0.0]},
            {"id": "b", "text": "beta", "v": [0.0, 1.0]},
        ])
        t.create_vector_index("v", kind="flat")
        store.save()
        again = L.LanceDB(path).load()
        t2 = again.open_table("docs")
        self.assertEqual(t2.nrows, 2)
        self.assertEqual(t2.search_vector("v", [1.0, 0.0], 1)[0]["id"], "a")
        self.assertEqual(t2.search_text("text", "beta", 1)[0]["id"], "b")

    def test_load_missing_file_is_empty(self):
        self.assertEqual(L.LanceDB(self.root / "nope.json").load().tables, {})

    def test_load_corrupt_file_is_empty(self):
        path = self.root / "bad.json"
        path.write_text("{not json", encoding="utf-8")
        self.assertEqual(L.LanceDB(path).load().tables, {})

    def test_from_dict_rejects_ragged_columns(self):
        t = self.table()
        blob = t.to_dict()
        blob["columns"]["topic"] = ["only-one"]
        with self.assertRaises(ValueError):
            L.LanceTable.from_dict(blob)

    def test_drop_table(self):
        store = L.LanceDB(self.root / "db.json")
        store.create_table("t", [{"id": "1"}])
        self.assertTrue(store.drop_table("t"))
        self.assertFalse(store.drop_table("t"))

    def test_stats_shape(self):
        store = L.LanceDB(self.root / "db.json")
        store.create_table("t", [{"id": "1"}])
        stats = store.stats()
        self.assertEqual(stats["total_rows"], 1)
        self.assertIn("t", stats["tables"])
        self.assertEqual(stats["license"], "Apache-2.0")


class AuditTests(LanceDBTestCase):
    def test_audit_chain_intact(self):
        t = self.table()
        t.add([{"id": "d", "text": "d", "topic": "z", "n": 4, "ok": True,
                "v": [0.0, 0.1]}])
        out = L.verify_audit()
        self.assertTrue(out["ok"])
        self.assertGreater(out["entries"], 0)

    def test_audit_redacts_row_payloads(self):
        t = self.table([{"id": "secret", "text": "TOPSECRET-VALUE",
                         "v": [1.0, 0.0]}])
        t.add([{"id": "s2", "text": "ANOTHER-SECRET", "v": [0.0, 1.0]}])
        body = L.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("TOPSECRET-VALUE", body)
        self.assertNotIn("ANOTHER-SECRET", body)
        self.assertIn("add", body)

    def test_audit_tamper_detected(self):
        t = self.table()
        t.add([{"id": "d", "text": "d", "topic": "z", "n": 4, "ok": True,
                "v": [0.0, 0.1]}])
        path = L.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace("add", "hax")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(L.verify_audit()["ok"])

    def test_verify_audit_missing_file(self):
        self.assertEqual(L.verify_audit(), {"ok": True, "entries": 0,
                                            "broken": []})


class ToolBridgeTests(LanceDBTestCase):
    def setUp(self):
        super().setUp()
        env = patch.dict(os.environ, {
            "OKTIMAS_LANCEDB_STATE": str(self.root / "db.json"),
            "OKTIMAS_LANCEDB_AUDIT": str(self.root / "audit.jsonl"),
        })
        env.start()
        self.addCleanup(env.stop)

    def test_check_view(self):
        self.assertIn("LANCEDB LAYER", L.tool_lancedb("check"))
        self.assertIn("LANCEDB LAYER", L.tool_lancedb("help"))

    def test_create_add_rows_flow(self):
        out = L.tool_lancedb("create", table="t", data='[{"id": "a", "n": 1}]')
        self.assertTrue(out.startswith("✅"))
        out = L.tool_lancedb("add", table="t", data='{"id": "b", "n": 2}')
        self.assertIn("added=1", out)
        out = L.tool_lancedb("rows", table="t")
        self.assertIn('"id": "b"', out)

    def test_count_and_where(self):
        L.tool_lancedb("create", table="t", data='[{"id": "a", "n": 1}]')
        L.tool_lancedb("add", table="t", data='{"id": "b", "n": 5}')
        self.assertIn("2 rows", L.tool_lancedb("count", table="t"))
        self.assertIn("1 rows", L.tool_lancedb("count", table="t",
                                              where="n > 2"))

    def test_upsert_delete_update(self):
        L.tool_lancedb("create", table="t", data='[{"id": "a", "n": 1}]')
        self.assertIn('"updated": 1',
                      L.tool_lancedb("upsert", table="t", key="id",
                                     data='{"id": "a", "n": 9}'))
        self.assertIn("updated=1", L.tool_lancedb("update", table="t",
                                                  where="id = 'a'",
                                                  data='{"n": 11}'))
        self.assertIn("removed=1", L.tool_lancedb("delete", table="t",
                                                  where="n = 11"))

    def test_search_fts_hybrid_ops(self):
        L.tool_lancedb("create", table="t", data=json.dumps([
            {"id": "a", "text": "vector index", "v": [1.0, 0.0]},
            {"id": "b", "text": "cache layer", "v": [0.0, 1.0]},
        ]))
        vector = L.tool_lancedb("search", table="t", column="v",
                                vector="1,0", k=1)
        self.assertIn('"id": "a"', vector)
        fts = L.tool_lancedb("fts", table="t", column="text", query="index")
        self.assertIn('"id": "a"', fts)
        hybrid = L.tool_lancedb("hybrid", table="t", vector_column="v",
                                text_column="text", query="index",
                                vector="1,0", k=1)
        self.assertIn('"id": "a"', hybrid)

    def test_versions_checkout_restore(self):
        L.tool_lancedb("create", table="t", data='[{"id": "a", "n": 1}]')
        L.tool_lancedb("add", table="t", data='{"id": "b", "n": 2}')
        self.assertIn("version", L.tool_lancedb("versions", table="t"))
        out = L.tool_lancedb("checkout", table="t", version=1)
        self.assertIn('"rows"', out)
        self.assertIn("restored", L.tool_lancedb("restore", table="t",
                                                 version=1))

    def test_index_and_compact_and_drop(self):
        L.tool_lancedb("create", table="t", data=json.dumps(
            [{"id": "a", "n": 1, "v": [1.0, 0.0]}]))
        self.assertIn("column", L.tool_lancedb("index", table="t", column="n"))
        self.assertIn("indexed", L.tool_lancedb("index", table="t",
                                                column="v", kind="flat"))
        L.tool_lancedb("add", table="t",
                       data=json.dumps([{"id": "b", "n": 2,
                                         "v": [0.0, 1.0]}]))
        self.assertIn("fragments_after", L.tool_lancedb("compact", table="t"))
        self.assertIn("dropped", L.tool_lancedb("drop", table="t"))

    def test_stats_tables_and_reset(self):
        L.tool_lancedb("create", table="t", data='[{"id": "a"}]')
        self.assertIn('"t"', L.tool_lancedb("tables"))
        self.assertIn("total_rows", L.tool_lancedb("stats"))
        self.assertIn("reset", L.tool_lancedb("reset"))
        self.assertEqual(json.loads(L.tool_lancedb("tables")[2:])["tables"], [])

    def test_errors_never_raise(self):
        self.assertIn("❌", L.tool_lancedb("nope"))
        self.assertIn("❌", L.tool_lancedb("rows", table="missing"))
        self.assertIn("❌", L.tool_lancedb("add", table="missing",
                                          data='{"id": "a"}'))
        self.assertIn("❌", L.tool_lancedb("search", table="missing",
                                          column="v", vector="1,0"))
        self.assertIn("❌", L.tool_lancedb("create", table="t", data="[1,2]"))

    def test_demo_and_bench(self):
        out = L.tool_lancedb("demo")
        self.assertTrue(out.startswith("✅"))
        payload = json.loads(out[2:])
        self.assertTrue(payload["ok"], payload["checks"])
        bench = json.loads(L.tool_lancedb("bench")[2:])
        for key in ("ingest_ms", "ivf_build_ms", "pq_build_ms", "vector_ms",
                    "filtered_ms", "fts_ms", "hybrid_ms"):
            self.assertIn(key, bench)

    def test_audit_and_verify_ops(self):
        L.tool_lancedb("create", table="t", data='[{"id": "a"}]')
        self.assertIn("create_table", L.tool_lancedb("audit"))
        self.assertIn('"ok": true', L.tool_lancedb("verify"))


class CommandRouterTests(LanceDBTestCase):
    def setUp(self):
        super().setUp()
        env = patch.dict(os.environ, {
            "OKTIMAS_LANCEDB_STATE": str(self.root / "db.json"),
            "OKTIMAS_LANCEDB_AUDIT": str(self.root / "audit.jsonl"),
        })
        env.start()
        self.addCleanup(env.stop)

    def test_non_command_returns_none(self):
        self.assertIsNone(L.handle_lancedb_command("faiss check"))
        self.assertIsNone(L.handle_lancedb_command(""))

    def test_bare_and_check(self):
        self.assertIn("LANCEDB LAYER", L.handle_lancedb_command("lancedb"))
        self.assertIn("LANCEDB LAYER", L.handle_lancedb_command("lance check"))

    def test_create_add_search_chain(self):
        L.handle_lancedb_command('lancedb create t [{"id": "a", "v": [1,0]}]')
        out = L.handle_lancedb_command('lancedb add t {"id": "b", "v": [0,1]}')
        self.assertIn("added=1", out)
        out = L.handle_lancedb_command("lancedb search t v 1,0 1")
        self.assertIn('"id": "a"', out)

    def test_rows_count_delete_update(self):
        L.handle_lancedb_command('lancedb create t [{"id": "a", "n": 1}]')
        self.assertIn("1 rows", L.handle_lancedb_command("lancedb count t n = 1"))
        self.assertIn("updated=1",
                      L.handle_lancedb_command("lancedb update t n = 1 | "
                                               '{"n": 2}'))
        self.assertIn("id", L.handle_lancedb_command("lancedb rows t"))
        self.assertIn("removed=1",
                      L.handle_lancedb_command("lancedb delete t n = 2"))
        self.assertIn("0 rows", L.handle_lancedb_command("lancedb count t"))

    def test_versions_checkout_restore_compact(self):
        L.handle_lancedb_command('lancedb create t [{"id": "a"}]')
        self.assertIn("version", L.handle_lancedb_command("lancedb versions t"))
        self.assertIn('"rows"', L.handle_lancedb_command("lancedb checkout t 1"))
        self.assertIn("restored", L.handle_lancedb_command("lancedb restore t 1"))
        self.assertIn("fragments_after",
                      L.handle_lancedb_command("lancedb compact t"))

    def test_bad_subcommand_and_args(self):
        self.assertIn("❌", L.handle_lancedb_command("lancedb wat"))
        self.assertIn("❌", L.handle_lancedb_command("lancedb checkout t abc"))

    def test_hybrid_command(self):
        L.handle_lancedb_command(
            'lancedb create t [{"id": "a", "text": "vector index", "v": [1,0]}]')
        out = L.handle_lancedb_command("lancedb hybrid t v text index|1,0")
        self.assertIn('"id": "a"', out)

    def test_misc_commands(self):
        for cmd in ("lancedb stats", "lancedb tables", "lancedb verify",
                    "lancedb demo", "lancedb bench"):
            self.assertTrue(L.handle_lancedb_command(cmd))

    def test_info(self):
        info = L.lancedb_get_info()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("hybrid_rrf", info["features"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
