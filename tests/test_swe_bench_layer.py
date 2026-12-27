"""SWE-bench layer tests (repo #15, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import swe_bench_layer as sb


class SweCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_SWEE_BENCH_STATE",
            "OKTIMAS_SWEE_BENCH_AUDIT_LOG")}
        os.environ["OKTIMAS_SWEE_BENCH_STATE"] = str(base / "swe_state.json")
        os.environ["OKTIMAS_SWEE_BENCH_AUDIT_LOG"] = str(
            base / "swe_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class StateTests(SweCase):
    def test_fresh_state(self):
        s = sb.load_state()
        self.assertEqual(s["version"], 1)
        self.assertEqual(s["instances"], {})
        self.assertEqual(s["test_specs"], {})
        self.assertEqual(s["runs"], [])

    def test_save_load_roundtrip(self):
        st = sb.new_state()
        st["instances"]["i1"] = {"id": "i1", "repo": "r", "base_commit": "c",
                                 "problem_statement": "x", "test_patch": "",
                                 "ts": "t"}
        sb.save_state(st)
        s = sb.load_state()
        self.assertIn("i1", s["instances"])

    def test_bad_state_file(self):
        Path(os.environ["OKTIMAS_SWEE_BENCH_STATE"]).write_text(
            "[not json", encoding="utf-8")
        s = sb.load_state()
        self.assertEqual(s["version"], 1)


class InstanceTests(SweCase):
    def test_instance_add_and_list(self):
        r1 = sb.instance_add("i1", "owner/repo", "abc123",
                             "fix the bug in foo()")
        self.assertFalse(r1["existed"])
        r2 = sb.instance_add("i1", "owner/repo", "abc123", "fix again")
        self.assertTrue(r2["existed"])
        rows = sb.instance_list()
        self.assertEqual([r["id"] for r in rows], ["i1"])
        self.assertEqual(rows[0]["repo"], "owner/repo")

    def test_instance_show_and_remove(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        row = sb.instance_show("i1")
        self.assertEqual(row["id"], "i1")
        self.assertEqual(row["repo"], "owner/repo")
        self.assertTrue(sb.instance_remove("i1"))
        self.assertFalse(sb.instance_remove("i1"))
        self.assertFalse(sb.instance_remove("ghost"))

    def test_instance_add_rejects(self):
        with self.assertRaises(sb.SWEError) as ctx:
            sb.instance_add("", "repo", "commit", "desc")
        self.assertEqual(ctx.exception.code, "bad_instance")

    def test_instance_show_missing(self):
        with self.assertRaises(sb.SWEError) as ctx:
            sb.instance_show("ghost")
        self.assertEqual(ctx.exception.code, "instance_missing")


class TestSpecTests(SweCase):
    def test_tests_add_and_show(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        self.assertTrue(sb.tests_add("i1", "test_foo,test_bar", "test_baz"))
        spec = sb.tests_show("i1")
        self.assertEqual(spec["fail_to_pass"], ["test_foo", "test_bar"])
        self.assertEqual(spec["pass_to_pass"], ["test_baz"])

    def test_tests_add_missing_instance(self):
        with self.assertRaises(sb.SWEError) as ctx:
            sb.tests_add("ghost", "test_foo", "")
        self.assertEqual(ctx.exception.code, "instance_missing")

    def test_tests_show_missing(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        with self.assertRaises(sb.SWEError) as ctx:
            sb.tests_show("i1")
        self.assertEqual(ctx.exception.code, "spec_missing")


class PatchTests(SweCase):
    def test_patch_dryrun_valid(self):
        patch = """diff --git a/foo.py b/foo.py
