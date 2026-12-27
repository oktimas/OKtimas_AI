"""LangChain LCEL tests — MIT native extension (repo #14).

Gap-check verified: extends existing langchain_layer with the Runnable
protocol, | composition, invoke/batch/stream, parallel/passthrough/parsers.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langchain_lcel as L


class LCELTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_LCEL_STATE": self.state,
            "OKTIMAS_LCEL_AUDIT": self.audit,
            "OKTIMAS_LC_STATE": str(Path(self.tmp.name) / "lc.json"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_check_and_stats(self):
        self.assertIn("LANGCHAIN LCEL", L.check_view())
        g = L.stats()
        self.assertEqual(g["pipelines"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("langchain-ai/langchain", g["source"])

    def test_runnable_lambda_invoke_batch(self):
        r = L.RunnableLambda(str.upper, "upper")
        self.assertEqual(r.invoke("hello"), "HELLO")
        self.assertEqual(r.batch(["a", "bc"]), ["A", "BC"])

    def test_runnable_stream(self):
        r = L.RunnableLambda(str.upper, "upper")
        chunks = list(r.stream("hi there"))
        self.assertEqual("".join(chunks), "HI THERE")
        self.assertGreaterEqual(len(chunks), 1)

    def test_pipe_operator(self):
        p = (L.RunnableLambda(str.upper, "upper")
             | L.RunnableLambda(lambda s: s + "!", "bang")
             | L.StrOutputParser())
        self.assertEqual(p.invoke("ok"), "OK!")
        self.assertIn(" | ", p.name)

    def test_runnable_sequence_stream(self):
        p = L.RunnableSequence([L.RunnableLambda(str.upper, "upper"),
                                L.StrOutputParser()])
        self.assertEqual("".join(p.stream("ab cd")), "AB CD")

    def test_passthrough(self):
        self.assertEqual(L.RunnablePassthrough().invoke({"a": 1}), {"a": 1})
        self.assertEqual(L.RunnablePassthrough(lambda x: x + 1).invoke(2), 3)

    def test_parallel(self):
        p = L.RunnableParallel({
            "upper": L.RunnableLambda(str.upper),
            "length": L.RunnableLambda(len)})
        self.assertEqual(p.invoke("abc"), {"upper": "ABC", "length": 3})

    def test_assign(self):
        loud = L.RunnableLambda(
            lambda x: str(x.get("text", x) if isinstance(x, dict) else x).upper())
        p = L.RunnableAssign({"loud": loud})
        self.assertEqual(p.invoke({"text": "hi"}),
                         {"text": "hi", "loud": "HI"})
        self.assertEqual(p.invoke("hi"), {"input": "hi", "loud": "HI"})

    def test_output_parsers(self):
        self.assertEqual(L.StrOutputParser().invoke(42), "42")
        self.assertEqual(L.JsonOutputParser().invoke('Result: {"b": 2}'), {"b": 2})
        self.assertEqual(L.ListOutputParser().invoke("a, b,c"), ["a", "b", "c"])
        self.assertEqual(L.ListOutputParser().invoke(["x"]), ["x"])

    def test_callbacks(self):
        cb = L.CallbackManager(False)
        r = L.RunnableLambda(str.upper, "upper").with_config(callbacks=cb)
        self.assertEqual(r.invoke("x"), "X")
        events = [e["event"] for e in cb.events]
        self.assertIn("on_chain_start", events)
        self.assertIn("on_chain_end", events)

    def test_callback_error(self):
        cb = L.CallbackManager(False)
        def boom(_):
            raise ValueError("boom")
        with self.assertRaises(ValueError):
            L.RunnableLambda(boom, "boom")._process("x", {"callbacks": cb})
        self.assertTrue(any(e["event"] == "on_chain_error" for e in cb.events))

    def test_build_from_spec(self):
        p = L.build_from_spec([
            {"type": "lambda", "op": "prefix"},
            {"type": "lambda", "op": "upper"},
            {"type": "parser", "kind": "str"},
        ])
        self.assertEqual(p.invoke("ok"), ">> OK")
        with self.assertRaises(ValueError):
            L.build_from_spec([{"type": "bogus"}])

    def test_build_parallel_spec(self):
        p = L.build_from_spec({"type": "parallel", "steps": {
            "up": {"type": "lambda", "op": "upper"},
            "len": {"type": "lambda", "op": "length"},
        }})
        self.assertEqual(p.invoke("abc"), {"up": "ABC", "len": "3"})

    def test_register_and_run(self):
        spec = [{"type": "lambda", "op": "prefix"},
                {"type": "lambda", "op": "upper"}]
        r = L.register_pipeline("pipe1", spec)
        self.assertTrue(r["ok"])
        out = L.run_pipeline("pipe1", "hello")
        self.assertTrue(out["ok"])
        self.assertEqual(out["result"], ">> HELLO")
        self.assertFalse(L.run_pipeline("missing", "x")["ok"])

    def test_register_validation(self):
        self.assertFalse(L.register_pipeline("", [])["ok"])
        self.assertFalse(L.register_pipeline("bad", [{"type": "bogus"}])["ok"])

    def test_reuse_existing_template(self):
        from brain import langchain_layer as lc
        lc.template_create("greet", "Hello {input}!")
        p = L.from_template("greet")
        self.assertEqual(p.invoke("Hassan"), "Hello Hassan!")

    def test_tool_bridge_ops(self):
        self.assertIn("LANGCHAIN LCEL", L.tool_lcel("check"))
        self.assertIn("upper", L.tool_lcel("ops"))
        self.assertIn('"ok": true', L.tool_lcel(
            "register", name="t1", payload='[{"type":"lambda","op":"upper"}]'))
        self.assertIn("HELLO", L.tool_lcel("run", name="t1", text="hello"))
        self.assertIn("AGE", L.tool_lcel("demo", text="age"))
        self.assertIn("HI", L.tool_lcel("stream", text="hi"))
        self.assertTrue(L.tool_lcel("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "ops", "pipelines", "register",
                   "run", "demo", "stream", "audit"):
            with self.subTest(op=op):
                out = L.tool_lcel(op, name="missing", text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(L.handle_lcel_command("lc tools"))
        self.assertIn("LANGCHAIN LCEL", L.handle_lcel_command("lcel"))
        self.assertIn('"ok": true', L.handle_lcel_command(
            'lcel register p1 [{"type":"lambda","op":"upper"}]'))
        self.assertIn("HI", L.handle_lcel_command("lcel run p1 hi"))

    def test_audit_written(self):
        L.register_pipeline("audited", [{"type": "lambda", "op": "echo"}])
        rows = L.audit_path().read_text(encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertIn("lcel", rows[-1])


if __name__ == "__main__":
    unittest.main()
