"""Semantic Kernel layer tests — functions, chat, plan, memory."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import sk_layer as sk


class SKCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(sk._save, sk._load())

    def _restore(self):
        pass

    def _reset(self):
        sk._save({"functions": {}, "plans": {}, "memory": []})


class FunctionTests(SKCase):
    def test_add_and_list(self):
        self._reset()
        out = sk.function_add("greet", "Say hello", "return 'hello'")
        self.assertIn("registered", out)
        out = sk.function_list()
        self.assertIn("greet", out)

    def test_remove(self):
        self._reset()
        sk.function_add("x", "d", "c")
        out = sk.function_remove("x")
        self.assertIn("removed", out)


class ChatTests(SKCase):
    def test_chat_default(self):
        self._reset()
        out = sk.chat("hi")
        self.assertIn("hi", out)

    def test_chat_unknown_function(self):
        self._reset()
        out = sk.chat("hello", function="ghost")
        self.assertIn("nahi mila", out)


class PlanTests(SKCase):
    def test_plan(self):
        self._reset()
        out = sk.plan("make a list")
        self.assertIn("PLAN", out)
        self.assertIn("steps", out)

    def test_plan_run(self):
        self._reset()
        pid = sk.plan("test")
        parts = pid.split()
        if parts:
            out = sk.plan_run(parts[0])
            self.assertIn("PLAN", out)


class MemoryTests(SKCase):
    def test_add_and_show(self):
        self._reset()
        out = sk.memory_add("user", "hello")
        self.assertIn("+1", out)
        out = sk.memory_show(5)
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        sk.memory_add("user", "a")
        out = sk.memory_clear()
        self.assertIn("Cleared", out)
