"""Real social/messaging integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import social_messaging_integration as sm  # noqa: E402

_ENV_KEYS = ("SOCIAL_ENV", "SOCIAL_ALLOW_LIVE", "SOCIAL_ALLOW_WRITE",
             "BLUESKY_HANDLE", "BLUESKY_PASSWORD", "BLUESKY_PDS_URL",
             "MASTODON_BASE_URL", "MASTODON_ACCESS_TOKEN",
             "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "REDDIT_USER_AGENT",
             "TWITTER_BEARER_TOKEN",
             "TELEGRAM_BOT_TOKEN", "TELEGRAM_API_ID", "TELEGRAM_API_HASH", "TELEGRAM_SESSION",
             "DISCORD_BOT_TOKEN", "SLACK_BOT_TOKEN", "SLACK_SIGNING_SECRET",
             "GOOGLE_CHAT_WEBHOOK_URL", "TEAMS_APP_ID", "TEAMS_APP_PASSWORD",
             "TEAMS_SERVICE_URL")


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = sm.social_get_info()
        self.assertTrue(info["available"])
        self.assertIn("682", info["rows"])
        self.assertIn("698", info["rows"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(sm, cap, None)), cap)


class ClientConstructionTests(_EnvMixin):
    def test_bluesky_client(self):
        os.environ["BLUESKY_HANDLE"] = "oktimas.bsky.social"
        os.environ["BLUESKY_PASSWORD"] = "pw"
        client, info = sm.bluesky_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "send_post"))

    def test_mastodon_client(self):
        os.environ["MASTODON_BASE_URL"] = "https://mastodon.example"
        os.environ["MASTODON_ACCESS_TOKEN"] = "tok"
        client, info = sm._mastodon_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "status_post"))

    def test_reddit_client(self):
        os.environ["REDDIT_CLIENT_ID"] = "cid"
        os.environ["REDDIT_CLIENT_SECRET"] = "sec"
        reddit, info = sm._reddit_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(reddit, "subreddit"))

    def test_twitter_client(self):
        os.environ["TWITTER_BEARER_TOKEN"] = "tok"
        client, info = sm._twitter_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "get_me"))

    def test_discord_clients(self):
        os.environ["DISCORD_BOT_TOKEN"] = "tok"
        out = sm.discord_build_client("discord")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["client_type"], "Client")
        out2 = sm.discord_build_client("nextcord")
        self.assertTrue(out2["ok"], out2)
        self.assertEqual(out2["client_type"], "Client")

    def test_slack_clients(self):
        os.environ["SLACK_BOT_TOKEN"] = "xoxb-fake"
        client, info = sm.slack_web_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "chat_postMessage"))
        os.environ["SLACK_SIGNING_SECRET"] = "secret"
        app = sm.slack_bolt_app()
        self.assertTrue(app["ok"], app)
        self.assertEqual(app["app_type"], "App")

    def test_telethon_client(self):
        os.environ["TELEGRAM_API_ID"] = "12345"
        os.environ["TELEGRAM_API_HASH"] = "hash"
        os.environ["TELEGRAM_SESSION"] = "oktimas_test_session"
        client, info = sm.telethon_client()
        self.assertTrue(info["ok"], info)
        self.assertIsNotNone(client)


class BuilderTests(_EnvMixin):
    def test_gchat_webhook(self):
        os.environ["GOOGLE_CHAT_WEBHOOK_URL"] = "https://chat.googleapis.com/v1/spaces/X/messages?key=k&token=t"
        os.environ["SOCIAL_ALLOW_WRITE"] = "1"
        built = sm.gchat_build_webhook_request("hello", thread_key="th1")
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["method"], "POST")
        self.assertEqual(built["body"]["text"], "hello")
        self.assertEqual(built["body"]["thread"]["threadKey"], "th1")

    def test_teams_token_request(self):
        os.environ["TEAMS_APP_ID"] = "app-id"
        os.environ["TEAMS_APP_PASSWORD"] = "pw"
        out = sm.teams_build_bot_token_request()
        self.assertTrue(out["ok"], out)
        self.assertIn("login.microsoftonline.com/botframework.com", out["url"])
        self.assertEqual(out["form"]["grant_type"], "client_credentials")

    def test_teams_activity_request(self):
        os.environ["SOCIAL_ALLOW_WRITE"] = "1"
        os.environ["TEAMS_SERVICE_URL"] = "https://smba.trafficmanager.net/emea/"
        out = sm.teams_build_activity_request("conv-1", "hello", token="tok")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"],
                         "https://smba.trafficmanager.net/emea/v3/conversations/conv-1/activities")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok")


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertIn("BLUESKY_HANDLE", sm.bluesky_login()["error"])
        self.assertIn("MASTODON_BASE_URL", sm.mastodon_verify_credentials()["error"])
        self.assertIn("REDDIT_CLIENT_ID", sm.reddit_hot("python")["error"])
        self.assertIn("TWITTER_BEARER_TOKEN", sm.twitter_get_me()["error"])
        self.assertIn("TELEGRAM_BOT_TOKEN", sm.telegram_bot_me()["error"])
        self.assertIn("TELEGRAM_API_ID", sm.telethon_me()["error"])
        self.assertIn("DISCORD_BOT_TOKEN", sm.discord_get_me_rest()["error"])
        self.assertIn("SLACK_BOT_TOKEN", sm.slack_auth_test()["error"])
        os.environ["SOCIAL_ALLOW_WRITE"] = "1"
        self.assertIn("GOOGLE_CHAT_WEBHOOK_URL", sm.gchat_send("hi")["error"])
        os.environ.pop("SOCIAL_ALLOW_WRITE", None)
        self.assertIn("TEAMS_APP_ID", sm.teams_build_bot_token_request()["error"])

    def test_write_gate(self):
        os.environ["BLUESKY_HANDLE"] = "a"
        os.environ["BLUESKY_PASSWORD"] = "b"
        out = sm.bluesky_post("hello")
        self.assertFalse(out["ok"])
        self.assertIn("SOCIAL_ALLOW_WRITE", out["error"])
        os.environ["MASTODON_BASE_URL"] = "https://m.example"
        os.environ["MASTODON_ACCESS_TOKEN"] = "t"
        self.assertIn("SOCIAL_ALLOW_WRITE", sm.mastodon_post("hi")["error"])
        os.environ["SLACK_BOT_TOKEN"] = "x"
        self.assertIn("SOCIAL_ALLOW_WRITE", sm.slack_post_message("C1", "hi")["error"])

    def test_production_gate(self):
        os.environ["SLACK_BOT_TOKEN"] = "x"
        os.environ["SOCIAL_ENV"] = "production"
        _, info = sm.slack_web_client()
        self.assertFalse(info["ok"])
        self.assertIn("Tier 3", info["error"])
        os.environ["SOCIAL_ALLOW_LIVE"] = "1"
        _, info2 = sm.slack_web_client()
        self.assertTrue(info2["ok"], info2)

    def test_input_guards(self):
        self.assertIn("actor", sm.bluesky_get_profile("")["error"])
        self.assertIn("subreddit", sm.reddit_hot("")["error"])
        self.assertIn("username", sm.twitter_get_user("")["error"])
        self.assertIn("text", sm.bluesky_post("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
