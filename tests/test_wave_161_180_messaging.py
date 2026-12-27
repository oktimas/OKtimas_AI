import unittest
from brain.wave_repos_161_180 import (
    status, react_email_spec, ptb_spec, aiogram_spec, telegraf_spec, grammy_spec,
    telethon_spec, pyrogram_spec, tdlib_spec, discordpy_spec, discordjs_spec,
    matrixnio_spec, signalcli_spec, errbot_spec, hubot_spec,
)

class Wave161180MessagingTests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],20)
        self.assertEqual(r["counts"]["already_integrated"],6)
        self.assertEqual(r["counts"]["native_added"],14)

    def test_react_email(self):
        r=react_email_spec("<body>Hello</body>", op="render"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"render")

    def test_ptb(self):
        r=ptb_spec(token="123:ABC", update="/start", op="dispatch"); self.assertTrue(r["ok"]); self.assertTrue(r["token_set"])

    def test_aiogram(self):
        r=aiogram_spec(token="123:ABC", update="/help", op="poll"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"poll")

    def test_telegraf(self):
        r=telegraf_spec(token="123:ABC", ctx="/echo hi", op="hear"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"hear")

    def test_grammy(self):
        r=grammy_spec(token="123:ABC", update="/ping", op="command"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"command")

    def test_telethon(self):
        r=telethon_spec(api_id="12345", api_hash="abcd", session="s1", op="get_messages"); self.assertTrue(r["ok"]); self.assertTrue(r["api_id_set"])

    def test_pyrogram(self):
        r=pyrogram_spec(api_id="12345", api_hash="abcd", bot_token="123:ABC", op="on_message"); self.assertTrue(r["ok"]); self.assertTrue(r["bot_token_set"])

    def test_tdlib(self):
        r=tdlib_spec(database_dir="/tmp/tdlib", op="receive"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"receive")

    def test_discordpy(self):
        r=discordpy_spec(token="MTIz...", event="on_message", op="command"); self.assertTrue(r["ok"]); self.assertEqual(r["event"],"on_message")

    def test_discordjs(self):
        r=discordjs_spec(token="MTIz...", event="interactionCreate", op="interaction"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"interaction")

    def test_matrixnio(self):
        r=matrixnio_spec(homeserver="https://matrix.org", user_id="@user:matrix.org", op="sync"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"sync")

    def test_signalcli(self):
        r=signalcli_spec(number="+1234567890", op="send"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"send")

    def test_errbot(self):
        r=errbot_spec(plugin="HelloPlugin", op="call"); self.assertTrue(r["ok"]); self.assertEqual(r["plugin"],"HelloPlugin")

    def test_hubot(self):
        r=hubot_spec(adapter="slack", script="scripts/hello.coffee", op="hear"); self.assertTrue(r["ok"]); self.assertEqual(r["adapter"],"slack")

if __name__=='__main__': unittest.main()
