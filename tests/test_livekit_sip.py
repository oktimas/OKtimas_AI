# -*- coding: utf-8 -*-
"""Tests for brain.livekit_sip — repo #6 (livekit/sip Apache-2.0)."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="lk_sip_test_")
os.environ["OKTIMAS_SIP_DIR"] = _TMP

from brain import livekit_sip as sip  # noqa: E402

A = "sip:alice@example.com"
B = "sip:bob@example.net:5061"


class LiveKitSipTests(unittest.TestCase):
    def setUp(self):
        sip.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def _call(self):
        return sip.invite(A, B)["call_id"]

    # -- uri / codecs --------------------------------------------------
    def test_check(self):
        r = sip.tool_livekit_sip("check")
        self.assertTrue(r["ok"])
        self.assertEqual(r["license"], "Apache-2.0")

    def test_uri_parse_basic(self):
        r = sip.tool_livekit_sip("uri_parse", uri=A)
        self.assertEqual(r["user"], "alice")
        self.assertEqual(r["host"], "example.com")
        self.assertEqual(r["port"], 5060)

    def test_uri_parse_port_params(self):
        r = sip.uri_parse("sips:bob@example.net:5061;transport=tcp")
        self.assertEqual(r["scheme"], "sips")
        self.assertEqual(r["port"], 5061)
        self.assertEqual(r["params"], "transport=tcp")

    def test_uri_parse_reject_url(self):
        r = sip.tool_livekit_sip("uri_parse", uri="https://evil.example")
        self.assertFalse(r["ok"])

    def test_uri_parse_reject_path(self):
        r = sip.tool_livekit_sip("uri_parse", uri="sip:../evil@host")
        self.assertFalse(r["ok"])

    def test_negotiate(self):
        self.assertEqual(sip.negotiate_codecs("pcma,opus"),
                         ["opus", "pcma"])
        self.assertEqual(sip.negotiate_codecs("g722", "g722,opus"), ["g722"])

    def test_negotiate_unknown(self):
        r = sip.tool_livekit_sip("negotiate", codecs="evil")
        self.assertFalse(r["ok"])

    def test_negotiate_empty(self):
        r = sip.tool_livekit_sip("negotiate", codecs="")
        self.assertFalse(r["ok"])

    # -- endpoints -----------------------------------------------------
    def test_endpoint_register(self):
        r = sip.endpoint_register(A)
        self.assertTrue(r["ok"] and r["registered"])

    def test_endpoint_register_renew(self):
        sip.endpoint_register(A)
        r = sip.endpoint_register(A, expires=7200)
        self.assertTrue(r["renewed"])

    def test_endpoint_register_bad_expiry(self):
        r = sip.tool_livekit_sip("endpoint_register", uri=A, expires=1)
        self.assertFalse(r["ok"])

    def test_endpoint_list(self):
        sip.endpoint_register(A)
        sip.endpoint_register(B)
        self.assertEqual(sip.endpoint_list()["count"], 2)

    def test_endpoint_unregister(self):
        sip.endpoint_register(A)
        r = sip.endpoint_unregister(A)
        self.assertTrue(r["ok"] and r["removed"])
        self.assertEqual(sip.endpoint_list()["count"], 0)

    # -- calls / dialog ------------------------------------------------
    def test_invite(self):
        r = sip.invite(A, B)
        self.assertTrue(r["ok"])
        self.assertEqual(r["state"], "TRYING")
        self.assertEqual(r["codec"], "opus")

    def test_invite_bad_uri(self):
        r = sip.tool_livekit_sip("invite", uri="nope", uri2=B)
        self.assertFalse(r["ok"])

    def test_dialog_full_path(self):
        cid = self._call()
        for step in ("RINGING", "EARLY", "ANSWERED", "HELD", "ANSWERED", "BYE"):
            r = sip.advance(cid, step)
            self.assertTrue(r["ok"], (step, r))
        self.assertEqual(sip.call_show(cid)["call"]["state"], "BYE")

    def test_dialog_illegal_transition(self):
        cid = self._call()
        r = sip.advance(cid, "BYE")  # TRYING->BYE is allowed actually
        self.assertTrue(r["ok"])
        r2 = sip.advance(cid, "ANSWERED")  # BYE is terminal
        self.assertFalse(r2["ok"])

    def test_dialog_cannot_reopen(self):
        cid = self._call()
        sip.advance(cid, "CANCEL")
        r = sip.advance(cid, "RINGING")
        self.assertFalse(r["ok"])

    def test_advance_bad_state(self):
        cid = self._call()
        r = sip.tool_livekit_sip("advance", call_id=cid, to="VOID")
        self.assertFalse(r["ok"])

    def test_call_show_missing(self):
        r = sip.tool_livekit_sip("call_show", call_id="missing")
        self.assertFalse(r["ok"])

    def test_call_list_filter(self):
        cid = self._call()
        sip.advance(cid, "RINGING")
        self.assertEqual(sip.call_list("RINGING")["count"], 1)
        self.assertEqual(sip.call_list("BYE")["count"], 0)

    def test_dtmf(self):
        cid = self._call()
        sip.advance(cid, "ANSWERED")
        r = sip.dtmf_send(cid, "123*#")
        self.assertTrue(r["ok"])
        self.assertEqual(sip.call_show(cid)["call"]["dtmf_count"], 1)

    def test_dtmf_bad_digits(self):
        cid = self._call()
        sip.advance(cid, "ANSWERED")
        r = sip.tool_livekit_sip("dtmf", call_id=cid, digits="xyz")
        self.assertFalse(r["ok"])

    def test_dtmf_before_answer(self):
        cid = self._call()
        r = sip.tool_livekit_sip("dtmf", call_id=cid, digits="1")
        self.assertFalse(r["ok"])

    def test_mute(self):
        cid = self._call()
        r = sip.mute(cid, True)
        self.assertTrue(r["ok"] and r["muted"])

    def test_hangup_writes_cdr(self):
        cid = self._call()
        sip.advance(cid, "ANSWERED")
        r = sip.hangup(cid)
        self.assertTrue(r["ok"])
        rows = sip.records(10)["records"]
        self.assertEqual(rows[-1]["id"], cid)
        self.assertGreaterEqual(rows[-1]["duration"], 0)

    def test_hangup_twice_fails(self):
        cid = self._call()
        sip.hangup(cid)
        r = sip.hangup(cid)
        self.assertFalse(r["ok"])

    def test_cancel(self):
        cid = self._call()
        r = sip.cancel(cid)
        self.assertTrue(r["ok"] and r["state"] == "CANCEL")

    def test_transfer(self):
        cid = self._call()
        sip.advance(cid, "ANSWERED")
        r = sip.transfer(cid, "sip:carol@example.org")
        self.assertTrue(r["ok"])
        self.assertEqual(sip.call_show(cid)["call"]["state"], "BYE")

    def test_transfer_before_answer(self):
        cid = self._call()
        r = sip.tool_livekit_sip("transfer", call_id=cid,
                                 uri2="sip:carol@example.org")
        self.assertFalse(r["ok"])

    # -- bridges -------------------------------------------------------
    def _answered(self, a=A, b=B):
        cid = sip.invite(a, b)["call_id"]
        sip.advance(cid, "ANSWERED")
        return cid

    def test_bridge_create(self):
        r = sip.bridge_create("conf1")
        self.assertTrue(r["ok"] and r["created"])

    def test_bridge_create_bad(self):
        r = sip.tool_livekit_sip("bridge_create", name="../bad")
        self.assertFalse(r["ok"])

    def test_bridge_add_remove(self):
        sip.bridge_create("conf1")
        cid = self._answered()
        r = sip.bridge_add("conf1", cid)
        self.assertTrue(r["ok"] and r["added"])
        self.assertEqual(sip.call_show(cid)["call"]["bridge"], "conf1")
        r2 = sip.bridge_remove("conf1", cid)
        self.assertTrue(r2["ok"] and r2["removed"])

    def test_bridge_add_requires_answered(self):
        sip.bridge_create("conf1")
        cid = self._call()
        r = sip.tool_livekit_sip("bridge_add", bridge="conf1", call_id=cid)
        self.assertFalse(r["ok"])

    def test_bridge_full(self):
        sip.bridge_create("tiny", max_legs=2)
        c1 = self._answered(A, B)
        c2 = self._answered("sip:c@example.org", "sip:d@example.org")
        c3 = self._answered("sip:e@example.org", "sip:f@example.org")
        sip.bridge_add("tiny", c1)
        sip.bridge_add("tiny", c2)
        r = sip.tool_livekit_sip("bridge_add", bridge="tiny", call_id=c3)
        self.assertFalse(r["ok"])

    def test_bridge_list(self):
        sip.bridge_create("conf1")
        self.assertEqual(sip.bridge_list()["count"], 1)

    # -- audit/clean ---------------------------------------------------
    def test_events_redacted(self):
        sip.invite(A, B)
        sip._audit("sensitive", "ghp_abcdefghijklmnop")
        joined = json.dumps(sip.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        sip.invite(A, B)
        r = sip.stats()
        self.assertEqual(r["calls"], 1)
        self.assertEqual(r["upstream"], "livekit/sip")

    def test_clean_guard(self):
        sip.invite(A, B)
        r = sip.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = sip.tool_livekit_sip("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = sip.handle_livekit_sip_command(
            "livekit_sip uri_parse uri=sip:z@example.com")
        self.assertTrue(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
