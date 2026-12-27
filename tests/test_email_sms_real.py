"""Real email/SMS/push/helpdesk integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import email_sms_integration as msg  # noqa: E402

_ENV_KEYS = ("MESSAGING_ENV", "MESSAGING_ALLOW_LIVE", "MESSAGING_ALLOW_WRITE",
             "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM",
             "VONAGE_API_KEY", "VONAGE_API_SECRET", "VONAGE_FROM",
             "MESSAGEBIRD_API_KEY", "MESSAGEBIRD_FROM",
             "PLIVO_AUTH_ID", "PLIVO_AUTH_TOKEN", "PLIVO_FROM",
             "AFRICASTALKING_USERNAME", "AFRICASTALKING_API_KEY",
             "ONESIGNAL_APP_ID", "ONESIGNAL_REST_API_KEY",
             "GOTIFY_URL", "GOTIFY_APP_TOKEN",
             "COURIER_AUTH_TOKEN", "KNOCK_API_KEY",
             "RESEND_API_KEY", "POSTMARK_SERVER_TOKEN", "SENDGRID_API_KEY",
             "MAILGUN_API_KEY", "MAILGUN_DOMAIN", "MAILCHIMP_API_KEY",
             "MAILCHIMP_SERVER_PREFIX", "KLAVIYO_API_KEY", "BREVO_API_KEY",
             "ZENDESK_SUBDOMAIN", "ZENDESK_EMAIL", "ZENDESK_API_TOKEN",
             "FRESHDESK_DOMAIN", "FRESHDESK_API_KEY",
             "HELPSCOUT_ACCESS_TOKEN", "GORGIAS_DOMAIN", "GORGIAS_EMAIL", "GORGIAS_API_KEY",
             "INTERCOM_ACCESS_TOKEN", "RINGCENTRAL_ACCESS_TOKEN",
             "TELNYX_API_KEY", "TELNYX_FROM", "BANDWIDTH_USERNAME", "BANDWIDTH_PASSWORD",
             "BANDWIDTH_ACCOUNT_ID", "BANDWIDTH_FROM", "BANDWIDTH_APPLICATION_ID",
             "SINCH_SERVICE_PLAN_ID", "SINCH_API_TOKEN", "SINCH_FROM",
             "SIGNALWIRE_SPACE", "SIGNALWIRE_PROJECT_ID", "SIGNALWIRE_TOKEN", "SIGNALWIRE_FROM",
             "SMTP_HOST")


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
        info = msg.messaging_get_info()
        self.assertTrue(info["available"])
        self.assertIn("699", info["rows"])
        self.assertIn("747", info["rows"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(msg, cap, None)), cap)


class SdkClientTests(_EnvMixin):
    def test_twilio_client(self):
        os.environ["TWILIO_ACCOUNT_SID"] = "ACfake"
        os.environ["TWILIO_AUTH_TOKEN"] = "tok"
        client, info = msg._twilio_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "messages"))

    def test_plivo_client(self):
        os.environ["PLIVO_AUTH_ID"] = "MA1234567890abcdef12"
        os.environ["PLIVO_AUTH_TOKEN"] = "tok"
        client, info = msg.plivo_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "messages"))

    def test_mailchimp_client(self):
        os.environ["MAILCHIMP_API_KEY"] = "key-us1"
        os.environ["MAILCHIMP_SERVER_PREFIX"] = "us1"
        client, info = msg.mailchimp_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "lists"))

    def test_sendgrid_mail_build(self):
        built = msg.sendgrid_build_mail("a@ex.com", "b@ex.com", "Hi", html="<b>hi</b>")
        self.assertTrue(built["ok"], built)
        self.assertIsNotNone(built["mail"])

    def test_resend_params(self):
        built = msg.resend_build_params("a@ex.com", "b@ex.com", "Hi", text="hello")
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["params"]["to"], ["b@ex.com"])


class BuilderTests(_EnvMixin):
    def test_vonage_builder(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["VONAGE_API_KEY"] = "k"
        os.environ["VONAGE_API_SECRET"] = "s"
        os.environ["VONAGE_FROM"] = "OKTIMAS"
        out = msg.vonage_build_request("+923001234567", "hello")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://rest.nexmo.com/sms/json")
        self.assertEqual(out["form"]["to"], "+923001234567")
        self.assertEqual(out["form"]["api_key"], "k")

    def test_messagebird_builder(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["MESSAGEBIRD_API_KEY"] = "mb-key"
        out = msg.messagebird_build_request("+923001234567", "hi", "OK")
        self.assertEqual(out["headers"]["Authorization"], "AccessKey mb-key")
        self.assertEqual(out["body"]["recipients"], ["+923001234567"])

    def test_africastalking_builder(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["AFRICASTALKING_USERNAME"] = "sandbox"
        os.environ["AFRICASTALKING_API_KEY"] = "at-key"
        out = msg.africastalking_build_request("+254700000000", "hi")
        self.assertEqual(out["headers"]["apiKey"], "at-key")
        self.assertEqual(out["form"]["username"], "sandbox")

    def test_onesignal_builder(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["ONESIGNAL_APP_ID"] = "app"
        os.environ["ONESIGNAL_REST_API_KEY"] = "rk"
        out = msg.onesignal_build_request("Title", "Body")
        self.assertEqual(out["url"], "https://onesignal.com/api/v1/notifications")
        self.assertEqual(out["headers"]["Authorization"], "Basic rk")
        self.assertEqual(out["body"]["included_segments"], ["All"])

    def test_gotify_builder(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["GOTIFY_URL"] = "https://gotify.example"
        os.environ["GOTIFY_APP_TOKEN"] = "tok"
        out = msg.gotify_build_request("T", "M")
        self.assertEqual(out["url"], "https://gotify.example/message?token=tok")
        self.assertEqual(out["body"]["priority"], 5)

    def test_courier_knock_builders(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["COURIER_AUTH_TOKEN"] = "ct"
        os.environ["KNOCK_API_KEY"] = "kk"
        c = msg.courier_build_request("user-1", "Hi", "Body")
        self.assertEqual(c["url"], "https://api.courier.com/send")
        self.assertEqual(c["body"]["message"]["to"], {"user_id": "user-1"})
        k = msg.knock_build_request("wf-1", ["user-1"], {"a": 1})
        self.assertIn("api.knock.app/v1/workflows/wf-1/trigger", k["url"])

    def test_mail_builders(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["MAILGUN_API_KEY"] = "mg-key"
        os.environ["MAILGUN_DOMAIN"] = "mg.example.com"
        os.environ["POSTMARK_SERVER_TOKEN"] = "pm-tok"
        os.environ["BREVO_API_KEY"] = "br-key"
        mg = msg.mailgun_build_request("a@ex.com", "b@ex.com", "S", text="T")
        self.assertEqual(mg["url"], "https://api.mailgun.net/v3/mg.example.com/messages")
        self.assertEqual(mg["auth"], ("api", "mg-key"))
        pm = msg.postmark_build_request("a@ex.com", "b@ex.com", "S", text="T")
        self.assertEqual(pm["headers"]["X-Postmark-Server-Token"], "pm-tok")
        br = msg.brevo_build_request("a@ex.com", "b@ex.com", "S", text="T")
        self.assertEqual(br["headers"]["api-key"], "br-key")

    def test_helpdesk_builders(self):
        os.environ["ZENDESK_SUBDOMAIN"] = "oktimas"
        os.environ["ZENDESK_EMAIL"] = "a@ex.com"
        os.environ["ZENDESK_API_TOKEN"] = "zt"
        z = msg.zendesk_build_request("tickets.json", {"per_page": 5})
        self.assertEqual(z["url"], "https://oktimas.zendesk.com/api/v2/tickets.json?per_page=5")
        self.assertEqual(z["auth"], ("a@ex.com/token", "zt"))
        os.environ["FRESHDESK_DOMAIN"] = "oktimas"
        os.environ["FRESHDESK_API_KEY"] = "fk"
        f = msg.freshdesk_build_request("tickets")
        self.assertEqual(f["url"], "https://oktimas.freshdesk.com/api/v2/tickets")
        self.assertEqual(f["auth"], ("fk", "X"))
        os.environ["HELPSCOUT_ACCESS_TOKEN"] = "hs"
        h = msg.helpscout_build_request("conversations")
        self.assertEqual(h["headers"]["Authorization"], "Bearer hs")
        os.environ["GORGIAS_DOMAIN"] = "oktimas"
        os.environ["GORGIAS_EMAIL"] = "a@ex.com"
        os.environ["GORGIAS_API_KEY"] = "gk"
        g = msg.gorgias_build_request("tickets")
        self.assertEqual(g["url"], "https://oktimas.gorgias.com/api/tickets")
        os.environ["INTERCOM_ACCESS_TOKEN"] = "ic"
        i = msg.intercom_build_request("contacts")
        self.assertEqual(i["headers"]["Authorization"], "Bearer ic")
        os.environ["RINGCENTRAL_ACCESS_TOKEN"] = "rc"
        r = msg.ringcentral_build_request("account/~/extension/~/call-log")
        self.assertIn("platform.ringcentral.com/restapi/v1.0/account/~/extension/~/call-log", r["url"])

    def test_klaviyo_builder(self):
        os.environ["KLAVIYO_API_KEY"] = "pk_test"
        out = msg.klaviyo_build_request("profiles", {"page[size]": 10})
        self.assertTrue(out["ok"], out)
        self.assertIn("a.klaviyo.com/api/profiles?", out["url"])
        self.assertEqual(out["headers"]["Authorization"], "Klaviyo-API-Key pk_test")
        self.assertEqual(out["headers"]["revision"], "2024-10-15")

    def test_new_sms_builders(self):
        os.environ["MESSAGING_ALLOW_WRITE"] = "1"
        os.environ["TELNYX_API_KEY"] = "tk"
        os.environ["TELNYX_FROM"] = "+1"
        t = msg.telnyx_build_request("+2", "hi")
        self.assertEqual(t["url"], "https://api.telnyx.com/v2/messages")
        os.environ["BANDWIDTH_USERNAME"] = "u"
        os.environ["BANDWIDTH_PASSWORD"] = "p"
        os.environ["BANDWIDTH_ACCOUNT_ID"] = "acc"
        os.environ["BANDWIDTH_FROM"] = "+1"
        b = msg.bandwidth_build_request("+2", "hi")
        self.assertIn("/users/acc/messages", b["url"])
        os.environ["SINCH_SERVICE_PLAN_ID"] = "plan"
        os.environ["SINCH_API_TOKEN"] = "st"
        s = msg.sinch_build_request("+2", "hi", "+1")
        self.assertIn("/xms/v1/plan/batches", s["url"])
        os.environ["SIGNALWIRE_SPACE"] = "space"
        os.environ["SIGNALWIRE_PROJECT_ID"] = "proj"
        os.environ["SIGNALWIRE_TOKEN"] = "sw"
        os.environ["SIGNALWIRE_FROM"] = "+1"
        sw = msg.signalwire_build_request("+2", "hi")
        self.assertIn("https://space.signalwire.com/", sw["url"])
        self.assertEqual(sw["auth"], ("proj", "sw"))


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        for out in (msg.twilio_list_messages(), msg.plivo_send_sms("+1", "+2", "hi"),
                    msg.mailchimp_list_audiences(), msg.klaviyo_list_profiles(),
                    msg.zendesk_list_tickets(), msg.freshdesk_list_tickets(),
                    msg.helpscout_list_conversations(), msg.gorgias_list_tickets(),
                    msg.intercom_list_contacts(), msg.resend_send("a@b.c", "d@e.f", "S")):
            self.assertFalse(out["ok"])

    def test_write_gate(self):
        os.environ["VONAGE_API_KEY"] = "k"
        os.environ["VONAGE_API_SECRET"] = "s"
        os.environ["VONAGE_FROM"] = "X"
        out = msg.vonage_build_request("+92", "hi")
        self.assertFalse(out["ok"])
        self.assertIn("MESSAGING_ALLOW_WRITE", out["error"])
        os.environ["RESEND_API_KEY"] = "rk"
        out2 = msg.resend_send("a@b.c", "d@e.f", "S")
        self.assertIn("MESSAGING_ALLOW_WRITE", out2["error"])

    def test_production_gate(self):
        os.environ["MESSAGING_ENV"] = "production"
        os.environ["TWILIO_ACCOUNT_SID"] = "AC"
        os.environ["TWILIO_AUTH_TOKEN"] = "tok"
        _, info = msg._twilio_client()
        self.assertFalse(info["ok"])
        self.assertIn("Tier 3", info["error"])
        os.environ["MESSAGING_ALLOW_LIVE"] = "1"
        _, info2 = msg._twilio_client()
        self.assertTrue(info2["ok"], info2)

    def test_smpp_status(self):
        out = msg.smpp_status()
        self.assertTrue(out["ok"])
        self.assertTrue(out["available"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
