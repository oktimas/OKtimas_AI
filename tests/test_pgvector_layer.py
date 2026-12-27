"""pgvector layer tests — add, list, search."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import pgvector_layer as pgv


class PgvectorCase(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.dirname(os.path.abspath(__file__))
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(pgv._save, pgv._load)

    def _restore(self):
        pass

    def _reset(self):
        pgv._save({"index": {}, "memory": []})


class AddListTests(PgvectorCase):
    def test_add_and_list(self):
        self._reset()
        out = pgv.vector_add("test", 3, "1.0,2.0,3.0")
        self.assertIn("added", out)
        out = pgv.vector_list()
        self.assertIn("V-1", out)


class SearchTests(PgvectorCase):
    def test_search(self):
        self._reset()
        pgv.vector_add("v1", 3, "1.0,0.0,0.0")
        pgv.vector_add("v2", 3, "0.0,1.0,0.0")
        out = pgv.vector_search("1.0,0.0,0.0", k=2)
        self.assertIn("V-1", out)


if __name__ == "__main__":
    unittest.main()