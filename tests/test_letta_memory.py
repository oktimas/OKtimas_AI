"""Letta memory layer tests — core/recall/archival tiers + consolidation.

Offline + deterministic: sab paths tmp mein (env-isolated), koi network nahi.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import letta_memory as lm


class LettaCase(unittest.TestCase):
    """Har test ke liye fresh tmp core/history/recall/archival/audit."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_LETTA_CORE", "OKTIMAS_LETTA_HISTORY",
            "OKTIMAS_LETTA_RECALL", "OKTIMAS_LETTA_ARCHIVAL_DB",
            "OKTIMAS_LETTA_AUDIT_LOG")}
        base = Path(self.tmp.name)
        self.core_p = base / "core.json"
        self.hist_p = base / "history.jsonl"
        self.recall_p = base / "recall.jsonl"
        self.arch_p = base / "archival.db"
        self.audit_p = base / "audit.jsonl"
        os.environ["OKTIMAS_LETTA_CORE"] = str(self.core_p)
        os.environ["OKTIMAS_LETTA_HISTORY"] = str(self.hist_p)
        os.environ["OKTIMAS_LETTA_RECALL"] = str(self.recall_p)
        os.environ["OKTIMAS_LETTA_ARCHIVAL_DB"] = str(self.arch_p)
        os.environ["OKTIMAS_LETTA_AUDIT_LOG"] = str(self.audit_p)
        self.addCleanup(lm.close_all)      # tmp cleanup se PEHLE chale

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class CoreBasicsTests(LettaCase):
    def test_default_blocks_created(self):
        core = lm.CoreMemory().load()
        self.assertEqual(core.labels(), ["human", "persona", "project"])

    def test_default_values_non_empty(self):
        core = lm.CoreMemory().load()
        for label in core.labels():
            self.assertTrue(core.get(label).value)

    def test_get_unknown_block(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.get("ghost")
        self.assertEqual(ctx.exception.code, "unknown_block")

    def test_persistence_round_trip(self):
        core = lm.CoreMemory().load()
        core.set_value("project", "OKTIMAS v2")
        again = lm.CoreMemory().load(force=True)
        self.assertEqual(again.get("project").value, "OKTIMAS v2")

    def test_stats_shape(self):
        st = lm.CoreMemory().load().stats()
        self.assertEqual(st["blocks"], 3)
        self.assertGreater(st["capacity"], 0)
        self.assertEqual(st["used"], sum(
            lm.CoreMemory().load().get(l).used for l in ("human", "persona",
                                                         "project")))

    def test_render_contains_xml_tags(self):
        out = lm.CoreMemory().load().render()
        self.assertIn("<memory_blocks>", out)
        self.assertIn('<persona characters=', out)
        self.assertIn("</persona>", out)


class CoreEditTests(LettaCase):
    def test_append_ok(self):
        core = lm.CoreMemory().load()
        before = core.get("project").used
        blk = core.append("project", "naya feature")
        self.assertGreater(blk.used, before)
        self.assertIn("naya feature", blk.value)

    def test_append_empty_rejected(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.append("project", "   ")
        self.assertEqual(ctx.exception.code, "empty_text")

    def test_append_overflow_rejected(self):
        core = lm.CoreMemory().load()
        core.set_value("project", "x" * 40, limit=40)
        with self.assertRaises(lm.BlockError) as ctx:
            core.append("project", "more")
        self.assertEqual(ctx.exception.code, "block_overflow")
        self.assertIn("consolidate", ctx.exception.message)

    def test_replace_ok(self):
        core = lm.CoreMemory().load()
        core.set_value("project", "OKTIMAS hai bohat acha")
        blk = core.replace("project", "bohat acha", "sab se acha")
        self.assertIn("sab se acha", blk.value)
        self.assertNotIn("bohat acha", blk.value)

    def test_replace_not_found(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.replace("project", "nahi-milta-xyz", "x")
        self.assertEqual(ctx.exception.code, "not_found")

    def test_replace_empty_old(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.replace("project", "", "x")
        self.assertEqual(ctx.exception.code, "empty_old")

    def test_replace_overflow(self):
        core = lm.CoreMemory().load()
        core.set_value("project", "abc", limit=5)
        with self.assertRaises(lm.BlockError) as ctx:
            core.replace("project", "abc", "abcdefgh")
        self.assertEqual(ctx.exception.code, "block_overflow")

    def test_set_value_overflow(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.set_value("project", "y" * 5000, limit=100)
        self.assertEqual(ctx.exception.code, "block_overflow")

    def test_clear_block(self):
        core = lm.CoreMemory().load()
        blk = core.clear("project")
        self.assertEqual(blk.value, "")
        self.assertEqual(blk.used, 0)

    def test_add_block_ok(self):
        core = lm.CoreMemory().load()
        blk = core.add_block("habits", "roz subah walk", limit=300)
        self.assertEqual(blk.label, "habits")
        self.assertIn("habits", core.labels())

    def test_add_block_duplicate(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.add_block("persona", "x")
        self.assertEqual(ctx.exception.code, "block_exists")

    def test_add_block_bad_label(self):
        core = lm.CoreMemory().load()
        for bad in ("", "X-1", "with space", "9start"):
            with self.assertRaises(lm.BlockError) as ctx:
                core.add_block(bad, "x")
            self.assertEqual(ctx.exception.code, "bad_label")

    def test_add_block_initial_too_big(self):
        core = lm.CoreMemory().load()
        with self.assertRaises(lm.BlockError) as ctx:
            core.add_block("big", "z" * 50, limit=10)
        self.assertEqual(ctx.exception.code, "block_overflow")

    def test_history_rows_written(self):
        core = lm.CoreMemory().load()
        core.append("project", "history test")
        rows = [json.loads(x) for x in
                self.hist_p.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[-1]["op"], "append")
        self.assertEqual(rows[-1]["label"], "project")
        self.assertGreater(rows[-1]["delta"], 0)

    def test_audit_row_written(self):
        core = lm.CoreMemory().load()
        core.append("project", "audit test")
        self.assertTrue(self.audit_p.exists())
        row = json.loads(self.audit_p.read_text(
            encoding="utf-8").splitlines()[-1])
        self.assertEqual(row["tool"], "letta")
        self.assertEqual(row["status"], "ok")

    def test_block_properties(self):
        blk = lm.MemoryBlock(label="x", value="abc", limit=6)
        self.assertEqual(blk.used, 3)
        self.assertEqual(blk.remaining, 3)
        self.assertFalse(blk.is_full)
        self.assertEqual(blk.fill_ratio, 0.5)
        self.assertTrue(lm.MemoryBlock(label="x", value="abcdef",
                                       limit=6).is_full)


class RecallTests(LettaCase):
    def test_append_and_recent(self):
        rec = lm.RecallMemory()
        for i in range(3):
            rec.append("user", "msg %d" % i)
        rows = rec.recent(2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[-1]["content"], "msg 2")

    def test_recent_empty(self):
        self.assertEqual(lm.RecallMemory().recent(5), [])

    def test_meta_preserved(self):
        rec = lm.RecallMemory()
        row = rec.append("assistant", "hi", source="test", score=1)
        self.assertEqual(row["meta"]["source"], "test")

    def test_search_all_terms_match(self):
        rec = lm.RecallMemory()
        rec.append("user", "mujhe python seekhna hai")
        rec.append("user", "python bohat acha hai")
        rec.append("user", "urdu poetry")
        res = rec.search("python seekhna")
        self.assertEqual(res["total"], 1)
        self.assertIn("seekhna", res["results"][0]["content"])

    def test_search_case_insensitive(self):
        rec = lm.RecallMemory()
        rec.append("user", "OKTIMAS Empire")
        self.assertEqual(rec.search("oktimas")["total"], 1)

    def test_search_empty_query_returns_all(self):
        rec = lm.RecallMemory()
        rec.append("user", "a")
        rec.append("user", "b")
        self.assertEqual(rec.search("")["total"], 2)

    def test_pagination(self):
        rec = lm.RecallMemory()
        for i in range(12):
            rec.append("user", "item %d" % i)
        res = rec.search("item", page=2, page_size=5)
        self.assertEqual(res["total"], 12)
        self.assertEqual(res["num_pages"], 3)
        self.assertEqual(res["page"], 2)
        self.assertEqual(res["results"][0]["content"], "item 5")
        self.assertEqual(len(res["results"]), 5)

    def test_page_clamped(self):
        rec = lm.RecallMemory()
        rec.append("user", "only")
        res = rec.search("only", page=99, page_size=10)
        self.assertEqual(res["page"], 1)

    def test_clear(self):
        rec = lm.RecallMemory()
        rec.append("user", "x")
        self.assertEqual(rec.clear(), 1)
        self.assertEqual(rec.all(), [])

    def test_keep_cap_enforced(self):
        rec = lm.RecallMemory(keep=10)
        for i in range(25):
            rec.append("user", "m%d" % i)
        self.assertLessEqual(len(rec.all()), 10)


class ArchivalTests(LettaCase):
    def test_insert_and_count(self):
        arch = lm.ArchivalMemory()
        arch.insert("long term fact about empire")
        self.assertEqual(arch.count(), 1)

    def test_insert_empty_rejected(self):
        arch = lm.ArchivalMemory()
        with self.assertRaises(lm.BlockError) as ctx:
            arch.insert("   ")
        self.assertEqual(ctx.exception.code, "empty_text")

    def test_search_hit(self):
        arch = lm.ArchivalMemory()
        arch.insert("Hassan ko purple neon glass design pasand hai")
        arch.insert("unrelated note")
        hits = arch.search("purple neon")
        self.assertEqual(len(hits), 1)
        self.assertIn("purple", hits[0]["content"])

    def test_search_limit(self):
        arch = lm.ArchivalMemory()
        for i in range(8):
            arch.insert("alpha item %d" % i)
        self.assertEqual(len(arch.search("alpha", limit=3)), 3)

    def test_tags_in_scope(self):
        arch = lm.ArchivalMemory()
        arch.insert("tagged fact", tags=["consolidate", "project"])
        hits = arch.search("tagged fact")
        self.assertIn("consolidate", hits[0]["scope"])


class ConsolidateTests(LettaCase):
    def _fill(self, core, label="project", lines=40):
        core.set_value(label, "", limit=600)
        for i in range(lines):
            core.append(label, "line %02d — some project detail text" % i)

    def test_below_threshold_no_move(self):
        mem = lm.LettaMemory()
        rep = mem.consolidate(threshold=0.99)
        self.assertEqual(rep["blocks_moved"], 0)

    def test_overflow_moves_to_archival(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=400)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)
        rep = mem.consolidate(threshold=0.5)
        self.assertEqual(rep["blocks_moved"], 1)
        self.assertEqual(rep["moved"][0]["label"], "project")
        self.assertGreater(rep["total_archived_chars"], 0)
        self.assertEqual(mem.archival.count(), 1)

    def test_marker_left_in_block(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=400)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)
        mem.consolidate(threshold=0.5)
        self.assertIn("[archived:", mem.core.get("project").value)

    def test_newest_lines_kept(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=400)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)
        mem.consolidate(threshold=0.5)
        self.assertIn("detail line 19", mem.core.get("project").value)

    def test_block_stays_within_limit(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=300)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)
        mem.consolidate(threshold=0.5)
        self.assertLessEqual(mem.core.get("project").used, 300)

    def test_summarizer_injected(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=400)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)
        rep = mem.consolidate(threshold=0.5,
                              summarizer=lambda text, budget: "SUMMARY")
        self.assertTrue(rep["moved"][0]["summarized"])
        self.assertIn("SUMMARY", mem.core.get("project").value)

    def test_summarizer_failure_is_safe(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "", limit=400)
        for i in range(20):
            mem.core.append("project", "detail line %02d" % i)

        def boom(text, budget):
            raise RuntimeError("llm down")

        rep = mem.consolidate(threshold=0.5, summarizer=boom)
        self.assertEqual(rep["blocks_moved"], 1)
        self.assertFalse(rep["moved"][0]["summarized"])

    def test_short_block_not_consolidated(self):
        mem = lm.LettaMemory()
        mem.core.set_value("project", "one line", limit=10)
        rep = mem.consolidate(threshold=0.9)
        self.assertEqual(rep["blocks_moved"], 0)


class FacadeTests(LettaCase):
    def test_stats_shape(self):
        st = lm.LettaMemory().stats()
        self.assertIn("core", st)
        self.assertIn("recall_messages", st)
        self.assertIn("archival_items", st)

    def test_context_window_contains_tiers(self):
        mem = lm.LettaMemory()
        mem.recall.append("user", "salam")
        out = mem.context_window()
        self.assertIn("<memory_blocks>", out)
        self.assertIn("<recent_messages>", out)
        self.assertIn("salam", out)

    def test_check_view(self):
        out = lm.check_view()
        self.assertIn("LETTA MEMORY", out)
        self.assertIn("core:", out)
        self.assertIn("local-only", out)

    def test_blocks_view(self):
        out = lm.blocks_view()
        self.assertIn("CORE MEMORY BLOCKS", out)
        self.assertIn("persona", out)
        self.assertIn("%", out)

    def test_history_view_empty(self):
        self.assertIn("khaali", lm.history_view())

    def test_history_view_rows(self):
        lm.CoreMemory().load().append("project", "row")
        out = lm.history_view()
        self.assertIn("HISTORY", out)
        self.assertIn("append", out)


class ToolTests(LettaCase):
    def test_check_op(self):
        self.assertIn("LETTA MEMORY", lm.tool_letta(op="check"))

    def test_blocks_op(self):
        self.assertIn("CORE MEMORY BLOCKS", lm.tool_letta(op="blocks"))

    def test_get_op_json(self):
        data = json.loads(lm.tool_letta(op="get", label="persona"))
        self.assertEqual(data["label"], "persona")
        self.assertIn("limit", data)

    def test_append_op(self):
        out = lm.tool_letta(op="append", label="project", text="zz new fact")
        self.assertIn("✅", out)
        self.assertIn("chars", out)

    def test_replace_op(self):
        lm.tool_letta(op="set", label="project", text="alpha beta")
        out = lm.tool_letta(op="replace", label="project", old="beta",
                            new="gamma")
        self.assertIn("✅", out)
        self.assertIn("gamma", lm.tool_letta(op="get", label="project"))

    def test_set_op(self):
        out = lm.tool_letta(op="set", label="project", text="fresh")
        self.assertIn("✅", out)

    def test_addblock_op(self):
        out = lm.tool_letta(op="addblock", label="notes", text="hello")
        self.assertIn("✅", out)
        self.assertIn("notes", out)

    def test_recall_op_empty(self):
        self.assertIn("khaali", lm.tool_letta(op="recall"))

    def test_recall_op_rows(self):
        lm.RecallMemory().append("user", "hello there")
        out = lm.tool_letta(op="recall", limit=5)
        self.assertIn("hello there", out)

    def test_search_op(self):
        lm.RecallMemory().append("user", "empire plan 2027")
        out = lm.tool_letta(op="search", query="empire")
        self.assertIn("empire plan", out)
        self.assertIn("page 1/1", out)

    def test_archive_add_and_search(self):
        out = lm.tool_letta(op="archive_add", text="fact about cricket")
        self.assertIn("✅", out)
        hits = lm.tool_letta(op="archive_search", query="cricket")
        self.assertIn("cricket", hits)

    def test_archive_search_no_hit(self):
        out = lm.tool_letta(op="archive_search", query="zzz-nothing")
        self.assertIn("koi match nahi", out)

    def test_consolidate_nothing(self):
        self.assertIn("zaroorat nahi", lm.tool_letta(op="consolidate"))

    def test_context_op(self):
        self.assertIn("<memory_blocks>", lm.tool_letta(op="context"))

    def test_reset_dry_run(self):
        out = lm.tool_letta(op="reset")
        self.assertIn("DRY-RUN", out)

    def test_reset_confirmed(self):
        lm.RecallMemory().append("user", "x")
        out = lm.tool_letta(op="reset", confirm="yes")
        self.assertIn("✅", out)
        self.assertEqual(lm.RecallMemory().all(), [])

    def test_unknown_op(self):
        self.assertIn("letta ops", lm.tool_letta(op="bogus"))

    def test_tool_never_raises(self):
        out = lm.tool_letta(op="append", label="ghost", text="x")
        self.assertIn("❌", out)
        self.assertIn("unknown_block", out)

    def test_history_op(self):
        lm.CoreMemory().load().append("project", "hist")
        self.assertIn("HISTORY", lm.tool_letta(op="history", limit=3))


class DispatcherTests(LettaCase):
    def test_non_letta_returns_none(self):
        self.assertIsNone(lm.handle_letta_command("media check"))

    def test_check_route(self):
        self.assertIn("LETTA MEMORY", lm.handle_letta_command("letta"))

    def test_append_route(self):
        out = lm.handle_letta_command("letta append project hello bhai")
        self.assertIn("✅", out)

    def test_append_route_missing_args(self):
        self.assertIn("chahiye", lm.handle_letta_command("letta append"))

    def test_replace_route_pipes(self):
        lm.tool_letta(op="set", label="project", text="one two")
        out = lm.handle_letta_command("letta replace project |two|three|")
        self.assertIn("✅", out)

    def test_replace_route_missing_pipes(self):
        self.assertIn("pipes", lm.handle_letta_command(
            "letta replace project nope"))

    def test_search_route_page(self):
        lm.RecallMemory().append("user", "alpha beta")
        out = lm.handle_letta_command("letta search alpha 1")
        self.assertIn("page 1/1", out)

    def test_archive_routes(self):
        self.assertIn("✅", lm.handle_letta_command("letta archive add some fact"))
        self.assertIn("some fact", lm.handle_letta_command(
            "letta archive search some"))

    def test_archive_bad_route(self):
        self.assertIn("archive add", lm.handle_letta_command(
            "letta archive bogus"))

    def test_consolidate_route(self):
        self.assertIn("consolidate", lm.handle_letta_command(
            "letta consolidate"))

    def test_recall_route(self):
        self.assertIn("recall", lm.handle_letta_command("letta recall 3"))

    def test_history_route(self):
        self.assertIn("history", lm.handle_letta_command("letta history"))

    def test_get_route(self):
        self.assertIn("persona", lm.handle_letta_command("letta get persona"))

    def test_unknown_sub(self):
        self.assertIn("letta ops", lm.handle_letta_command("letta bogus"))


if __name__ == "__main__":
    unittest.main()
