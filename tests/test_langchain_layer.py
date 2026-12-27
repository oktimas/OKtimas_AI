"""LangChain-style layer tests — chains, tools, agents, memory, RAG-lite.

Offline + deterministic: koi network, koi LLM key, sab tmp-secret store mein.
"""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langchain_layer as lc

ASK = "brain.universal_llm.universal_llm.ask"


def _echo(prompt):
    """Deterministic stand-in for a live LLM (offline, no keys)."""
    return f"echo:{prompt}"


class LangChainCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_LC_STATE",
        )}
        self.addCleanup(lc._save, lc._load())

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _reset(self):
        lc._save({"templates": {}, "chains": {}, "seqs": {},
                  "tools": {}, "memory": [], "docs": []})


class TemplateTests(LangChainCase):
    def test_create_and_list(self):
        self._reset()
        out = lc.template_create("greet", "Hello {name}")
        self.assertIn("saved", out)
        out = lc.template_list()
        self.assertIn("greet", out)

    def test_render(self):
        self._reset()
        lc.template_create("t", "a={a} b={b}")
        out = lc.template_render("t", a="1", b="2")
        self.assertIn("1", out) and self.assertIn("2", out)

    def test_render_missing_var(self):
        self._reset()
        lc.template_create("t", "a={a}")
        out = lc.template_render("t", b="2")
        self.assertIn("Missing var", out)

    def test_render_inline(self):
        out = lc.template_render("hi {w}", w="dost")
        self.assertIn("dost", out)


class ChainTests(LangChainCase):
    def test_create_and_run(self):
        self._reset()
        lc.template_create("t", "count {n}")
        lc.chain_create("c1", "t")
        # Deterministic fake LLM: the real provider pool may be down/out of
        # credits, and a unit test must never depend on that.
        with mock.patch(ASK, return_value="3"):
            out = lc.chain_run("c1", n="3")
        self.assertIn("3", out)

    def test_run_reports_empty_llm_answer_honestly(self):
        self._reset()
        lc.template_create("t", "count {n}")
        lc.chain_create("c1", "t")
        with mock.patch(ASK, return_value=None):
            out = lc.chain_run("c1", n="3")
        self.assertIn("khali jawab", out)

    def test_run_unknown_chain(self):
        self._reset()
        out = lc.chain_run("ghost")
        self.assertIn("nahi mila", out)


class SeqTests(LangChainCase):
    def test_create_and_run(self):
        self._reset()
        lc.template_create("t1", "in={input}")
        lc.chain_create("c1", "t1")
        lc.chain_create("c2", "in={input}")
        lc.seq_create("s1", ["c1", "c2"])
        with mock.patch(ASK, side_effect=_echo):
            out = lc.seq_run("s1", initial="x")
        self.assertIn("x", out)


class ToolTests(LangChainCase):
    def test_add_and_list(self):
        self._reset()
        out = lc.tool_add("fetch", "Get a page", "url")
        self.assertIn("registered", out)
        out = lc.tool_list()
        self.assertIn("fetch", out)

    def test_remove(self):
        self._reset()
        lc.tool_add("x", "desc")
        out = lc.tool_remove("x")
        self.assertIn("removed", out)


class ReactTests(LangChainCase):
    def test_react_with_tools(self):
        self._reset()
        lc.tool_add("f", "fetch a page", "url")
        # Deterministic fake LLM: a unit test must never hit a real provider.
        with mock.patch(ASK, side_effect=_echo):
            out = lc.react("use f to fetch a page")
        self.assertIn("ReAct", out)


class MemoryTests(LangChainCase):
    def test_add_and_show(self):
        self._reset()
        out = lc.memory_add("user", "hello")
        self.assertIn("+1", out)
        out = lc.memory_show(5)
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        lc.memory_add("user", "a")
        out = lc.memory_clear()
        self.assertIn("Cleared", out)


class ParseTests(LangChainCase):
    def test_json(self):
        self._reset()
        out = lc.parse("json", '{"a":1,"b":"x"}')
        self.assertIn("parsed", out)

    def test_list(self):
        self._reset()
        out = lc.parse("list", "a,b,c")
        self.assertIn("LIST", out)

    def test_text(self):
        self._reset()
        out = lc.parse("text", "```warn\nhi\n```")
        self.assertIn("hi", out)


class DocTests(LangChainCase):
    def test_add_and_retrieve(self):
        self._reset()
        lc.docs_add("the cake is a lie")
        out = lc.retrieve("cake")
        self.assertIn("lie", out)

    def test_retrieve_no_docs(self):
        self._reset()
        out = lc.retrieve("zzz")
        self.assertIn("koi relevant", out)
