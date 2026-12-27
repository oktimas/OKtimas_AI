"""Casbin-style ACL layer tests."""
import os
import sys
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import casbin_layer as cas


class CasbinCase(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.dirname(os.path.abspath(__file__))
        self.addCleanup(lambda: os.remove(cas._load_filename()) if hasattr(cas, '_load_filename') else None)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(cas._save, cas._load)

    def _restore(self):
        pass

    def _reset(self):
        cas._save({"models": {}, "policies": {}, "decisions": [], "memory": []})


class ModelTests(CasbinCase):
    def test_add_and_list(self):
        self._reset()
        out = cas.model_add("rbac", "m, r, a")
        self.assertIn("registered", out)
        out = cas.model_list()
        self.assertIn("rbac", out)

    def test_remove(self):
        self._reset()
        cas.model_add("abac", "m, r, a")
        out = cas.model_remove("abac")
        self.assertIn("removed", out)


class PolicyTests(CasbinCase):
    def test_add_and_list(self):
        self._reset()
        out = cas.policy_add("p", "alice, data1, read")
        self.assertIn("registered", out)
        out = cas.policy_list()
        self.assertIn("p", out)

    def test_remove(self):
        self._reset()
        cas.policy_add("x", "bob, data2, write")
        out = cas.policy_remove("x")
        self.assertIn("removed", out)


class EnforceTests(CasbinCase):
    def test_enforce_allow(self):
        self._reset()
        cas.model_add("m", "m, r, a")
        cas.policy_add("p", "alice, data1, read")
        out = cas.enforce("alice", "data1", "read")
        self.assertIn("✅ ALLOWED", out)

    def test_enforce_deny(self):
        self._reset()
        cas.model_add("m", "m, r, a")
        cas.policy_add("p", "bob, data2, write")
        out = cas.enforce("alice", "data1", "read")
        self.assertIn("❌ DENIED", out)


if __name__ == "__main__":
    unittest.main()