"""Wave-29: tool namespace + alias layer tests (offline, zero LLM)."""
import unittest
from unittest import mock


class FamilyParseTests(unittest.TestCase):
    def test_parse_add(self):
        from brain.tool_namespaces import parse_family
        self.assertEqual(parse_family("langchain_memory_add"), ("langchain", "add"))

    def test_parse_search(self):
        from brain.tool_namespaces import parse_family
        self.assertEqual(parse_family("ms_ai_agents_beginners_memory_search"),
                         ("ms_ai_agents_beginners", "search"))

    def test_parse_non_family(self):
        from brain.tool_namespaces import parse_family
        self.assertIsNone(parse_family("okt_click"))
        self.assertIsNone(parse_family("memory"))


class ResolveTests(unittest.TestCase):
    def test_exact(self):
        from brain.tool_namespaces import resolve
        res = resolve("langchain_memory_add")
        self.assertEqual(res["name"], "langchain_memory_add")
        self.assertEqual(res["method"], "exact")
        self.assertEqual(res["namespace"], "langchain")

    def test_alias_mem_short(self):
        from brain.tool_namespaces import resolve
        res = resolve("langchain_mem_add")
        self.assertEqual(res["name"], "langchain_memory_add")
        self.assertEqual(res["method"], "alias")

    def test_alias_swarm(self):
        from brain.tool_namespaces import resolve
        res = resolve("swarm_memory_search")
        self.assertEqual(res["name"], "openai_swarm_memory_search")

    def test_normalized_spaces(self):
        from brain.tool_namespaces import resolve
        res = resolve("Okt Click")
        self.assertEqual(res["name"], "okt_click")
        self.assertIn(res["method"], ("normalized", "alias", "fuzzy"))

    def test_fuzzy_unique(self):
        from brain.tool_namespaces import resolve
        res = resolve("langchain_memory_ad")
        self.assertEqual(res["name"], "langchain_memory_add")
        self.assertEqual(res["method"], "fuzzy")

    def test_unknown(self):
        from brain.tool_namespaces import resolve
        res = resolve("zzz_no_such_tool_zzz")
        self.assertEqual(res["method"], "none")
        self.assertEqual(res["name"], "")

    def test_mem_short_alias_points_at_facade(self):
        from brain.tool_namespaces import resolve
        self.assertEqual(resolve("mem_add")["name"], "memory_note_add")
        self.assertEqual(resolve("mem_search")["name"], "memory_note_search")


class MemoryFacadeTests(unittest.TestCase):
    def test_families_complete(self):
        from brain.tool_namespaces import memory_families
        fam = memory_families()
        self.assertGreaterEqual(len(fam), 55)
        for ns, verbs in fam.items():
            self.assertEqual(set(verbs), {"add", "search"}, ns)

    def test_add_dispatches_to_integration(self):
        from brain import tool_registry as tr
        from brain.tool_namespaces import memory_note_add
        target = tr.TOOLS["langchain_memory_add"]
        original = target["func"]
        target["func"] = lambda text: f"stored:{text}"
        try:
            res = memory_note_add("langchain", "hello")
        finally:
            target["func"] = original
        self.assertTrue(res["ok"])
        self.assertEqual(res["via"], "langchain_memory_add")
        self.assertEqual(res["result"], "stored:hello")

    def test_search_dispatches_to_integration(self):
        from brain import tool_registry as tr
        from brain.tool_namespaces import memory_note_search
        target = tr.TOOLS["crewai_memory_search"]
        original = target["func"]
        target["func"] = lambda query, k=3: [{"text": f"{query}:{k}"}]
        try:
            res = memory_note_search("crewai", "plan", 2)
        finally:
            target["func"] = original
        self.assertTrue(res["ok"])
        self.assertEqual(res["via"], "crewai_memory_search")
        self.assertEqual(res["result"], [{"text": "plan:2"}])

    def test_add_fallback_memory_layer(self):
        from brain import memory_layer as ml
        from brain.tool_namespaces import memory_note_add
        with mock.patch.object(ml, "mem_add", return_value="M-1") as fake:
            res = memory_note_add("custom_ns", "note")
        self.assertEqual(res["via"], "memory_layer")
        self.assertEqual(res["namespace"], "custom_ns")
        self.assertEqual(res["result"], "M-1")
        fake.assert_called_once_with("note", ns="custom_ns")

    def test_add_requires_text(self):
        from brain.tool_namespaces import memory_note_add
        self.assertFalse(memory_note_add("langchain", "  ")["ok"])

    def test_search_requires_query(self):
        from brain.tool_namespaces import memory_note_search
        self.assertFalse(memory_note_search("langchain", "")["ok"])

    def test_namespaces_listing(self):
        from brain.tool_namespaces import memory_namespaces
        res = memory_namespaces()
        self.assertGreaterEqual(res["count"], 55)
        names = {row["namespace"] for row in res["namespaces"]}
        self.assertIn("langchain", names)
        self.assertIn("qdrant", names)


class DiscoveryTests(unittest.TestCase):
    def test_tool_search_memory_boost(self):
        from brain.tool_namespaces import tool_search
        hits = tool_search("langchain memory search", k=5)["hits"]
        names = [h["name"] for h in hits]
        self.assertIn("memory_note_search", names)
        self.assertEqual(names[0], "memory_note_search")

    def test_tool_search_add_boost(self):
        from brain.tool_namespaces import tool_search
        names = [h["name"] for h in tool_search("yaad rakho memory", k=3)["hits"]]
        self.assertIn("memory_note_add", names)

    def test_tool_search_empty(self):
        from brain.tool_namespaces import tool_search
        self.assertEqual(tool_search("", 3)["hits"], [])

    def test_tool_resolve_carries_metadata(self):
        from brain.tool_namespaces import tool_resolve
        res = tool_resolve("langchain_mem_add")
        self.assertEqual(res["name"], "langchain_memory_add")
        self.assertTrue(res["desc"])
        self.assertIn("text", res["params"])

    def test_namespace_index(self):
        from brain.tool_namespaces import namespace_index
        idx = namespace_index()
        self.assertIn("memory:langchain", idx)
        self.assertIn("category:Trust & Safety", idx)
        self.assertIn("langchain_memory_add", idx["memory:langchain"])


class RegistryWiringTests(unittest.TestCase):
    def test_new_tools_registered(self):
        from brain import tool_registry as tr
        for name in ("memory_note_add", "memory_note_search", "memory_namespaces",
                     "tool_resolve", "tool_search"):
            self.assertIn(name, tr.TOOLS)
            self.assertTrue(callable(tr.TOOLS[name]["func"]))
        self.assertIn("Namespaces & Aliases", tr._CATEGORIES)

    def test_no_tool_removed(self):
        from brain import tool_registry as tr
        from brain.tool_namespaces import memory_families
        fam = memory_families()
        for verbs in fam.values():
            for name in verbs.values():
                self.assertIn(name, tr.TOOLS)
        self.assertGreaterEqual(len(tr.TOOLS), 437)

    def test_validate_arguments_facade(self):
        from brain import tool_registry as tr
        self.assertIsNone(tr.validate_tool_arguments("memory_note_add", {"namespace": "x", "text": "y"}))
        self.assertIsNone(tr.validate_tool_arguments("tool_search", {"query": "video"}))
        self.assertIsNotNone(tr.validate_tool_arguments("memory_note_add", {"bogus": 1}))


if __name__ == "__main__":
    unittest.main()
