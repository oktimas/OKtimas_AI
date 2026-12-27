"""mem0-style memory layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml


class MemoryLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE",
                         str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_add_search_dedupe(self):
        self.assertIn("MEMORY M-1", ml.mem_add("Customer prefers email"))
        self.assertIn("MEMORY M-2", ml.mem_add("Invoice #42 due Friday"))
        # dedupe
        r = ml.mem_add("customer prefers email")
        self.assertIn("DUPLICATE", r)
        r = ml.mem_search("email")
        self.assertIn("M-1", r)
        self.assertIn("prefer", r)

    def test_namespace_isolation(self):
        ml.mem_add("Secret token ABC", "private")
        ml.mem_add("Public note", "default")
        r = ml.mem_search("token", "private")
        self.assertIn("ABC", r)
        r = ml.mem_search("token", "default")
        self.assertIn("Koi match nahi", r)

    def test_salience_scores(self):
        ml.mem_add("Very important Q3 revenue figure 45.2 million dollars")
        ml.mem_add("note")
        rows = ml._load()["memories"]
        self.assertGreater(rows[0]["salience"], 1.0)
        self.assertLess(rows[1]["salience"], 1.0)

    def test_forget_by_id_and_token(self):
        ml.mem_add("alpha beta gamma")
        ml.mem_add("delta epsilon")
        self.assertIn("forgotten", ml.mem_forget("1"))
        self.assertIn("forgotten", ml.mem_forget("epsilon"))
        self.assertEqual(len(ml._load()["memories"]), 0)

    def test_dispatcher(self):
        self.assertIsNone(ml.handle_memory_command("aos hire q"))
        self.assertIn("mem commands", ml.handle_memory_command("mem bogus"))


if __name__ == "__main__":
    unittest.main()
