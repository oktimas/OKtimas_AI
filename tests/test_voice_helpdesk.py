"""Tests for brain.voice_helpdesk (voice/helpdesk/CRM wave)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import voice_helpdesk as vh


class VoiceHelpdeskTests(unittest.TestCase):
    def test_catalog_counts(self):
        cat = vh.catalog()
        self.assertEqual(len(cat["voice"]), 11)
        self.assertEqual(len(cat["helpdesk"]), 9)
        self.assertEqual(len(cat["crm"]), 6)

    def test_find_fuzzy(self):
        hits = vh.find("pipecat")
        self.assertTrue(hits and hits[0]["key"] == "pipecat")

    def test_vad_gate(self):
        gates = vh.vad_gate([0.01, 0.05, 0.03])
        self.assertEqual(gates, [False, True, True])

    def test_tts_route(self):
        self.assertEqual(vh.tts_route(True, False)["engine"], "piper")
        self.assertEqual(vh.tts_route(False, True)["engine"], "elevenlabs")

    def test_call_script(self):
        s = vh.call_script()
        self.assertEqual(s["asr"], "faster-whisper")
        self.assertIn("greet", s["flow"])

    def test_ticket_triage(self):
        self.assertEqual(vh.ticket_triage("Server down")["priority"], "urgent")
        self.assertEqual(vh.ticket_triage("Login broken")["priority"], "high")
        self.assertEqual(vh.ticket_triage("How to use X")["priority"], "normal")

    def test_crm_pick(self):
        self.assertEqual(vh.crm_pick({"erp": True})["pick"], "odoo")
        self.assertEqual(vh.crm_pick({"modern_ui": True})["pick"], "twenty")

    def test_register(self):
        reg = vh.register_capability()
        self.assertTrue(reg["available"])
        self.assertEqual(reg["voice_projects"], 11)


if __name__ == "__main__":
    unittest.main()
