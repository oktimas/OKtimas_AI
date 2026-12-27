"""Memory Hub tests — facade + RRF fusion (offline: fake backends, temp state).

Real 17-backend live check alag smoke se verify hua (16/16 OK) — ye unit
tests fusion/normalizer/consent/forget logic cover karte hain, real stores
ko nahi chhootay.
"""
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_hub as mh


class HubEnv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._patches = [
            patch.dict(os.environ, {
                "OKTIMAS_MEMORY_HUB_STATE": os.path.join(self.tmp.name, "s.json"),
                "OKTIMAS_MEMORY_HUB_AUDIT": os.path.join(self.tmp.name, "a.jsonl"),
                "OKTIMAS_MEMORY_HUB_ON": "",
                "OKTIMAS_MEMORY_HUB_OFF": "mem0,memos,supermemory,langmem,"
                "agent-memory,amem,memory-agent,memary,memory-integration,"
                "graphiti,mcp-memory,cognee,master,letta,conversation,core",
            }),
        ]
        for p in self._patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(mh.reset_instances)

    def _add_fake(self, name, hits=None, fail=False, deletable=True):
        class Fake:
            def __init__(self):
                self.deleted = []

        fake = Fake()
        state = {"hits": hits or [], "fail": fail}

        def read(inst, query, k):
            if state["fail"]:
                raise RuntimeError("fake backend down")
            return [dict(h) for h in state["hits"]]

        def stats(inst):
            if state["fail"]:
                raise RuntimeError("stats down")
            return {"total": len(state["hits"])}

        def dele(inst, mid):
            inst.deleted.append(mid)
            return True

        def write(inst, text, tags):
            return {"ok": True, "id": "w1"}

        mh.BACKENDS[name] = {"prio": 9, "init": lambda: fake, "read": read,
                             "stats": stats, "delete": dele, "write": write}
        self.addCleanup(lambda: mh.BACKENDS.pop(name, None))
        return fake, state


class NormalizeTests(HubEnv):
    def test_shapes(self):
        rows = mh.normalize_hits([{"content": "a"}, {"text": "b", "score": 0.5}])
        self.assertEqual([r["text"] for r in rows], ["a", "b"])
        rows = mh.normalize_hits({"results": [{"memory": "c"}]})
        self.assertEqual(rows[0]["text"], "c")
        rows = mh.normalize_hits("plain line answer")
        self.assertEqual(rows[0]["text"], "plain line answer")
        self.assertEqual(mh.normalize_hits(None), [])
        self.assertEqual(mh.normalize_hits([]), [])
        rows = mh.normalize_hits({"hits": [{"content": "x", "id": 7,
                                            "score": 0.8, "ts": "t1"}]})
        self.assertEqual(rows[0]["id"], "7")
        self.assertEqual(rows[0]["score"], 0.8)
        self.assertEqual(rows[0]["ts"], "t1")

    def test_dict_payload_and_object(self):
        class Obj:
            content = "obj text"

        rows = mh.normalize_hits([Obj()])
        self.assertEqual(rows[0]["text"], "obj text")
        rows = mh.normalize_hits({"memories": ["s1", "s2"]})
        self.assertEqual([r["text"] for r in rows], ["s1", "s2"])


class RecallTests(HubEnv):
    def test_rrf_fusion_prefers_multi_backend(self):
        self._add_fake("fb1", hits=[{"content": "shared hit", "id": "1"},
                                    {"content": "only fb1", "id": "2"}])
        self._add_fake("fb2", hits=[{"content": "shared hit", "id": "9"},
                                    {"content": "only fb2", "id": "3"}])
        r = mh.recall("shared", k=5, backends=["fb1", "fb2"])
        self.assertEqual(len(r["hits"]), 3)
        self.assertEqual(r["hits"][0]["text"], "shared hit")
        self.assertEqual(sorted(r["hits"][0]["backends"]), ["fb1", "fb2"])
        self.assertGreater(r["hits"][0]["score"], r["hits"][1]["score"])

    def test_error_backend_recorded_not_fatal(self):
        self._add_fake("fb_ok", hits=[{"content": "good memory here"}])
        self._add_fake("fb_bad", fail=True)
        r = mh.recall("good memory", k=5, backends=["fb_ok", "fb_bad"])
        self.assertEqual(r["ok"], ["fb_ok"])
        self.assertEqual(len(r["errors"]), 1)
        self.assertEqual(r["errors"][0]["backend"], "fb_bad")
        self.assertTrue(r["hits"])

    def test_empty_query(self):
        r = mh.recall("   ", k=3)
        self.assertEqual(r["hits"], [])
        self.assertTrue(r.get("note"))

    def test_unknown_backend_ignored(self):
        r = mh.recall("q", k=3, backends=["nope", "fb_ok"])
        self.assertEqual(r["ok"], [])


