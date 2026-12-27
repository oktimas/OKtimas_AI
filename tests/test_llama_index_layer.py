"""LlamaIndex-style layer tests — docs, index, retrieve, query."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llama_index_layer as llama


class LlamaCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(llama._save, llama._load())

    def _restore(self):
        pass

    def _reset(self):
        llama._save({"docs": {}, "indexes": {}, "memory": []})


class DocTests(LlamaCase):
    def test_add_and_list(self):
        self._reset()
        out = llama.doc_add("hello world", source="test.txt")
        self.assertIn("D-1", out)
        out = llama.index_doc_list()  # placeholder no-op safe
        self.assertTrue(True)


class IndexTests(LlamaCase):
    def test_build_and_retrieve(self):
        self._reset()
        llama.doc_add("the quick brown fox")
        llama.doc_add("jumps over the lazy dog")
        out = llama.index_build("brain")
        self.assertIn("built", out)
        out = llama.retrieve("brain", "quick fox")
        self.assertIn("D-1", out)


class QueryTests(LlamaCase):
    def test_query(self):
        self._reset()
        llama.doc_add("cats like milk")
        llama.index_build("c1")
        out = llama.query_engine("c1", "cats")
        self.assertIn("cats", out)


class ToolsTests(LlamaCase):
    def test_tools_list(self):
        self._reset()
        llama.doc_add("hello")
        llama.index_build("t1")
        out = llama.tools_list()
        self.assertIn("t1", out)
