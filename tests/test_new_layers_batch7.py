"""Batch7 new layers smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Batch7LayersSmokeTests(unittest.TestCase):
    def test_unstructured(self):
        from brain import unstructured_layer as L
        self.assertEqual(L.unstructured_get_info()["name"], "Unstructured")
        self.assertIn("elements", L.partition("Hello World\n\n- item one").lower())
        self.assertIn("chunks", L.chunk("a"*500, 100).lower())
        self.assertIsNone(L.handle_unstructured("foo bar"))
        self.assertIn("UNSTRUCTURED", L.handle_unstructured("unstructured check"))

    def test_docling(self):
        from brain import docling_layer as L
        self.assertEqual(L.docling_get_info()["name"], "Docling")
        self.assertIn("markdown", L.convert("# Title\nsome text").lower())
        self.assertIn("table", L.tables("a | b\nc | d").lower())
        self.assertIsNone(L.handle_docling("foo bar"))
        self.assertIn("DOCLING", L.handle_docling("docling check"))


if __name__ == "__main__":
    unittest.main()
