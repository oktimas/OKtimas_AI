"""Langfuse observability layer tests (repo #10, core MIT-Expat port).

Offline + deterministic: SQLite + audit tmp mein, price map injectable,
koi network call nahi.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langfuse_layer as lf


class LfCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(lf.close_all)      # tmp cleanup se pehle band
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_LANGFUSE_DB", "OKTIMAS_LANGFUSE_AUDIT_LOG")}
        base = Path(self.tmp.name)
        os.environ["OKTIMAS_LANGFUSE_DB"] = str(base / "langfuse.db")
        os.environ["OKTIMAS_LANGFUSE_AUDIT_LOG"] = str(base / "audit.jsonl")
        self.price_file = base / "prices.json"
        self._price_saved = lf._PRICE_FILE
        lf._PRICE_FILE = self.price_file

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        lf._PRICE_FILE = self._price_saved


class TraceTests(LfCase):
    def test_create_and_list(self):
        st = lf.Store()
        tid = st.create_trace("demo run")
        rows = st.list_traces()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], tid)
        self.assertEqual(rows[0]["status"], "running")

    def test_end_trace(self):
        st = lf.Store()
        tid = st.create_trace("demo run")
        self.assertEqual(st.end_trace(tid, "done", 120.0), 1)
        t = st.get_trace(tid)
        self.assertEqual(t["status"], "done")
        self.assertEqual(t["latency_ms"], 120.0)
        self.assertEqual(st.end_trace("ghost"), 0)

    def test_trace_filter(self):
        st = lf.Store()
        st.create_trace("alpha task")
        st.create_trace("beta task")
        rows = st.list_traces(trace_filter="alpha")
        self.assertEqual(len(rows), 1)

    def test_get_trace_shape(self):
        st = lf.Store()
        tid = st.create_trace("alpha task", tags=["crm"], meta={"k": "v"})
        t = st.get_trace(tid)
        for key in ("id", "ts", "name", "user", "session", "tags", "meta",
                    "status", "latency_ms", "spans", "events", "scores"):
            self.assertIn(key, t)

    def test_get_trace_missing(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.get_trace("ghost")
        self.assertEqual(ctx.exception.code, "not_found")


class RedactTests(LfCase):
    def test_masks_sk(self):
        out = lf.redact("call with sk-abcdef123456 please")
        self.assertNotIn("sk-abcdef123456", out)
        self.assertIn("[REDACTED]", out)

    def test_masks_gsk_aiza_bearer(self):
        self.assertIn("[REDACTED]", lf.redact("gsk_abcdefgh12345678"))
        self.assertIn("[REDACTED]", lf.redact("AIzaabcdefgh123456"))
        self.assertIn("[REDACTED]", lf.redact("Bearer abcdef123456789"))

    def test_masks_api_key_label(self):
        self.assertIn("[REDACTED]", lf.redact("api_key: abcdefgh123"))

    def test_safe_text_unchanged(self):
        self.assertEqual(lf.redact("salam bhai"), "salam bhai")

    def test_long_truncated(self):
        out = lf.redact("x" * 3000)
        self.assertLessEqual(len(out), 2005)


class SpanGenTests(LfCase):
    def test_span_round_trip(self):
        st = lf.Store()
        tid = st.create_trace("r")
        oid = st.log_span("call tool", tid, 40.0, "in text", "out text")
        obs = st.list_obs(tid)
        self.assertEqual(len(obs), 1)
        self.assertEqual(obs[0]["id"], oid)
        self.assertEqual(obs[0]["type"], "span")
        self.assertEqual(obs[0]["status"], "ok")

    def test_span_bad_trace(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.log_span("x", "")
        self.assertEqual(ctx.exception.code, "bad_trace")

    def test_span_redacts_input(self):
        st = lf.Store()
        tid = st.create_trace("r")
        st.log_span("x", tid, 1.0, "key sk-abcdef123456", "out")
        self.assertNotIn("sk-abcdef123456",
                         st.list_obs(tid)[0]["input"])

    def test_generation_zero_cost_without_prices(self):
        st = lf.Store()
        tid = st.create_trace("r")
        row = st.log_generation("g", tid, "gpt-x", "hi", "yo", 100, 50)
        self.assertEqual(row["cost"], 0.0)

    def test_generation_with_price_map(self):
        self.price_file.write_text(
            json.dumps({"gpt*": {"in": 0.0005, "out": 0.0015},
                        "default": {"in": 0.0, "out": 0.0}}),
            encoding="utf-8")
        st = lf.Store()
        tid = st.create_trace("r")
        row = st.log_generation("g", tid, "gpt-4o", "hi", "yo", 1000, 1000)
        self.assertAlmostEqual(row["cost"], 0.002, places=6)

    def test_compute_cost_fnmatch(self):
        self.price_file.write_text(
            json.dumps({"gpt*": {"in": 0.0005, "out": 0.0015},
                        "default": {"in": 0.01, "out": 0.01}}),
            encoding="utf-8")
        self.assertAlmostEqual(lf.compute_cost("gpt-4o", 1000, 0), 0.0005)
        self.assertAlmostEqual(lf.compute_cost("mystery", 1000, 0), 0.01)

    def test_generation_fields(self):
        st = lf.Store()
        tid = st.create_trace("r")
        st.log_generation("g", tid, "m", "p", "c", 10, 20, 5.0)
        obs = st.list_obs(tid)
        self.assertEqual(obs[0]["type"], "generation")
        self.assertEqual(obs[0]["usage_in"], 10)
        self.assertEqual(obs[0]["usage_out"], 20)


class EventScoreTests(LfCase):
    def test_event_round_trip(self):
        st = lf.Store()
        tid = st.create_trace("r")
        eid = st.add_event(tid, "cache_hit", '{"latency": 3}')
        evs = st.list_events(tid)
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["name"], "cache_hit")

    def test_event_bad_trace(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.add_event("", "x")
        self.assertEqual(ctx.exception.code, "bad_trace")

    def test_score_needs_anchor(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.add_score("quality", 4.0)
        self.assertEqual(ctx.exception.code, "anchor_missing")

    def test_score_round_trip(self):
        st = lf.Store()
        tid = st.create_trace("r")
        st.add_score("quality", 4.5, trace_id=tid, comment="good")
        rows = st.list_scores(tid)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["value"], 4.5)

    def test_score_mean(self):
        st = lf.Store()
        tid = st.create_trace("r")
        st.add_score("quality", 4.0, trace_id=tid)
        st.add_score("quality", 2.0, trace_id=tid)
        self.assertEqual(st.score_mean("quality"), 3.0)
        self.assertIsNone(st.score_mean("missing"))


class PromptTests(LfCase):
    def test_create_versioned(self):
        st = lf.Store()
        a = st.create_prompt("greet", "Salam {{name}}!")
        b = st.create_prompt("greet", "Assalam-o-alaikum {{name}}")
        self.assertEqual(a["version"], 1)
        self.assertEqual(b["version"], 2)

    def test_create_empty_rejected(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.create_prompt("", "x")
        self.assertEqual(ctx.exception.code, "bad_prompt")

    def test_get_latest_and_version(self):
        st = lf.Store()
        st.create_prompt("greet", "v1 text")
        st.create_prompt("greet", "v2 text")
        self.assertEqual(st.get_prompt("greet")["template"], "v2 text")
        self.assertEqual(st.get_prompt("greet", version=1)["template"],
                         "v1 text")

    def test_get_missing(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.get_prompt("ghost")
        self.assertEqual(ctx.exception.code, "prompt_missing")

    def test_labels(self):
        st = lf.Store()
        st.create_prompt("greet", "v1", labels=["dev"])
        self.assertTrue(st.label_prompt("greet", 1, "production"))
        got = st.get_prompt("greet", label="production")
        self.assertEqual(got["version"], 1)
        self.assertFalse(st.label_prompt("ghost", 1, "production"))
        with self.assertRaises(lf.ObserveError):
            st.get_prompt("greet", label="staging")

    def test_list_prompts(self):
        st = lf.Store()
        st.create_prompt("a", "t")
        st.create_prompt("a", "t2")
        st.render_prompt("a", {"x": "y"})
        prs = st.list_prompts()
        self.assertEqual(len(prs), 1)
        self.assertEqual(prs[0]["version"], 2)
        self.assertEqual(prs[0]["uses"], 1)

    def test_render_vars(self):
        st = lf.Store()
        st.create_prompt("greet", "Salam {{name}}, {{task}} ready")
        out = st.render_prompt("greet", {"name": "Hassan", "task": "empire"})
        self.assertEqual(out, "Salam Hassan, empire ready")

    def test_render_missing_vars(self):
        st = lf.Store()
        st.create_prompt("greet", "Salam {{name}}")
        with self.assertRaises(lf.ObserveError) as ctx:
            st.render_prompt("greet", {})
        self.assertEqual(ctx.exception.code, "missing_vars")

    def test_render_usage_counted(self):
        st = lf.Store()
        st.create_prompt("greet", "hi")
        st.render_prompt("greet", {})
        st.render_prompt("greet", {})
        self.assertEqual(st.list_prompts()[0]["uses"], 2)


class DatasetTests(LfCase):
    def test_add_and_list(self):
        st = lf.Store()
        st.add_dataset_item("crm_eval", "customer says kya haal hai",
                            "greeting")
        ds = st.list_datasets()
        self.assertEqual(ds[0]["name"], "crm_eval")
        self.assertEqual(ds[0]["items"], 1)

    def test_add_rejected(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.add_dataset_item("", "x")
        self.assertEqual(ctx.exception.code, "bad_dataset")

    def test_get_dataset(self):
        st = lf.Store()
        st.add_dataset_item("ds", "in one", "exp one")
        items = st.get_dataset("ds")
        self.assertEqual(items[0]["expected"], "exp one")

    def test_get_dataset_missing(self):
        st = lf.Store()
        with self.assertRaises(lf.ObserveError) as ctx:
            st.get_dataset("ghost")
        self.assertEqual(ctx.exception.code, "dataset_missing")

    def test_record_run(self):
        st = lf.Store()
        for inp, exp in (("a", "a"), ("b", "b"), ("c", "x")):
            st.add_dataset_item("acc", inp, exp)
        metrics = st.record_run("acc", [{"got": "a"}, {"got": "b"},
                                        {"got": "c"}])
        self.assertEqual(metrics["passed"], 2)
        self.assertEqual(metrics["total"], 3)
        self.assertAlmostEqual(metrics["accuracy"], 66.67, places=1)

    def test_record_run_results(self):
        st = lf.Store()
        st.add_dataset_item("acc", "a", "a")
        metrics = st.record_run("acc", [{"got": "a"}, {"got": "zz"}])
        self.assertEqual(metrics["total"], 1)


class AnalyticsTests(LfCase):
    def test_cost_report_empty(self):
        rep = lf.Store().cost_report()
        self.assertEqual(rep["total_cost"], 0.0)
        self.assertEqual(rep["error_rate"], 0.0)

    def test_cost_report_models(self):
        self.price_file.write_text(
            json.dumps({"gpt*": {"in": 0.001, "out": 0.002}}),
            encoding="utf-8")
        st = lf.Store()
        tid = st.create_trace("r")
        st.log_generation("g", tid, "gpt-4o", "p", "c", 1000, 1000)
        rep = st.cost_report()
        self.assertAlmostEqual(rep["total_cost"], 0.003, places=6)
        self.assertEqual(rep["models"][0]["calls"], 1)

    def test_error_rate(self):
        st = lf.Store()
        tid = st.create_trace("r")
        st.log_span("ok span", tid, 5, span_status="ok")
        st.log_span("fail span", tid, 5, span_status="error")
        self.assertAlmostEqual(st.cost_report()["error_rate"], 50.0,
                               places=1)

    def test_latency_percentiles_empty(self):
        lat = lf.Store().latency_percentiles()
        self.assertEqual(lat["count"], 0)
        self.assertEqual(lat["p50"], 0.0)

    def test_latency_percentiles(self):
        st = lf.Store()
        for ms in (10, 90, 50, 200):
            tid = st.create_trace("t%d" % ms)
            st.end_trace(tid, "done", float(ms))
        lat = st.latency_percentiles()
        self.assertEqual(lat["count"], 4)
        self.assertEqual(lat["p50"], 50.0)
        self.assertEqual(lat["p95"], 200.0)

    def test_stats_shape(self):
        st = lf.Store()
        tid = st.create_trace("s")
        st.log_span("x", tid, 1)
        s = st.stats()
        for key in ("traces", "spans", "generations", "events", "scores",
                    "prompts", "dataset_items", "runs", "total_cost"):
            self.assertIn(key, s)


class PruneTests(LfCase):
    def test_prune_traces(self):
        st = lf.Store()
        ids = []
        for i in range(6):
            tid = st.create_trace("t%d" % i)
            st.log_span("x", tid, 1)
            ids.append(tid)
        rep = st.prune(trace_keep=3)
        self.assertEqual(rep["traces_dropped"], 3)
        self.assertEqual(len(st.list_traces(limit=10)), 3)
        # purane trace ka span bhi chala
        self.assertIsNone(self._trace_exists(st, ids[0]))

    def _trace_exists(self, st, tid):
        try:
            st.get_trace(tid)
            return True
        except Exception:
            return None

    def test_prune_no_OP(self):
        st = lf.Store()
        st.create_trace("t")
        rep = st.prune(trace_keep=10)
        self.assertEqual(rep["traces_dropped"], 0)


class FacadeTests(LfCase):
    def test_trace_span_generation(self):
        obs = lf.Observe()
        tid = obs.trace("empire run", session="s1")
        oid = obs.span("call tool x", tid, 25.0, "in", "out")
        row = obs.generation("gpt call", tid, "gpt-4o", "in", "out", 10, 5)
        self.assertTrue(oid)
        self.assertIn("id", row)
        view = obs.show_trace_view(tid)
        self.assertIn("empire run", view)
        self.assertIn("call tool x", view)
        self.assertIn("gpt call", view)

    def test_show_trace_with_event_score(self):
        obs = lf.Observe()
        tid = obs.trace("rich run")
        obs.store.add_event(tid, "milestone", "empire lvl up")
        obs.store.add_score("quality", 5, trace_id=tid)
        view = obs.show_trace_view(tid)
        self.assertIn("milestone", view)
        self.assertIn("quality = 5", view)

    def test_check_view(self):
        out = lf.check_view()
        self.assertIn("LANGFUSE OBS LAYER", out)
        self.assertIn("local-only", out)

    def test_cost_view(self):
        self.assertIn("COST REPORT", lf.cost_view())

    def test_latest_trace_view(self):
        obs = lf.Observe()
        obs.trace("recent run")
        self.assertIn("recent run", lf.latest_trace_view())


class ToolTests(LfCase):
    def test_check_op(self):
        self.assertIn("LANGFUSE OBS LAYER", lf.tool_langfuse(op="check"))

    def test_stats_json(self):
        data = json.loads(lf.tool_langfuse(op="stats"))
        self.assertIn("traces", data)

    def test_trace_and_latest(self):
        out = lf.tool_langfuse(op="trace", name="tool run")
        self.assertIn("✅ trace", out)
        self.assertIn("tool run", lf.tool_langfuse(op="latest"))

    def test_end_trace_op(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅", lf.tool_langfuse(op="end_trace", trace_id=tid,
                                            text="done", duration=50))

    def test_span_op(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅ span", lf.tool_langfuse(op="span", trace_id=tid,
                                                 name="step", duration=12))

    def test_gen_op(self):
        tid = lf.Store().create_trace("r")
        out = lf.tool_langfuse(op="gen", trace_id=tid, name="g",
                               model="gpt-4o", text="hi", output="yo")
        self.assertIn("✅ generation", out)
        self.assertIn("cost", out)

    def test_event_op(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅ event", lf.tool_langfuse(op="event", trace_id=tid,
                                                  name="hit"))
        self.assertIn("hit", lf.tool_langfuse(op="show", trace_id=tid))

    def test_score_op_and_show(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅ score", lf.tool_langfuse(op="score", trace_id=tid,
                                                  name="quality", value=4))
        self.assertIn("quality = 4", lf.tool_langfuse(op="show",
                                                      trace_id=tid))

    def test_show_missing_template(self):
        out = lf.tool_langfuse(op="show", trace_id="ghost")
        self.assertIn("not_found", out)

    def test_traces_op_empty(self):
        self.assertIn("khaali", lf.tool_langfuse(op="traces"))

    def test_prompt_flow(self):
        self.assertIn("v1", lf.tool_langfuse(op="prompt_add", name="hi",
                                             text="Salam {{name}}?"))
        self.assertIn("PROMPTS", lf.tool_langfuse(op="prompt_list"))
        self.assertIn("Salam {{name}}?", lf.tool_langfuse(
            op="prompt_get", name="hi"))
        self.assertIn("✅", lf.tool_langfuse(op="prompt_label", name="hi",
                                            version=1, label="production"))
        self.assertIn("Salam Hassan?", lf.tool_langfuse(
            op="render", name="hi", text="name=Hassan"))
        out = lf.tool_langfuse(op="render", name="hi")
        self.assertIn("missing_vars", out)

    def test_prompt_list_empty(self):
        self.assertIn("khaali", lf.tool_langfuse(op="prompt_list"))

    def test_prompt_get_missing(self):
        self.assertIn("prompt_missing", lf.tool_langfuse(op="prompt_get",
                                                         name="ghost"))

    def test_dataset_flow(self):
        self.assertIn("✅ item", lf.tool_langfuse(
            op="ds_add", dataset="crm", text="salam hai in",
            output="salam hai out"))
        self.assertIn("crm", lf.tool_langfuse(op="ds_list"))
        items_out = lf.tool_langfuse(op="ds_items", dataset="crm")
        self.assertIn("salam", items_out)
        self.assertIn("expected=salam hai out", items_out)
        results = json.dumps([{"got": "salam hai out"}])
        self.assertIn("accuracy", lf.tool_langfuse(op="run", dataset="crm",
                                                   text=results))

    def test_dataset_empty(self):
        self.assertIn("khaali", lf.tool_langfuse(op="ds_list"))

    def test_clean_dry_run_and_confirm(self):
        st = lf.Store()
        st.create_trace("t")
        self.assertIn("DRY-RUN", lf.tool_langfuse(op="clean"))
        out = lf.tool_langfuse(op="clean", confirm="yes")
        self.assertIn("✅", out)

    def test_unknown_op(self):
        self.assertIn("langfuse ops", lf.tool_langfuse(op="zzz"))

    def test_never_raises(self):
        for op in ("span", "gen", "event", "score", "show", "run"):
            out = lf.tool_langfuse(op=op)
            self.assertIn("❌", out)

    def test_score_missing_args(self):
        self.assertIn("anchor_missing", lf.tool_langfuse(op="score",
                                                         name="q"))

    def test_audit_rows(self):
        lf.tool_langfuse(op="trace", name="audit check")
        rows = Path(os.environ["OKTIMAS_LANGFUSE_AUDIT_LOG"]).read_text(
            encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(json.loads(rows[-1])["tool"], "langfuse")


class DispatcherTests(LfCase):
    def test_non_prefix_returns_none(self):
        self.assertIsNone(lf.handle_langfuse_command("cv info x.png"))
        self.assertIsNone(lf.handle_langfuse_command("media check"))

    def test_check_route(self):
        self.assertIn("LANGFUSE OBS LAYER",
                      lf.handle_langfuse_command("langfuse"))

    def test_obs_alias(self):
        self.assertIn("LANGFUSE OBS LAYER",
                      lf.handle_langfuse_command("obs check"))

    def test_trace_route(self):
        out = lf.handle_langfuse_command("langfuse trace agent run s1")
        self.assertIn("✅ trace", out)

    def test_span_route(self):
        tid = lf.Store().create_trace("r")
        out = lf.handle_langfuse_command(
            "langfuse span %s tool_call 50 input_text out_text" % tid)
        self.assertIn("✅ span", out)

    def test_span_route_bad_duration(self):
        tid = lf.Store().create_trace("r")
        out = lf.handle_langfuse_command(
            "langfuse span %s tool_call abc in out" % tid)
        self.assertIn("numeric", out)

    def test_span_route_missing_args(self):
        self.assertIn("langfuse span", lf.handle_langfuse_command(
            "langfuse span"))

    def test_gen_route(self):
        tid = lf.Store().create_trace("r")
        out = lf.handle_langfuse_command(
            "langfuse gen %s gpt_call gpt-4o hello prompt" % tid)
        self.assertIn("✅ generation", out)

    def test_gen_route_missing_args(self):
        self.assertIn("langfuse gen", lf.handle_langfuse_command(
            "langfuse gen x"))

    def test_event_route(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅ event", lf.handle_langfuse_command(
            "langfuse event %s cache_hit payload detail" % tid))

    def test_score_route(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("✅ score", lf.handle_langfuse_command(
            "langfuse score %s quality 4.5" % tid))

    def test_score_route_bad_value(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("numeric", lf.handle_langfuse_command(
            "langfuse score %s quality abc" % tid))

    def test_show_route(self):
        tid = lf.Store().create_trace("r")
        self.assertIn("TRACE", lf.handle_langfuse_command(
            "langfuse show %s" % tid))

    def test_traces_route(self):
        self.assertIn("khaali", lf.handle_langfuse_command("langfuse traces"))

    def test_version_route(self):
        self.assertIn("v1.0.0", lf.handle_langfuse_command(
            "langfuse version"))

    def test_prompt_routes(self):
        self.assertIn("khaali", lf.handle_langfuse_command(
            "langfuse prompt list"))
        self.assertIn("v1", lf.handle_langfuse_command(
            "langfuse prompt add greet Salam {{name}}"))
        self.assertIn("Salam {{name}}", lf.handle_langfuse_command(
            "langfuse prompt get greet"))
        self.assertIn("✅", lf.handle_langfuse_command(
            "langfuse prompt label greet 1 production"))
        self.assertIn("Hassan", lf.handle_langfuse_command(
            "langfuse prompt render greet name=Hassan"))

    def test_prompt_bad_route(self):
        self.assertIn("prompt list", lf.handle_langfuse_command(
            "langfuse prompt bogus"))

    def test_dataset_routes(self):
        self.assertIn("khaali", lf.handle_langfuse_command(
            "langfuse dataset list"))
        self.assertIn("✅ item", lf.handle_langfuse_command(
            "langfuse dataset add crm salam in"))
        items_out = lf.handle_langfuse_command(
            "langfuse dataset items crm")
        self.assertIn("salam", items_out)
        self.assertIn("expected=in", items_out)
        self.assertIn("accuracy", lf.handle_langfuse_command(
            'langfuse dataset run crm [{"got":"x"}]'))

    def test_dataset_bad_route(self):
        self.assertIn("dataset list", lf.handle_langfuse_command(
            "langfuse dataset bogus"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", lf.handle_langfuse_command(
            "langfuse clean"))

    def test_unknown_sub(self):
        self.assertIn("langfuse ops", lf.handle_langfuse_command(
            "langfuse bogus"))


if __name__ == "__main__":
    unittest.main()
