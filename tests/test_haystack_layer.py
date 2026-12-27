"""Haystack-style layer tests — docs, store, pipeline, search."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import haystack_layer as hay


class HaystackCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(hay._save, hay._load())

    def _restore(self):
        pass

    def _reset(self):
        hay._save({"docs": {}, "docs_meta": {}, "pipelines": {}, "memory": []})


class DocTests(HaystackCase):
    def test_add(self):
        self._reset()
        out = hay.doc_add("hello world")
        self.assertIn("D-1", out)


class StoreTests(HaystackCase):
    def test_search(self):
        self._reset()
        hay.doc_add("cats like milk")
        out = hay.store_search("cats")
        self.assertIn("D-1", out)


class PipelineTests(HaystackCase):
    def test_run(self):
        self._reset()
        out = hay.pipeline_add("up", ["uppercase"])
        self.assertIn("added", out)
        out = hay.pipeline_run("up", "hello")
        self.assertIn("HELLO", out)


class SearchTests(HaystackCase):
    def test_search(self):
        self._reset()
        hay.doc_add("the quick brown fox")
        out = hay.store_search("fox")
        self.assertIn("D-1", out)