class WriteTests(HubEnv):
    def setUp(self):
        super().setUp()
        p = patch.dict(os.environ, {"OKTIMAS_MEMORY_HUB_ON": "core",
                                    "OKTIMAS_MEMORY_HUB_OFF": ""})
        p.start()
        self.addCleanup(p.stop)

    def test_write_consent_gate(self):
        with patch("brain.memory_engine.memory_capture_allowed",
                   return_value=False):
            r = mh.write("koi private baat")
            self.assertFalse(r["ok"])
            self.assertTrue(r["consent_blocked"])

    def test_write_empty(self):
        self.assertFalse(mh.write("  ")["ok"])

    def test_write_fake_core(self):
        fake, state = self._add_fake("core")
        mh.BACKENDS["core"]["write"] = lambda inst, text, tags: {
            "ok": True, "id": "core-1"}
        r = mh.write("nayi yaad", tags="a,b")
        self.assertTrue(r["ok"])
        self.assertEqual(r["id"], "core-1")

    def test_mirror_invalid_rejected(self):
        fake, state = self._add_fake("core")
        mh.BACKENDS["core"]["write"] = lambda inst, text, tags: {
            "ok": True, "id": "c1"}
        r = mh.write("x yaad", mirror="bogus-backend")
        self.assertTrue(r["ok"])
        self.assertFalse(r["mirrors"][0]["ok"])


class ForgetTests(HubEnv):
    def setUp(self):
        super().setUp()
        p = patch.dict(os.environ, {"OKTIMAS_MEMORY_HUB_ON": "core",
                                    "OKTIMAS_MEMORY_HUB_OFF": ""})
        p.start()
        self.addCleanup(p.stop)

    def test_dry_run_then_confirm(self):
        fake, state = self._add_fake(
            "core", hits=[{"content": "target yaad yahan", "id": "77"}])
        found = mh.forget_find("target yaad")
        self.assertEqual(found["candidates"][0]["id"], "77")
        r = mh.forget_delete("core", "77")
        self.assertFalse(r["ok"])
        self.assertTrue(r["needs_confirm"])
        self.assertEqual(fake.deleted, [])
        r2 = mh.forget_delete("core", "77", confirm="yes")
        self.assertTrue(r2["ok"])
        self.assertEqual(fake.deleted, ["77"])

    def test_delete_invalid(self):
        fake, state = self._add_fake("core")

        def dele(inst, mid):
            if mid != "77":
                raise KeyError("no such id")
            inst.deleted.append(mid)
            return True

        mh.BACKENDS["core"]["delete"] = dele
        self.assertFalse(
            mh.forget_delete("core", "1", confirm="haan")["ok"])
        self.assertFalse(mh.forget_delete("bogus", "1", confirm="yes")["ok"])


class StatusToolTests(HubEnv):
    def test_status_counts_errors(self):
        self._add_fake("fb_ok", hits=[])
        self._add_fake("fb_bad", fail=True)
        s = mh.status()
        self.assertEqual((s["ok"], s["total"]), (1, 2))
        bad = [b for b in s["backends"] if not b.get("ok")][0]
        self.assertIn("RuntimeError", bad["error"])

    def test_tool_never_raises(self):
        self._add_fake("core")
        mh.BACKENDS["core"]["write"] = lambda i, t, g: {"ok": True, "id": "x"}
        for op, kw in [("check", {}), ("stats", {}), ("recall", {"query": "x"}),
                       ("recall_json", {"query": "x"}), ("write", {"text": "y"}),
                       ("find", {"query": "y"}), ("delete", {"backend": "core",
                                                             "mid": "1"}),
                       ("bogus", {})]:
            out = mh.tool_memory_hub(op=op, **kw)
            self.assertIsInstance(out, str, op)

    def test_command_dispatcher(self):
        self.assertIn("MEMORY HUB", mh.handle_memory_hub_command("memoryhub"))
        out = mh.handle_memory_hub_command("memoryhub yaad kuch bhi")
        self.assertTrue(out.startswith("🧠"))


if __name__ == "__main__":
    unittest.main()
