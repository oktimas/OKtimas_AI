"""Tool discovery contract tests.

The registry holds 25k+ tools and dumps ~2.6 MB of descriptions, so discovery
must be cheap, ranked and crash-proof. These tests pin that behaviour.
"""
import unittest

from brain import tool_index


class ToolIndexSearchTests(unittest.TestCase):
    def test_exact_name_ranks_first(self):
        out = tool_index.search_tools("tool_find", limit=5)
        self.assertTrue(out["ok"])
        self.assertEqual(out["results"][0]["name"], "tool_find")

    def test_multi_token_search_is_AND(self):
        out = tool_index.search_tools("email send", limit=10)
        self.assertTrue(out["ok"])
        self.assertGreater(out["matches"], 0)
        for hit in out["results"]:
            blob = f"{hit['name']} {hit['desc']}".lower()
            self.assertIn("email", blob)
            self.assertIn("send", blob)

    def test_query_required(self):
        out = tool_index.search_tools("")
        self.assertFalse(out["ok"])
        self.assertIn("query", out["error"])

    def test_limit_is_respected_and_bounded(self):
        out = tool_index.search_tools("tool", limit=3)
        self.assertLessEqual(len(out["results"]), 3)

    def test_names_only_filter(self):
        out = tool_index.search_tools("repo911", limit=5, names_only=True)
        self.assertTrue(out["ok"])
        for hit in out["results"]:
            self.assertIn("repo911", hit["name"].lower())


class ToolIndexDescribeTests(unittest.TestCase):
    def test_describe_known_tool(self):
        out = tool_index.describe_tool("repo911")
        self.assertTrue(out["ok"])
        self.assertIn("repo911", out["name"])
        self.assertIsInstance(out["params"], list)
        self.assertTrue(out["callable"])

    def test_describe_is_case_insensitive(self):
        out = tool_index.describe_tool("REPO911")
        self.assertTrue(out["ok"])

    def test_describe_unknown_is_clean(self):
        out = tool_index.describe_tool("definitely_not_a_tool_xyz")
        self.assertFalse(out["ok"])
        self.assertIn("unknown tool", out["error"])
        self.assertIsInstance(out["suggestions"], list)

    def test_describe_requires_name(self):
        out = tool_index.describe_tool("")
        self.assertFalse(out["ok"])


class ToolIndexRegistryTests(unittest.TestCase):
    def test_registered_and_signature_matches(self):
        from brain import tool_registry
        self.assertIn("tool_find", tool_registry.TOOLS)
        spec = tool_registry.TOOLS["tool_find"]
        self.assertEqual(set(spec["params"]), {"action", "query", "name", "limit"})
        # registry validation must accept a normal call
        self.assertIsNone(tool_registry.validate_tool_arguments(
            "tool_find", {"action": "search", "query": "email"}))

    def test_stats_shape(self):
        stats = tool_index.registry_stats()
        self.assertGreater(stats["tools"], 1000)
        self.assertGreater(stats["description_chars_if_dumped"], 0)

    def test_never_raises_on_bad_input(self):
        for kwargs in ({"action": "nope"}, {"action": "describe", "name": ""},
                       {"query": "   "}, {"action": "search", "limit": "x"}):
            out = tool_index.tool_find(**kwargs)
            self.assertIn("ok", out)
            self.assertFalse(out["ok"])

    def test_run_tool_path_works(self):
        from brain import tool_registry
        out = tool_registry.run_tool("tool_find", action="stats")
        self.assertTrue(out.get("ok"))


class ToolDescriptionPagingTests(unittest.TestCase):
    """get_tools_description() must stay backward compatible but be pageable."""

    def test_default_call_is_the_full_listing(self):
        from brain import tool_registry as tr
        full = tr.get_tools_description()
        self.assertEqual(len(full.splitlines()), len(tr.TOOLS))
        self.assertFalse(full.startswith("[tools"))

    def test_query_shrinks_the_payload(self):
        from brain import tool_registry as tr
        full = tr.get_tools_description()
        small = tr.get_tools_description("email send", limit=5)
        self.assertLess(len(small), len(full) // 100)
        self.assertTrue(small.startswith("[tools 1-"))
        self.assertLessEqual(len([ln for ln in small.splitlines() if ln.startswith("- ")]), 5)

    def test_offset_paging(self):
        from brain import tool_registry as tr
        page = tr.get_tools_description(limit=3, offset=10)
        self.assertTrue(page.startswith("[tools 11-13 of "))
        self.assertEqual(len([ln for ln in page.splitlines() if ln.startswith("- ")]), 3)


class ToolDescriptionGroupingTests(unittest.TestCase):
    """Huge namespaces must be collapsible so a prompt can fit."""

    def test_grouping_shrinks_the_payload_massively(self):
        from brain import tool_registry as tr
        full = tr.get_tools_description()
        grouped = tr.get_tools_description(group=True)
        self.assertLess(len(grouped), len(full) * 0.5,
                        "grouping should at least halve the description")

    def test_grouping_collapses_at_least_one_namespace(self):
        from brain import tool_registry as tr
        out = tr.get_tools_description(group=True)
        self.assertIn("namespaces collapsed", out.splitlines()[0])
        self.assertRegex(out, r"- \w+_\* : \d+ tools")

    def test_group_with_limit_is_prompt_sized(self):
        from brain import tool_registry as tr
        out = tr.get_tools_description(group=True, limit=150)
        self.assertLess(len(out), 80_000)
        self.assertLessEqual(len([ln for ln in out.splitlines() if ln.startswith("- ")]), 170)

    def test_group_default_off_keeps_full_listing(self):
        from brain import tool_registry as tr
        out = tr.get_tools_description()
        self.assertNotIn("namespaces collapsed", out)
        self.assertEqual(len(out.splitlines()), len(tr.TOOLS))


if __name__ == "__main__":
    unittest.main()
