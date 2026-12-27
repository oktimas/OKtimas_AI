"""Batch6 new layers smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Batch6LayersSmokeTests(unittest.TestCase):
    def test_mcp_agent(self):
        from brain import mcp_agent_layer as L
        self.assertEqual(L.mcp_agent_get_info()["name"], "mcp-agent")
        self.assertIn("agent", L.agent_add("a1"))
        self.assertIn("workflow", L.workflow_add("w1"))
        self.assertIn("MCP server", L.server_add("s1", "http://x"))
        self.assertIn("ran", L.run_workflow("w1").lower())
        self.assertIsNone(L.handle_mcp_agent("foo bar"))
        self.assertIn("MCP-AGENT", L.handle_mcp_agent("mcpagent check"))

    def test_pgvector(self):
        from brain import pgvector_layer as L
        self.assertEqual(L.pgvector_get_info()["name"], "pgvector")
        self.assertIn("collection", L.collection_create("c1", 3))
        self.assertIn("upserted", L.upsert("c1", "v1", "[1,2,3]"))
        self.assertIn("top", L.query("c1", "[1,2,3]", 2).lower())
        self.assertIsNone(L.handle_pgvector("foo bar"))
        self.assertIn("PGVECTOR", L.handle_pgvector("pgvector check"))

    def test_chroma(self):
        from brain import chroma_layer as L
        self.assertEqual(L.chroma_get_info()["name"], "Chroma")
        self.assertIn("collection", L.collection_create("c1"))
        self.assertIn("added", L.add("c1", "d1", "hello world"))
        self.assertIn("results", L.query("c1", "hello", 2).lower())
        self.assertIsNone(L.handle_chroma("foo bar"))
        self.assertIn("CHROMA", L.handle_chroma("chroma check"))

    def test_milvus(self):
        from brain import milvus_layer as L
        self.assertEqual(L.milvus_get_info()["name"], "Milvus")
        self.assertIn("collection", L.collection_create("c1", 3))
        self.assertIn("inserted", L.insert("c1", "r1", "[1,2,3]"))
        self.assertIn("top", L.search("c1", "[1,2,3]", 2).lower())
        self.assertIsNone(L.handle_milvus("foo bar"))
        self.assertIn("MILVUS", L.handle_milvus("milvus check"))

    def test_weaviate(self):
        from brain import weaviate_layer as L
        self.assertEqual(L.weaviate_get_info()["name"], "Weaviate")
        self.assertIn("class", L.class_create("C1"))
        self.assertIn("object", L.object_add("C1", "o1", "hello world"))
        self.assertIn("results", L.query("C1", "hello", 2).lower())
        self.assertIsNone(L.handle_weaviate("foo bar"))
        self.assertIn("WEAVIATE", L.handle_weaviate("weaviate check"))


if __name__ == "__main__":
    unittest.main()
