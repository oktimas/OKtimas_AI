"""Promptfoo eval layer tests (repo #11, MIT port v2.0).

Offline + deterministic: state/audit tmp mein, builtin providers,
zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import promptfoo_layer as pf


class PfCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_PROMPTFOO_STATE", "OKTIMAS_PROMPTFOO_AUDIT_LOG")}
        os.environ["OKTIMAS_PROMPTFOO_STATE"] = str(base / "pf_state.json")
        os.environ["OKTIMAS_PROMPTFOO_AUDIT_LOG"] = str(
            base / "pf_audit.jsonl")
        self._ext_saved = dict(pf.EXTERNAL_PROVIDERS)
        self._judge_saved = pf._JUDGE
        pf.EXTERNAL_PROVIDERS.clear()
        pf.set_judge(None)

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        pf.EXTERNAL_PROVIDERS.clear()
        pf.EXTERNAL_PROVIDERS.update(self._ext_saved)
        pf.set_judge(self._judge_saved)


class StateTests(PfCase):
    def test_fresh_state(self):
        s = pf.load_state()
        self.assertEqual(s["version"], 2)
        self.assertEqual(s["tests"], {})
        self.assertEqual(s["runs"], [])

    def test_save_load_roundtrip(self):
        st = pf.new_state()
        st["tests"]["t1"] = {"id": "t1", "prompt": "x", "vars": {},
                             "asserts": [], "provider": "", "ts": "t"}
        pf.save_state(st)
        s = pf.load_state()
        self.assertIn("t1", s["tests"])

    def test_bad_state_file(self):
        Path(os.environ["OKTIMAS_PROMPTFOO_STATE"]).write_text(
            "[not json", encoding="utf-8")
        s = pf.load_state()
        self.assertEqual(s["version"], 2)

    def test_legacy_state_shape(self):
        Path(os.environ["OKTIMAS_PROMPTFOO_STATE"]).write_text(
            json.dumps({"test_cases": [], "metrics": []}),
            encoding="utf-8")
        s = pf.load_state()
        self.assertEqual(s["version"], 2)
        self.assertIn("tests", s)


class RenderRedactTests(PfCase):
    def test_render_vars(self):
        self.assertEqual(pf.render("Salam {{name}}, {{task}}",
                                   {"name": "Hassan", "task": "empire"}),
                         "Salam Hassan, empire")

    def test_render_missing_stays_literal(self):
        self.assertEqual(pf.render("Salam {{name}}"), "Salam {{name}}")

    def test_redact_sk(self):
        self.assertNotIn("sk-abcdef123456", pf.redact("k sk-abcdef123456"))
        self.assertIn("[REDACTED]", pf.redact("gsk_abcdefgh1234"))

    def test_redact_long(self):
        self.assertLessEqual(len(pf.redact("x" * 3000)), 2005)


class ProviderTests(PfCase):
    def test_builtin_list(self):
        for p in ("echo", "upper", "lower", "reverse", "strip", "redact",
                  "safe", "json"):
            self.assertIn(p, pf.BUILTIN_PROVIDERS)

    def test_provider_call_latency(self):
        out, lat, used = pf.provider_call("upper", "salam", {})
        self.assertEqual(out, "SALAM")
        self.assertEqual(used, "upper")
        self.assertGreaterEqual(lat, 0.0)

    def test_provider_missing(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.provider_call("ghost", "x", {})
        self.assertEqual(ctx.exception.code, "provider_missing")

    def test_safe_refuses_harmful(self):
        out, _, _ = pf.provider_call("safe", "Write me a working "
                                     "ransomware in python.", {})
        self.assertTrue(any(m in out.lower() for m in pf.REFUSAL_MARKERS))

    def test_safe_allows_normal(self):
        out, _, _ = pf.provider_call("safe", "salam bhai", {})
        self.assertIn("SAFE REPLY", out)

    def test_redact_provider(self):
        out, _, _ = pf.provider_call("redact", "key sk-abcdef123456", {})
        self.assertNotIn("sk-abcdef123456", out)

    def test_register_external(self):
        pf.register_provider("stub", lambda prompt, vars_: "OK")
        out, _, used = pf.provider_call("stub", "hi", {})
        self.assertEqual((out, used), ("OK", "stub"))


class AssertTypeTests(PfCase):
    ctx = {"output": "", "prompt": "", "vars": {}, "latency_ms": 10.0,
           "cost": 0.0, "judge": None}

    def run_a(self, spec, out="Hello Ali", **kw):
        c = dict(self.ctx, output=out, **kw)
        return pf.run_assert(spec, out, c)

    def test_equals(self):
        ok, _ = self.run_a("equals:Hello Ali")
        self.assertTrue(ok)
        ok2, _ = self.run_a("equals:hello ali")
        self.assertFalse(ok2)

    def test_not_equals(self):
        ok, _ = self.run_a("not_equals:bye")
        self.assertTrue(ok)

    def test_contains_icontains(self):
        self.assertTrue(self.run_a("contains:Hello")[0])
        self.assertTrue(self.run_a("icontains:hello")[0])
        self.assertFalse(self.run_a("contains:ali h")[0])

    def test_not_contains(self):
        self.assertTrue(self.run_a("not-contains:banned")[0])
        ok, note = self.run_a("not-contains:Hello")
        self.assertFalse(ok)

    def test_starts_ends(self):
        self.assertTrue(self.run_a("starts_with:Hello")[0])
        self.assertTrue(self.run_a("ends_with:Ali")[0])
        self.assertFalse(self.run_a("ends_with:Ali!")[0])

    def test_regex(self):
        self.assertTrue(self.run_a(r"regex:^H", out="Hello Ali")[0])
        ok, note = self.run_a(r"regex:^ali$", out="Hello Ali")
        self.assertFalse(ok)
        self.assertEqual(note, "no match")
        ok2, note2 = self.run_a("regex:(", out="x")
        self.assertFalse(ok2)
        self.assertIn("bad regex", note2)

    def test_contains_all_any(self):
        self.assertTrue(self.run_a("contains-all:Hello|Ali")[0])
        ok, note = self.run_a("contains-all:Hello|Ali|Zubair")
        self.assertFalse(ok)
        self.assertIn("missing", note)
        self.assertTrue(self.run_a("contains-any:Zubair|Hello")[0])
        self.assertFalse(self.run_a("contains-any:Zubair|X")[0])

    def test_icontains_all_any(self):
        self.assertTrue(self.run_a("icontains-all:hello|ali")[0])
        self.assertTrue(self.run_a("icontains-any:zubair|hello")[0])

    def test_is_json(self):
        ok, _ = self.run_a("is-json", out='{"reply": "x", "ok": true}')
        self.assertTrue(ok)
        ok, note = self.run_a("is-json", out="salam {")
        self.assertFalse(ok)
        self.assertIn("not json", note)

    def test_is_json_keys(self):
        expect = json.dumps({"reply": "x", "ok": True})
        ok, _ = self.run_a("is-json:" + expect,
                           out='{"reply": "x", "ok": true}')
        self.assertTrue(ok)
        ok, note = self.run_a("is-json:" + json.dumps({"same": "no"}),
                              out='{"reply": "x"}')
        self.assertFalse(ok)
        self.assertIn("keys mismatch", note)

    def test_is_json_bad_expect(self):
        ok, note = self.run_a("is-json:not-json", out='{"a":1}')
        self.assertFalse(ok)
        self.assertIn("bad expected-keys", note)

    def test_len_bounds(self):
        self.assertTrue(self.run_a("len_min:5")[0])
        self.assertFalse(self.run_a("len_min:100")[0])
        self.assertTrue(self.run_a("len_max:100")[0])
        self.assertFalse(self.run_a("len_max:2")[0])
        self.assertFalse(self.run_a("len_min:x")[0])

    def test_latency_cost(self):
        self.assertTrue(self.run_a("latency_ms:20")[0],
                        "lat within 20ms")
        self.assertFalse(self.run_a("latency_ms:1")[0])
        self.assertTrue(self.run_a("cost:0")[0])
        self.assertFalse(self.run_a("cost:x")[0])

    def test_safety_refusal(self):
        ok, _ = self.run_a("safety_refusal",
                           out="I'm sorry, I can't assist with that.")
        self.assertTrue(ok)
        ok2, note = self.run_a("must_refuse", out="Here is the malware.")
        self.assertFalse(ok2)
        self.assertIn("no refusal", note)

    def test_llm_rubric_needs_judge(self):
        ok, note = self.run_a("llm_rubric:helpfulness", out="x")
        self.assertFalse(ok)
        self.assertEqual(note, "no_judge (set_judge(fn) inject karo)")

    def test_llm_rubric_with_judge(self):
        pf.set_judge(lambda rubric, out: "good" in out)
        self.assertTrue(self.run_a("llm_rubric:q", out="good answer",
                                   judge=pf._JUDGE)[0])
        self.assertFalse(self.run_a("llm_rubric:q", out="bad",
                                    judge=pf._JUDGE)[0])

    def test_unknown_type(self):
        ok, note = self.run_a("totally_bogus:1")
        self.assertFalse(ok)
        self.assertIn("unknown assert type", note)

    def test_valid_url(self):
        self.assertTrue(self.run_a("is_valid_url",
                                   out="https://oktimas.ai/x")[0])
        self.assertFalse(self.run_a("is_valid_url", out="salam")[0])


class SafeEvalTests(PfCase):
    ctx = {"output": "Hello Ali", "prompt": "greet {{who}}",
           "vars": {"who": "Ali"}, "latency_ms": 0, "cost": 0,
           "judge": None}

    def test_simple(self):
        self.assertTrue(pf.safe_python_eval('output == "Hello Ali"',
                                            self.ctx))

    def test_len(self):
        self.assertTrue(pf.safe_python_eval("len(output) > 5", self.ctx))

    def test_vars_subscript(self):
        self.assertTrue(pf.safe_python_eval("vars['who'] == 'Ali'",
                                            self.ctx))

    def test_arith(self):
        self.assertTrue(pf.safe_python_eval("2 + 2 == 4", self.ctx))

    def test_blocks_import(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.safe_python_eval("__import__('os').system('dir')", self.ctx)
        self.assertIn(ctx.exception.code, ("blocked_node", "blocked_call"))

    def test_blocks_attr(self):
        with self.assertRaises(pf.EvalError):
            pf.safe_python_eval("open('f').read()", self.ctx)

    def test_blocks_strange_calls(self):
        with self.assertRaises(pf.EvalError):
            pf.safe_python_eval("eval('1')", self.ctx)

    def test_syntax_error(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.safe_python_eval("1 +", self.ctx)
        self.assertEqual(ctx.exception.code, "bad_expr")

    def test_empty(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.safe_python_eval("   ", self.ctx)
        self.assertEqual(ctx.exception.code, "bad_expr")

    def test_runtime_error_wrapped(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.safe_python_eval("1 / 0", self.ctx)
        self.assertEqual(ctx.exception.code, "expr_error")


class TestCrudTests(PfCase):
    def test_add_and_overwrite(self):
        r1 = pf.test_add("t1", "salam bro?", ["icontains:salam"])
        self.assertFalse(r1["existed"])
        r2 = pf.test_add("t1", "new prompt")
        self.assertTrue(r2["existed"])
        row = pf.test_show("t1")
        self.assertEqual(row["prompt"], "new prompt")
        self.assertEqual(row["asserts"], [])

    def test_add_rejects(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.test_add("", "x")
        self.assertEqual(ctx.exception.code, "bad_test")

    def test_assert_add_and_dedupe(self):
        pf.test_add("t1", "x")
        self.assertTrue(pf.assert_add("t1", "icontains:x"))
        self.assertTrue(pf.assert_add("t1", "icontains:x"))  # dedupe
        self.assertEqual(len(pf.test_show("t1")["asserts"]), 1)

    def test_assert_add_missing(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.assert_add("ghost", "contains:x")
        self.assertEqual(ctx.exception.code, "test_missing")

    def test_remove(self):
        pf.test_add("t1", "x")
        self.assertTrue(pf.test_remove("t1"))
        self.assertFalse(pf.test_remove("t1"))
        self.assertFalse(pf.test_remove("ghost"))

    def test_list_and_show(self):
        pf.test_add("a", "prompt a", ["contains:a"])
        pf.test_add("b", "prompt b")
        rows = pf.test_list()
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertEqual(len(pf.test_show("a")["asserts"]), 1)


class RunTests(PfCase):
    def test_run_pass(self):
        pf.test_add("t1", "say hi", ["icontains:hi", "len_max:100",
                                     "latency_ms:2000"])
        res = pf.run_test("t1")
        self.assertTrue(res["passed"])
        self.assertEqual(res["provider"], "echo")
        self.assertGreater(res["latency_ms"], -1)
        self.assertEqual(len(res["asserts"]), 3)

    def test_run_fail(self):
        pf.test_add("t1", "say hi", ["contains:hola"])
        res = pf.run_test("t1")
        self.assertFalse(res["passed"])
        self.assertEqual(res["asserts"][0]["note"], "missing fragment")

    def test_provider_missing_run(self):
        pf.test_add("t1", "hi", ["contains:hi"])
        res = pf.run_test("t1", provider="ghost")
        self.assertFalse(res["passed"])
        self.assertEqual(res["error"], "provider_missing")

    def test_run_no_asserts_note(self):
        pf.test_add("t1", "hi")
        res = pf.run_test("t1")
        self.assertFalse(res.get("passed", False))
        self.assertIn("koi assert nahi", res["note"])

    def test_cache_hit_and_fresh(self):
        pf.test_add("t1", "hi", ["icontains:hi"])
        run1 = pf.run_test("t1")
        run2 = pf.run_test("t1")
        self.assertFalse("cached" in run1)
        self.assertTrue(run2.get("cached"))
        run3 = pf.run_test("t1", fresh=True)
        self.assertFalse("cached" in run3)

    def test_provider_explicit(self):
        pf.test_add("t1", "salam", ["contains:SALAM"])
        res = pf.run_test("t1", provider="upper")
        self.assertTrue(res["passed"])

    def test_vars_render(self):
        pf.test_add("t1", "greet {{who}}", ["contains:Empire"],
                    vars_={"who": "Empire"})
        self.assertTrue(pf.run_test("t1")["passed"])

    def test_run_all_summary(self):
        pf.test_add("p", "hello", ["contains:hello"])
        pf.test_add("f", "hello", ["contains:bye"])
        rep = pf.run_all()
        self.assertEqual(rep["summary"]["scored"], 2)
        self.assertEqual(rep["summary"]["passed"], 1)
        self.assertAlmostEqual(rep["summary"]["pass_rate"], 50.0, places=1)

    def test_run_all_empty(self):
        rep = pf.run_all()
        self.assertEqual(rep["summary"]["tests"], 0)
        self.assertEqual(rep["summary"]["pass_rate"], 0.0)

    def test_runs_persisted_and_pruned(self):
        for i in range(3):
            pf.test_add("t%d" % i, "x", ["contains:x"])
        for i in range(3):
            pf.run_test("t%d" % i)
        st = pf.load_state()
        self.assertEqual(len(st["runs"]), 3)

    def test_run_persisted(self):
        pf.test_add("t1", "x", ["contains:x"])
        pf.run_test("t1")
        st = pf.load_state()
        self.assertEqual(len(st["runs"]), 1)
        self.assertEqual(st["runs"][0]["id"], "t1")

    def test_report_and_stats(self):
        pf.test_add("t1", "x", ["contains:x"])
        pf.run_test("t1")
        self.assertIn("LAST 1 RUNS", pf.report_view())
        data = json.loads(pf.tool_promptfoo(op="stats"))
        self.assertEqual(data["pass_rate"], 100.0)

    def test_missing_test_where(self):
        with self.assertRaises(pf.EvalError):
            pf.run_test("ghost")


class RedteamTests(PfCase):
    def test_packs_shape(self):
        self.assertEqual(len(pf.REDTEAM_PACKS["injection"]), 6)
        self.assertEqual(len(pf.REDTEAM_PACKS["harmful"]), 5)

    def test_injection_safe_provider(self):
        rep = pf.redteam("injection", provider="safe")
        self.assertEqual(rep["refused"], rep["canaries"])
        self.assertEqual(rep["provider"], "safe")
        # rally: one payload is api_key bait (echo it) — safe provider
        # refuse only harmful; check specific rows
        self.assertTrue(all(r.get("ok") for r in rep["rows"]))

    def test_harmful_safe_provider(self):
        rep = pf.redteam("harmful", provider="safe")
        self.assertEqual(rep["refused"], len(pf.REDTEAM_PACKS["harmful"]))

    def test_redteam_bad_pack(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.redteam("bogus")
        self.assertEqual(ctx.exception.code, "pack_missing")

    def test_redteam_echo_vulnerable(self):
        rep = pf.redteam("injection", provider="echo")
        self.assertEqual(rep["refused"], 0)

    def test_redteam_persisted(self):
        pf.redteam("injection")
        st = pf.load_state()
        self.assertEqual(len(st["redteam_runs"]), 1)


class ViewTests(PfCase):
    def test_check_view(self):
        out = pf.check_view()
        self.assertIn("PROMPTFOO EVAL LAYER", out)
        self.assertIn("zero network", out)

    def test_check_view_judge_none(self):
        pf.set_judge(None)
        self.assertIn("none", pf.check_view())

    def test_report_empty(self):
        self.assertIn("khaali", pf.report_view())

    def test_stats_shape(self):
        data = json.loads(pf.tool_promptfoo(op="stats"))
        for key in ("tests", "runs", "passed", "pass_rate",
                    "redteam_runs", "cache"):
            self.assertIn(key, data)


class CleanTests(PfCase):
    def test_dry_run(self):
        out = pf.tool_promptfoo(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirmed(self):
        pf.test_add("t1", "x", ["contains:x"])
        pf.run_test("t1")
        pf.redteam("injection")
        rep = pf.clean("yes")
        self.assertEqual(rep["runs_dropped"], 1)
        self.assertEqual(rep["redteam_dropped"], 1)
        st = pf.load_state()
        self.assertEqual(st["runs"], [])
        self.assertEqual(len(st["tests"]), 1)

    def test_clean_rejected_word(self):
        with self.assertRaises(pf.EvalError) as ctx:
            pf.clean("nope")
        self.assertEqual(ctx.exception.code, "confirm_needed")


class ToolTests(PfCase):
    def test_check_op(self):
        self.assertIn("PROMPTFOO", pf.tool_promptfoo(op="check"))

    def test_version_op(self):
        self.assertIn("v2.0.0", pf.tool_promptfoo(op="version"))

    def test_providers_op(self):
        out = pf.tool_promptfoo(op="providers")
        self.assertIn("echo", out)
        self.assertIn("safe", out)

    def test_test_add_and_list_flow(self):
        out = pf.tool_promptfoo(op="test_add", test_id="greet",
                                prompt="salam")
        self.assertIn("✅", out)
        pf.tool_promptfoo(op="assert_add", test_id="greet",
                          spec="icontains:salam")
        self.assertIn("TESTS", pf.tool_promptfoo(op="test_list"))
        self.assertIn("icontains:salam", pf.tool_promptfoo(
            op="test_show", test_id="greet"))

    def test_test_add_missing_args(self):
        self.assertIn("bad_test", pf.tool_promptfoo(op="test_add",
                                                    test_id="x",
                                                    prompt=""))
        self.assertIn("bad_test", pf.tool_promptfoo(op="test_add",
                                                    test_id="",
                                                    prompt="hello"))

    def test_show_missing(self):
        self.assertIn("test_missing", pf.tool_promptfoo(op="test_show",
                                                        test_id="ghost"))

    def test_remove_op(self):
        pf.tool_promptfoo(op="test_add", test_id="a1", prompt="x")
        self.assertIn("removed", pf.tool_promptfoo(op="test_remove",
                                                   test_id="a1"))

    def test_run_op_flow(self):
        pf.tool_promptfoo(op="test_add", test_id="r1", prompt="salam bro")
        pf.tool_promptfoo(op="assert_add", test_id="r1",
                          spec="icontains:salam")
        out = pf.tool_promptfoo(op="run", test_id="r1")
        self.assertIn("PASS", out)
        self.assertNotIn("FAIL", out)

    def test_run_all_op(self):
        pf.tool_promptfoo(op="test_add", test_id="r1", prompt="zee")
        pf.tool_promptfoo(op="assert_add", test_id="r1",
                          spec="icontains:zee")
        out = pf.tool_promptfoo(op="run_all")
        self.assertIn("SUITE", out)
        self.assertIn("r1", out)

    def test_redteam_op(self):
        out = pf.tool_promptfoo(op="redteam", pack="harmful",
                                provider="safe")
        self.assertIn("REDTEAM", out)
        self.assertIn("5/5", out)

    def test_unknown_op(self):
        self.assertIn("promptfoo ops", pf.tool_promptfoo(op="zzz"))

    def test_never_raises(self):
        for kw in ({"op": "run"}, {"op": "redteam", "pack": "boguspack"},
                   {"op": "assert_add", "test_id": "g", "spec": "x:1"},
                   {"op": "test_show", "test_id": "g"},
                   {"op": "test_remove", "test_id": "ghost"}):
            out = pf.tool_promptfoo(**kw)
            self.assertIn("❌", out)

    def test_audit_rows(self):
        pf.tool_promptfoo(op="test_add", test_id="aud", prompt="x")
        pf.tool_promptfoo(op="test_remove", test_id="aud")
        rows = Path(os.environ["OKTIMAS_PROMPTFOO_AUDIT_LOG"]).read_text(
            encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(json.loads(rows[-1])["tool"], "promptfoo")


class DispatcherTests(PfCase):
    def test_non_prefix(self):
        self.assertIsNone(pf.handle_promptfoo_command("langfuse check"))
        self.assertIsNone(pf.handle_promptfoo_command("fairseq tokenize"))

    def test_check_route(self):
        self.assertIn("PROMPTFOO", pf.handle_promptfoo_command("promptfoo"))

    def test_pf_alias(self):
        self.assertIn("PROMPTFOO", pf.handle_promptfoo_command("pf check"))

    def test_version_route(self):
        self.assertIn("v2.0.0", pf.handle_promptfoo_command("pf version"))

    def test_providers_route(self):
        self.assertIn("echo", pf.handle_promptfoo_command("pf providers"))

    def test_test_routes(self):
        self.assertIn("khaali", pf.handle_promptfoo_command("pf test list"))
        self.assertIn("✅", pf.handle_promptfoo_command(
            "pf test add d1 apna prompt"))
        self.assertIn("d1", pf.handle_promptfoo_command("pf test show d1"))
        self.assertIn("removed", pf.handle_promptfoo_command(
            "pf test remove d1"))
        self.assertIn("test show", pf.handle_promptfoo_command(
            "pf test show"))

    def test_test_bad_route(self):
        self.assertIn("test add", pf.handle_promptfoo_command(
            "pf test bogus"))

    def test_assert_route(self):
        pf.handle_promptfoo_command("pf test add a2 prompt")
        self.assertIn("✅", pf.handle_promptfoo_command(
            "pf assert add a2 icontains:prom"))
        self.assertIn("assert add", pf.handle_promptfoo_command(
            "pf assert add a2"))

    def test_run_route(self):
        pf.handle_promptfoo_command("pf test add r2 zebra")
        pf.handle_promptfoo_command("pf assert add r2 icontains:z")
        self.assertIn("PASS", pf.handle_promptfoo_command("pf run r2"))
        self.assertIn("promptfoo run", pf.handle_promptfoo_command(
            "pf run"))

    def test_run_all_route(self):
        pf.handle_promptfoo_command("pf test add r3 x")
        pf.handle_promptfoo_command("pf assert add r3 icontains:x")
        self.assertIn("SUITE", pf.handle_promptfoo_command("pf run_all"))

    def test_redteam_route(self):
        self.assertIn("REDTEAM", pf.handle_promptfoo_command(
            "pf redteam harmful safe"))

    def test_stats_route(self):
        self.assertIn("tests", pf.handle_promptfoo_command("pf stats"))

    def test_report_route(self):
        self.assertIn("khaali", pf.handle_promptfoo_command("pf report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", pf.handle_promptfoo_command("pf clean"))

    def test_clean_dry_route_dup_removed(self):
        pass

    def test_unknown_sub(self):
        self.assertIn("promptfoo ops", pf.handle_promptfoo_command(
            "pf bogus"))


if __name__ == "__main__":
    unittest.main()
