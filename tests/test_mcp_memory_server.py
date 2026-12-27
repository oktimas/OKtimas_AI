"""MCP Memory Server tests — modelcontextprotocol/servers dual-license port (#13).

Gap-check verified: extends existing mcp_servers_layer registry with the 9
knowledge-graph tools instead of duplicating MCP plumbing.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_memory_server as mm


class MCPMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.graph = str(Path(self.tmp.name) / "graph.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_MCP_MEMORY_GRAPH": self.graph,
            "OKTIMAS_MCP_MEMORY_AUDIT": self.audit,
        })
        p.start()
        self.addCleanup(p.stop)

    def test_check_and_stats(self):
        self.assertIn("MCP MEMORY", mm.check_view())
        g = mm.stats()
        self.assertEqual(g["entities"], 0)
        self.assertEqual(g["tools"], 9)
        self.assertIn("modelcontextprotocol/servers", g["source"])

    def test_create_entities(self):
        r = mm.create_entities([
            {"name": "Marie Curie", "entityType": "person",
             "observations": ["Physicist"]},
            {"name": "Warsaw", "entityType": "city"}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["created"], 2)
        g = mm.read_graph()
        self.assertEqual(g["entities"]["Marie Curie"]["entityType"], "person")
        self.assertEqual(g["entities"]["Marie Curie"]["observations"], ["Physicist"])

    def test_create_entities_dedupe(self):
        mm.create_entities([{"name": "Alpha"}])
        r = mm.create_entities([{"name": "Alpha"}])
        self.assertEqual(r["created"], 0)
        self.assertEqual(mm.stats()["entities"], 1)

    def test_create_entities_validation(self):
        self.assertFalse(mm.create_entities("not-a-list")["ok"])
        r = mm.create_entities([{}, {"name": ""}, {"name": "Valid"}])
        self.assertEqual(r["created"], 1)
        self.assertEqual(r["skipped"], 2)

    def test_create_relations_autocreate(self):
        r = mm.create_relations([
            {"from": "Marie Curie", "to": "Warsaw", "relationType": "born_in"}])
        self.assertEqual(r["created"], 1)
        g = mm.read_graph()
        self.assertIn("Marie Curie", g["entities"])
        self.assertIn("Warsaw", g["entities"])

    def test_create_relations_dedupe(self):
        data = [{"from": "A", "to": "B", "relationType": "knows"}]
        mm.create_relations(data)
        self.assertEqual(mm.create_relations(data)["created"], 0)
        self.assertEqual(len(mm.read_graph()["relations"]), 1)

    def test_add_observations(self):
        mm.create_entities([{"name": "Ada"}])
        r = mm.add_observations([{"entityName": "Ada",
                                  "contents": ["Mathematician", ""]}])
        self.assertEqual(r["added"], 1)
        self.assertEqual(mm.add_observations([{"entityName": "Ada",
                                               "contents": ["Mathematician"]}])["added"], 0)
        miss = mm.add_observations([{"entityName": "Ghost", "contents": ["x"]}])
        self.assertEqual(miss["missing"], ["Ghost"])

    def test_delete_entities_cleans_edges(self):
        mm.create_entities([{"name": "A"}, {"name": "B"}])
        mm.create_relations([{"from": "A", "to": "B", "relationType": "knows"}])
        r = mm.delete_entities(["A"])
        self.assertEqual(r["removed"], 1)
        g = mm.read_graph()
        self.assertNotIn("A", g["entities"])
        self.assertEqual(g["relations"], [])

    def test_delete_observations(self):
        mm.create_entities([{"name": "A", "observations": ["one", "two"]}])
        r = mm.delete_observations([{"entityName": "A", "observations": ["one"]}])
        self.assertEqual(r["removed"], 1)
        self.assertEqual(mm.read_graph()["entities"]["A"]["observations"], ["two"])

    def test_delete_relations(self):
        mm.create_relations([
            {"from": "A", "to": "B", "relationType": "knows"},
            {"from": "B", "to": "C", "relationType": "likes"}])
        r = mm.delete_relations([{"from": "A", "to": "B", "relationType": "knows"}])
        self.assertEqual(r["removed"], 1)
        self.assertEqual(len(mm.read_graph()["relations"]), 1)

    def test_read_graph_shape(self):
        g = mm.read_graph()
        self.assertIn("entities", g)
        self.assertIn("relations", g)

    def test_search_nodes(self):
        mm.create_entities([
            {"name": "Marie Curie", "entityType": "person",
             "observations": ["Nobel prize"]},
            {"name": "Paris", "entityType": "city"}])
        by_name = mm.search_nodes("Marie")
        by_type = mm.search_nodes("person")
        by_obs = mm.search_nodes("Nobel")
        self.assertEqual(by_name["entities"][0]["name"], "Marie Curie")
        self.assertEqual(by_type["entities"][0]["name"], "Marie Curie")
        self.assertEqual(by_obs["entities"][0]["name"], "Marie Curie")
        self.assertEqual(mm.search_nodes("")["entities"], [])

    def test_find_paths(self):
        mm.create_relations([
            {"from": "A", "to": "B", "relationType": "r1"},
            {"from": "B", "to": "C", "relationType": "r2"}])
        r = mm.find_paths("A", "C")
        self.assertEqual(r["count"], 1)
        self.assertEqual(len(r["paths"][0]), 2)
        self.assertIn("error", mm.find_paths("A", "Ghost"))

    def test_find_paths_depth_bound(self):
        mm.create_relations([
            {"from": "n0", "to": "n1", "relationType": "r"},
            {"from": "n1", "to": "n2", "relationType": "r"},
            {"from": "n2", "to": "n3", "relationType": "r"},
            {"from": "n3", "to": "n4", "relationType": "r"},
            {"from": "n4", "to": "n5", "relationType": "r"}])
        r = mm.find_paths("n0", "n5")
        self.assertEqual(r["paths"], [])  # depth cap 4

    def test_registry_extension(self):
        from brain import mcp_servers_layer as msl
        self.assertEqual(mm.register_into(msl.BUILTIN_SERVERS), 0)  # idempotent
        for name in ("memory_create_entities", "memory_search_nodes",
                     "memory_find_paths", "memory_read_graph"):
            self.assertIn(name, msl.BUILTIN_SERVERS)
        self.assertIn("memory_search_nodes", msl.list_servers())
        mm.create_entities([{"name": "RegTest"}])
        out = msl.invoke_server("memory_search_nodes", "RegTest")
        self.assertIn("RegTest", out)

    def test_tool_bridge_ops(self):
        self.assertIn("MCP MEMORY", mm.tool_mcp_memory("check"))
        self.assertIn('"ok": true', mm.tool_mcp_memory(
            "create_entities", payload=json.dumps([{"name": "Bridge"}])))
        self.assertIn("Bridge", mm.tool_mcp_memory("search_nodes", query="Bridge"))
        self.assertIn("entities", mm.tool_mcp_memory("read_graph"))
        self.assertIn("memory_create_entities", mm.tool_mcp_memory("tools"))
        self.assertTrue(mm.tool_mcp_memory("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "create_entities", "create_relations",
                   "add_observations", "delete_entities", "delete_observations",
                   "delete_relations", "read_graph", "search_nodes",
                   "find_paths", "tools"):
            with self.subTest(op=op):
                out = mm.tool_mcp_memory(op, payload="[]")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(mm.handle_mcp_memory_command("mem add hi"))
        self.assertIn("MCP MEMORY", mm.handle_mcp_memory_command("mcpmem"))
        self.assertIn('"ok": true', mm.handle_mcp_memory_command(
            "mcpmem add_entity CLI concept obs1,obs2"))
        self.assertIn("CLI", mm.handle_mcp_memory_command("mcpmem search CLI"))

    def test_audit_written(self):
        mm.create_entities([{"name": "Audited"}])
        rows = mm.audit_path().read_text(encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertIn("mcp_memory", rows[-1])


if __name__ == "__main__":
    unittest.main()
