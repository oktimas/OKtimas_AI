# -*- coding: utf-8 -*-
"""Tests for brain.livekit_infra — repo #5 (livekit/livekit Apache-2.0 port)."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="lk_infra_test_")
os.environ["OKTIMAS_LIVEKIT_DIR"] = _TMP
os.environ["OKTIMAS_LIVEKIT_TOKEN_SECRET"] = "test-secret-at-least-16-chars"

from brain import livekit_infra as lk  # noqa: E402


class LiveKitInfraTests(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        lk.clean("CLEAN ALL")
        self.room = "demo-room"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    # -- check/version -------------------------------------------------
    def test_check(self):
        r = lk.tool_livekit_infra("check")
        self.assertTrue(r["ok"])
        self.assertEqual(r["license"], "Apache-2.0")
        self.assertEqual(r["upstream"], "livekit/livekit")

    def test_layers_ladder(self):
        r = lk.tool_livekit_infra("version")
        self.assertEqual(r["layers"]["q"], 150)
        self.assertEqual(r["layers"]["f"], 1800)

    # -- rooms ---------------------------------------------------------
    def test_room_create(self):
        r = lk.room_create(self.room)
        self.assertTrue(r["ok"] and r["created"])

    def test_room_create_dup(self):
        lk.room_create(self.room)
        r = lk.room_create(self.room)
        self.assertTrue(r["ok"] and not r["created"])

    def test_room_create_bad_name(self):
        r = lk.tool_livekit_infra("room_create", name="../evil")
        self.assertFalse(r["ok"])

    def test_room_create_bad_max(self):
        r = lk.tool_livekit_infra("room_create", name="r2", max_participants=0)
        self.assertFalse(r["ok"])

    def test_room_list(self):
        lk.room_create(self.room)
        r = lk.room_list()
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["rooms"][0]["name"], self.room)

    def test_room_show(self):
        lk.room_create(self.room)
        r = lk.room_show(self.room)
        self.assertEqual(r["room"]["participants"], [])

    def test_room_show_missing(self):
        r = lk.tool_livekit_infra("room_show", name="missing")
        self.assertFalse(r["ok"])

    def test_room_delete_needs_confirm(self):
        lk.room_create(self.room)
        r = lk.room_delete(self.room)
        self.assertFalse(r["ok"])
        self.assertIn("confirm", r["error"])

    def test_room_delete_ok(self):
        lk.room_create(self.room)
        r = lk.room_delete(self.room, "DELETE " + self.room)
        self.assertTrue(r["ok"] and r["deleted"])
        self.assertEqual(lk.room_list()["count"], 0)

    # -- participants --------------------------------------------------
    def _join(self, identity="alice", **kw):
        lk.room_create(self.room)
        return lk.participant_join(self.room, identity, **kw)

    def test_participant_join(self):
        r = self._join()
        self.assertTrue(r["ok"] and r["joined"])

    def test_participant_join_dup(self):
        self._join()
        r = lk.participant_join(self.room, "alice")
        self.assertTrue(r["ok"] and not r["joined"])

    def test_participant_join_full(self):
        lk.room_create(self.room, max_participants=1)
        self.assertTrue(lk.participant_join(self.room, "a")["ok"])
        r = lk.tool_livekit_infra("participant_join", room=self.room,
                                  identity="b")
        self.assertFalse(r["ok"])

    def test_participant_bad_identity(self):
        lk.room_create(self.room)
        r = lk.tool_livekit_infra("participant_join", room=self.room,
                                  identity="../bad")
        self.assertFalse(r["ok"])

    def test_participant_list(self):
        self._join("alice")
        self._join("bob")
        r = lk.participant_list(self.room)
        self.assertEqual(r["count"], 2)
        self.assertEqual([x["identity"] for x in r["participants"]],
                         ["alice", "bob"])

    def test_participant_leave(self):
        self._join()
        r = lk.participant_leave(self.room, "alice")
        self.assertTrue(r["ok"] and r["left"])

    def test_participant_leave_missing(self):
        self._join()
        r = lk.participant_leave(self.room, "ghost")
        self.assertTrue(r["ok"] and not r["left"])

    # -- tracks --------------------------------------------------------
    def _publish(self, identity="alice", **kw):
        self._join(identity)
        return lk.track_publish(self.room, identity, **kw)

    def test_track_publish(self):
        r = self._publish()
        self.assertTrue(r["ok"])
        self.assertEqual(r["layers"], ["q", "h", "m", "f"])

    def test_track_publish_subset_layers(self):
        r = self._publish(layers="h,f")
        self.assertEqual(r["layers"], ["h", "f"])

    def test_track_publish_bad_kind(self):
        self._join()
        r = lk.tool_livekit_infra("track_publish", room=self.room,
                                  identity="alice", kind="evil")
        self.assertFalse(r["ok"])

    def test_track_publish_bad_layer(self):
        self._join()
        r = lk.tool_livekit_infra("track_publish", room=self.room,
                                  identity="alice", layers="x")
        self.assertFalse(r["ok"])

    def test_track_publish_no_grant(self):
        self._join("alice", can_publish=False)
        r = lk.tool_livekit_infra("track_publish", room=self.room,
                                  identity="alice")
        self.assertFalse(r["ok"])

    def test_track_list(self):
        self._publish()
        r = lk.track_list(self.room)
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["tracks"][0]["owner"], "alice")

    def test_track_mute(self):
        tid = self._publish()["track_id"]
        r = lk.track_mute(self.room, tid, True)
        self.assertTrue(r["ok"] and r["muted"])
        self.assertTrue(lk.track_list(self.room)["tracks"][0]["muted"])

    def test_track_unpublish(self):
        tid = self._publish()["track_id"]
        r = lk.track_unpublish(self.room, tid)
        self.assertTrue(r["ok"] and r["unpublished"])
        self.assertEqual(lk.track_list(self.room)["count"], 0)

    def test_track_unpublish_missing(self):
        self._publish()
        r = lk.track_unpublish(self.room, "none")
        self.assertTrue(r["ok"] and not r["unpublished"])

    # -- subscriptions + fanout ---------------------------------------
    def test_subscribe(self):
        tid = self._publish()["track_id"]
        self._join("bob")
        r = lk.subscribe(self.room, "bob", tid)
        self.assertTrue(r["ok"] and r["subscribed"])

    def test_subscribe_dup(self):
        tid = self._publish()["track_id"]
        self._join("bob")
        lk.subscribe(self.room, "bob", tid)
        r = lk.subscribe(self.room, "bob", tid)
        self.assertTrue(r["ok"] and not r["subscribed"])

    def test_subscribe_no_grant(self):
        tid = self._publish()["track_id"]
        self._join("bob", can_subscribe=False)
        r = lk.tool_livekit_infra("subscribe", room=self.room,
                                  identity="bob", track_id=tid)
        self.assertFalse(r["ok"])

    def test_unsubscribe(self):
        tid = self._publish()["track_id"]
        self._join("bob")
        lk.subscribe(self.room, "bob", tid)
        r = lk.unsubscribe(self.room, "bob", tid)
        self.assertTrue(r["ok"] and r["unsubscribed"])

    def test_unsubscribe_missing(self):
        tid = self._publish()["track_id"]
        r = lk.unsubscribe(self.room, "ghost", tid)
        self.assertTrue(r["ok"] and not r["unsubscribed"])

    def test_fanout_layer_selection(self):
        tid = self._publish()["track_id"]
        self._join("bob")
        lk.subscribe(self.room, "bob", tid)
        low = lk.fanout(self.room, tid, 500)
        high = lk.fanout(self.room, tid, 5000)
        self.assertEqual(low["layer"], "h")
        self.assertEqual(high["layer"], "f")
        self.assertEqual(low["target_count"], 1)
        self.assertEqual(low["targets"][0]["identity"], "bob")

    def test_fanout_no_subscribers(self):
        tid = self._publish()["track_id"]
        r = lk.fanout(self.room, tid, 1000)
        self.assertEqual(r["target_count"], 0)

    def test_fanout_bad_bandwidth(self):
        tid = self._publish()["track_id"]
        r = lk.tool_livekit_infra("fanout", room=self.room, track_id=tid,
                                  bandwidth_kbps=1)
        self.assertFalse(r["ok"])

    # -- tokens --------------------------------------------------------
    def test_token_create_and_verify(self):
        created = lk.token_create("alice", self.room, ttl=600)
        self.assertTrue(created["ok"])
        self.assertEqual(created["token"].count("."), 2)
        verified = lk.token_verify(created["token"])
        self.assertTrue(verified["ok"])
        self.assertEqual(verified["identity"], "alice")
        self.assertEqual(verified["room"], self.room)

    def test_token_bad_signature(self):
        token = lk.token_create("alice")["token"]
        bad = token[:-1] + ("A" if token[-1] != "A" else "B")
        r = lk.token_verify(bad)
        self.assertFalse(r["ok"])

    def test_token_alg_none_reject(self):
        token = lk.token_create("alice")["token"]
        parts = token.split(".")
        header = lk._b64(lk.json.dumps({"alg": "none", "typ": "JWT"}).encode())
        r = lk.token_verify(".".join([header, parts[1], parts[2]]))
        self.assertFalse(r["ok"])
        self.assertIn("alg", r["error"])

    def test_token_expired(self):
        created = lk.token_create("alice", ttl=30)
        token = created["token"]
        parts = token.split(".")
        payload = json.loads(lk._b64decode(parts[1]))
        payload["exp"] = int(lk._now()) - 1
        forged = lk._json_b64(payload)
        signing = parts[0] + "." + forged
        import hmac
        sig = lk._b64(hmac.new(
            os.environ["OKTIMAS_LIVEKIT_TOKEN_SECRET"].encode(),
            signing.encode(), lk.hashlib.sha256).digest())
        r = lk.token_verify(".".join([parts[0], forged, sig]))
        self.assertFalse(r["ok"])
        self.assertIn("expired", r["error"])

    def test_token_no_secret(self):
        old = os.environ.pop("OKTIMAS_LIVEKIT_TOKEN_SECRET")
        try:
            r = lk.tool_livekit_infra("token_create", identity="alice")
            self.assertFalse(r["ok"])
        finally:
            os.environ["OKTIMAS_LIVEKIT_TOKEN_SECRET"] = old

    # -- audit/stats/clean --------------------------------------------
    def test_events_are_redacted(self):
        lk.room_create(self.room)
        lk._audit("sensitive", "ghp_abcdefghijklmnop token=sk-abcdefgh1234")
        rows = lk.events(50)["events"]
        joined = json.dumps(rows)
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        self._publish()
        r = lk.stats()
        self.assertEqual(r["rooms"], 1)
        self.assertEqual(r["participants"], 1)
        self.assertEqual(r["tracks"], 1)

    def test_clean_requires_confirm(self):
        lk.room_create(self.room)
        r = lk.clean("yes")
        self.assertFalse(r["ok"])

    def test_clean_ok(self):
        lk.room_create(self.room)
        r = lk.clean("CLEAN ALL")
        self.assertTrue(r["ok"])
        self.assertEqual(lk.room_list()["count"], 0)

    def test_dispatcher_never_raises(self):
        r = lk.tool_livekit_infra("bogus_op")
        self.assertFalse(r["ok"])
        self.assertIn("unknown op", r["error"])

    def test_command_handler(self):
        out = lk.handle_livekit_infra_command(
            "livekit_infra room_create name=cli-room max_participants=4")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["name"], "cli-room")


if __name__ == "__main__":
    unittest.main(verbosity=2)
