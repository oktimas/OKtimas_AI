# Real Integration #699–#747 — Email / SMS / Push / Helpdesk Platforms

**Date:** 2026-12-23 · **Status:** ✅ official SDKs + clean-room REST, tests green (20/20)
**Module:** `brain/email_sms_integration.py` · **Tests:** `tests/test_email_sms_real.py`

---

## 1. Covered rows (28 services)

| Rows | Services | Binding |
|---|---|---|
| 699 | Twilio | official `twilio` SDK (`Client.messages.create/list`) |
| 700 | Vonage | clean-room REST (`rest.nexmo.com/sms/json`) |
| 701 | MessageBird | clean-room REST (`rest.messagebird.com/messages`) |
| 702 | Plivo | official `plivo` SDK (`RestClient.messages.create`) |
| 703 | Africa's Talking | clean-room REST (`api.africastalking.com/version1/messaging`) |
| 704 | SMPP | `smpplib` presence + config status (live needs SMSC) |
| 705 | OneSignal | clean-room REST (`onesignal.com/api/v1/notifications`) |
| 706 | Firebase FCM | official `firebase_admin` messaging SDK |
| 707 | Gotify | clean-room REST (`{base}/message?token=`) |
| 711 | Courier | clean-room REST (`api.courier.com/send`) |
| 712 | Knock | clean-room REST (`api.knock.app/v1/workflows/{key}/trigger`) |
| 714 | Resend | official `resend` SDK (`Emails.send`) |
| 715 | Postmark | clean-room REST (`api.postmarkapp.com/email`) |
| 716 | SendGrid | official `sendgrid` SDK (`Mail` + `SendGridAPIClient`) |
| 717 | Mailgun | clean-room REST (`api.mailgun.net/v3/{domain}/messages`) |
| 720 | Mailchimp | official `mailchimp_marketing` SDK (`lists.get_all_lists`) |
| 721 | Klaviyo | clean-room REST JSON:API (`a.klaviyo.com/api`, revision `2024-10-15`) |
| 722 | Brevo | clean-room REST (`api.brevo.com/v3/smtp/email`) |
| 730 | Intercom | clean-room REST (`api.intercom.io`, version 2.11) |
| 731 | Zendesk | clean-room REST (`{sub}.zendesk.com/api/v2`, Basic `email/token:token`) |
| 732 | Freshdesk | clean-room REST (`{domain}.freshdesk.com/api/v2`, Basic `key:X`) |
| 733 | Help Scout | clean-room REST (`api.helpscout.net/v2`, Bearer) |
| 734 | Gorgias | clean-room REST (`{domain}.gorgias.com/api`, Basic email:key) |
| 738 | RingCentral | clean-room REST builder (`platform.ringcentral.com/restapi/v1.0`) |
| 743 | Sinch | clean-room REST builder (`sms.api.sinch.com/xms/v1/{plan}/batches`) |
| 745 | Bandwidth | clean-room REST builder (`messaging.bandwidth.com/api/v2/users/{acc}/messages`) |
| 746 | Telnyx | clean-room REST builder (`api.telnyx.com/v2/messages`) |
| 747 | SignalWire | clean-room REST builder (`{space}.signalwire.com/api/laml/...`) |

Plus generic **SMTP** send via `smtplib` (`smtp_send`, write-gated).

## 2. Safety

- Sandbox default (`MESSAGING_ENV`); production `MESSAGING_ENV=production` + `MESSAGING_ALLOW_LIVE=1` (Tier 3).
- **Every send/post/campaign call requires `MESSAGING_ALLOW_WRITE=1`** — sending messages/emails is an external side effect.
- Secrets only from env; never logged. Tests offline: SDK client construction/builders/gates.

## 3. Verification

```
python -m unittest discover -s tests -p "test_email_sms_real.py" -v
-> Ran 20 tests ... OK
```

## 4. Limits (honest)

1. Live sends ke liye provider API keys/numbers/domains chahiye (is env mein nahi).
2. Rows not covered in this wave: SparkPost (#718), Klaviyo campaigns (#721 partial), Kustomer/Gladly (#735–#736), Aircall/Dialpad/Nextiva/8x8 (#737–#741), VICIdial/GoAutoDial/OpenSIPS/Yate/Genesys/Amazon Connect/Five9/NICE/CXone/Calabrio (#749–#760) — mostly platforms/vendor APIs; next wave.
3. SMTP send gated + tested only for missing-host guard (live SMTP not tested).
4. `smpp_status` presence-only (SMPP protocol implementation skip — vendor REST preferred).