index 1234567..abcdefg 100644
--- a/foo.py
+++ b/foo.py
@@ -1 +1 @@
-print('old')
+print('new')
"""
        res = sb.patch_apply_dryrun(patch)
        self.assertIn("applied", res)

    def test_patch_dryrun_invalid(self):
        res = sb.patch_apply_dryrun("this is not a patch")
        self.assertFalse(res["applied"])
        self.assertIn("error", res)

    def test_patch_dryrun_empty(self):
        res = sb.patch_apply_dryrun("")
        self.assertFalse(res["applied"])


class RunTests(SweCase):
    def test_run_instance(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        sb.tests_add("i1", "test_foo", "test_bar")
        res = sb.run_instance("i1", "pytest")
        self.assertIn("id", res)
        self.assertIn("resolved", res)
        self.assertIn("pass_rate", res)
        self.assertIn("ftp_pass", res)
        self.assertIn("ftp_fail", res)
        self.assertIn("ptp_pass", res)
        self.assertIn("ptp_fail", res)

    def test_run_instance_missing(self):
        with self.assertRaises(sb.SWEError) as ctx:
            sb.run_instance("ghost")
        self.assertEqual(ctx.exception.code, "instance_missing")

    def test_run_instance_no_spec(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        res = sb.run_instance("i1", "pytest")
        self.assertEqual(res["ftp_pass"], 0)
        self.assertEqual(res["ptp_pass"], 0)

    def test_run_all(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        sb.tests_add("i1", "test_foo", "test_bar")
        sb.instance_add("i2", "owner/repo2", "def456", "fix bug2")
        sb.tests_add("i2", "test_x", "test_y")
        rep = sb.run_all()
        self.assertEqual(rep["instances"], 2)
        self.assertIn("resolve_rate", rep)
        self.assertIn("pass_rate", rep)

    def test_run_all_empty(self):
        rep = sb.run_all()
        self.assertEqual(rep["instances"], 0)
        self.assertEqual(rep["resolve_rate"], 0.0)

    def test_run_persisted(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        sb.tests_add("i1", "test_foo", "test_bar")
        sb.run_instance("i1", "pytest")
        st = sb.load_state()
        self.assertEqual(len(st["runs"]), 1)
        self.assertEqual(st["runs"][0]["id"], "i1")


class ViewTests(SweCase):
    def test_check_view(self):
        out = sb.check_view()
        self.assertIn("SWE-BENCH LAYER", out)
        self.assertIn("local-only", out)

    def test_report_empty(self):
        self.assertIn("khaali", sb.report_view())

    def test_stats_shape(self):
        data = json.loads(sb.tool_swe_bench(op="stats"))
        for key in ("instances", "test_specs", "runs", "resolved",
                    "resolve_rate", "cache"):
            self.assertIn(key, data)


class CleanTests(SweCase):
    def test_dry_run(self):
        out = sb.tool_swe_bench(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirmed(self):
        sb.instance_add("i1", "owner/repo", "abc123", "fix bug")
        sb.tests_add("i1", "test_foo", "test_bar")
        sb.run_instance("i1", "pytest")
        rep = sb.clean("yes")
        self.assertEqual(rep["runs_dropped"], 1)
        st = sb.load_state()
        self.assertEqual(st["runs"], [])
        self.assertEqual(len(st["instances"]), 1)

    def test_clean_rejected(self):
        with self.assertRaises(sb.SWEError) as ctx:
            sb.clean("nope")
        self.assertEqual(ctx.exception.code, "confirm_needed")


class ToolTests(SweCase):
    def test_check_op(self):
        self.assertIn("SWE-BENCH LAYER", sb.tool_swe_bench(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", sb.tool_swe_bench(op="version"))

    def test_instance_flow(self):
        out = sb.tool_swe_bench(op="instance_add", instance_id="i1",
                                repo="owner/repo", base_commit="abc123",
                                problem_statement="fix bug")
        self.assertIn("✅", out)
        out = sb.tool_swe_bench(op="instances")
        self.assertIn("i1", out)
        out = sb.tool_swe_bench(op="instance_show", instance_id="i1")
        self.assertIn("owner/repo", out)
        out = sb.tool_swe_bench(op="instance_remove", instance_id="i1")
        self.assertIn("removed", out)
        self.assertIn("❌", sb.tool_swe_bench(op="instance_show", instance_id="i1"))

    def test_tests_flow(self):
        sb.tool_swe_bench(op="instance_add", instance_id="i1",
                          repo="owner/repo", base_commit="abc123",
                          problem_statement="fix bug")
        out = sb.tool_swe_bench(op="tests_add", instance_id="i1",
                                fail_to_pass="test_foo,test_bar",
                                pass_to_pass="test_baz")
        self.assertIn("✅", out)
        out = sb.tool_swe_bench(op="tests_show", instance_id="i1")
        self.assertIn("test_foo", out)
        self.assertIn("test_baz", out)

    def test_run_flow(self):
        sb.tool_swe_bench(op="instance_add", instance_id="i1",
                          repo="owner/repo", base_commit="abc123",
                          problem_statement="fix bug")
        sb.tool_swe_bench(op="tests_add", instance_id="i1",
                          fail_to_pass="test_foo", pass_to_pass="test_bar")
        out = sb.tool_swe_bench(op="run", instance_id="i1")
        self.assertIn("resolved", out)
        self.assertIn("FTP", out)
        self.assertIn("PTP", out)

    def test_run_all_flow(self):
        sb.tool_swe_bench(op="instance_add", instance_id="i1",
                          repo="owner/repo", base_commit="abc123",
                          problem_statement="fix bug")
        sb.tool_swe_bench(op="tests_add", instance_id="i1",
                          fail_to_pass="test_foo", pass_to_pass="test_bar")
        out = sb.tool_swe_bench(op="run_all")
        self.assertIn("EVAL", out)
        self.assertIn("instances", out)

    def test_never_raises(self):
        for kw in ({"op": "run", "instance_id": "ghost"},
                   {"op": "instance_show", "instance_id": "ghost"},
                   {"op": "instance_remove", "instance_id": "ghost"},
                   {"op": "tests_show", "instance_id": "ghost"}):
            out = sb.tool_swe_bench(**kw)
            self.assertIn("❌", out)

    def test_audit_rows(self):
        sb.tool_swe_bench(op="instance_add", instance_id="aud",
                          repo="r", base_commit="c", problem_statement="x")
        sb.tool_swe_bench(op="instance_remove", instance_id="aud")
        rows = Path(os.environ["OKTIMAS_SWEE_BENCH_AUDIT_LOG"]).read_text(
            encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(json.loads(rows[-1])["tool"], "swe_bench")


class DispatcherTests(SweCase):
    def test_non_prefix(self):
        self.assertIsNone(sb.handle_swe_bench_command("langfuse check"))
        self.assertIsNone(sb.handle_swe_bench_command("presidio check"))

    def test_swe_bench_route(self):
        self.assertIn("SWE-BENCH LAYER", sb.handle_swe_bench_command("swe_bench"))

    def test_swe_alias(self):
        self.assertIn("SWE-BENCH LAYER", sb.handle_swe_bench_command("swe check"))

    def test_sweb_alias(self):
        self.assertIn("SWE-BENCH LAYER", sb.handle_swe_bench_command("sweb version"))

    def test_instance_routes(self):
        self.assertIn("khaali", sb.handle_swe_bench_command("swe_bench instances"))
        self.assertIn("✅", sb.handle_swe_bench_command(
            "swe_bench instance add i1 owner/repo abc123 fix bug"))
        self.assertIn("i1", sb.handle_swe_bench_command("swe_bench instance show i1"))
        self.assertIn("removed", sb.handle_swe_bench_command(
            "swe_bench instance remove i1"))

    def test_tests_routes(self):
        sb.handle_swe_bench_command("swe_bench instance add i1 owner/repo abc123 fix bug")
        self.assertIn("✅", sb.handle_swe_bench_command(
            "swe_bench tests add i1 test_foo test_bar"))
        self.assertIn("test_foo", sb.handle_swe_bench_command(
            "swe_bench tests show i1"))

    def test_run_routes(self):
        sb.handle_swe_bench_command("swe_bench instance add i1 owner/repo abc123 fix bug")
        sb.handle_swe_bench_command("swe_bench tests add i1 test_foo test_bar")
        self.assertIn("resolved", sb.handle_swe_bench_command("swe_bench run i1"))
        self.assertIn("EVAL", sb.handle_swe_bench_command("swe_bench run_all"))

    def test_stats_route(self):
        self.assertIn("instances", sb.handle_swe_bench_command("swe_bench stats"))

    def test_report_route(self):
        self.assertIn("khaali", sb.handle_swe_bench_command("swe_bench report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", sb.handle_swe_bench_command("swe_bench clean"))

    def test_unknown_sub(self):
        self.assertIn("swe_bench ops", sb.handle_swe_bench_command("swe_bench bogus"))


if __name__ == "__main__":
    unittest.main()
