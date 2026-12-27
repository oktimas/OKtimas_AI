"""Email / SMS / push / helpdesk integrations for OKTIMAS — rows #699–#747 subset.

| Row | Service | Binding |
|---|---|---|
| 699 | Twilio | official ``twilio`` SDK |
| 700 | Vonage | clean-room REST (SMS API) |
| 701 | MessageBird | clean-room REST |
| 702 | Plivo | official ``plivo`` SDK |
| 703 | Africa's Talking | clean-room REST |
| 704 | SMPP | ``smpplib`` presence check (live needs SMPP server) |
| 705 | OneSignal | clean-room REST |
| 706 | Firebase FCM | official ``firebase_admin`` SDK |
| 707 | Gotify | clean-room REST |
| 711 | Courier | clean-room REST |
| 712 | Knock | clean-room REST |
| 714 | Resend | official ``resend`` SDK |
| 715 | Postmark | clean-room REST |
| 716 | SendGrid | official ``sendgrid`` SDK |
| 717 | Mailgun | clean-room REST (official SDK also installed) |
| 720 | Mailchimp | official ``mailchimp_marketing`` SDK |
| 721 | Klaviyo | clean-room REST (JSON:API) |
| 722 | Brevo | clean-room REST |
| 730 | Intercom | clean-room REST |
| 731 | Zendesk | clean-room REST |
| 732 | Freshdesk | clean-room REST |
| 733 | Help Scout | clean-room REST |
| 734 | Gorgias | clean-room REST |
| 738 | RingCentral | clean-room REST builder |
| 743 | Sinch | clean-room REST builder |
| 745 | Bandwidth | clean-room REST builder |
| 746 | Telnyx | clean-room REST builder |
| 747 | SignalWire | clean-room REST builder |

Safety
------
* Import never blocked; missing SDK/creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``MESSAGING_ENV=sandbox``). Production double-gated:
  ``MESSAGING_ENV=production`` + ``MESSAGING_ALLOW_LIVE=1`` (Tier 3).
* Sending messages/emails/campaigns requires ``MESSAGING_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import logging
import os
import smtplib
from email.message import EmailMessage
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.messaging")

_ENV_KEYS = ("MESSAGING_ENV", "MESSAGING_ALLOW_LIVE", "MESSAGING_ALLOW_WRITE",
             "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM",
             "VONAGE_API_KEY", "VONAGE_API_SECRET", "VONAGE_FROM",
             "MESSAGEBIRD_API_KEY", "MESSAGEBIRD_FROM",
             "PLIVO_AUTH_ID", "PLIVO_AUTH_TOKEN", "PLIVO_FROM",
             "AFRICASTALKING_USERNAME", "AFRICASTALKING_API_KEY",
             "ONESIGNAL_APP_ID", "ONESIGNAL_REST_API_KEY",
             "FIREBASE_CREDENTIALS_FILE",
             "GOTIFY_URL", "GOTIFY_APP_TOKEN",
             "COURIER_AUTH_TOKEN", "KNOCK_API_KEY",
             "RESEND_API_KEY", "POSTMARK_SERVER_TOKEN",
             "SENDGRID_API_KEY", "MAILGUN_API_KEY", "MAILGUN_DOMAIN",
             "MAILCHIMP_API_KEY", "MAILCHIMP_SERVER_PREFIX",
             "KLAVIYO_API_KEY", "BREVO_API_KEY",
             "ZENDESK_SUBDOMAIN", "ZENDESK_EMAIL", "ZENDESK_API_TOKEN",
             "FRESHDESK_DOMAIN", "FRESHDESK_API_KEY",
             "HELPSCOUT_ACCESS_TOKEN", "GORGIAS_DOMAIN", "GORGIAS_EMAIL", "GORGIAS_API_KEY",
             "INTERCOM_ACCESS_TOKEN",
             "RINGCENTRAL_ACCESS_TOKEN", "RINGCENTRAL_SERVER",
             "SINCH_SERVICE_PLAN_ID", "SINCH_API_TOKEN",
             "BANDWIDTH_USERNAME", "BANDWIDTH_PASSWORD", "BANDWIDTH_ACCOUNT_ID", "BANDWIDTH_FROM",
             "TELNYX_API_KEY", "TELNYX_FROM",
             "SIGNALWIRE_SPACE", "SIGNALWIRE_PROJECT_ID", "SIGNALWIRE_TOKEN", "SIGNALWIRE_FROM",
             "SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM", "SMTP_USE_TLS")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_messaging_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("MESSAGING_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "MESSAGING_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("MESSAGING_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production messaging refused: set MESSAGING_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("MESSAGING_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set MESSAGING_ALLOW_WRITE=1 (sending is external)"}
    return {"ok": True, "env": env}


def messaging_config_summary() -> dict[str, Any]:
    env = (os.getenv("MESSAGING_ENV") or "sandbox").strip().lower()
    keys = ["TWILIO_AUTH_TOKEN", "VONAGE_API_KEY", "MESSAGEBIRD_API_KEY",
            "PLIVO_AUTH_TOKEN", "AFRICASTALKING_API_KEY", "ONESIGNAL_REST_API_KEY",
            "FIREBASE_CREDENTIALS_FILE", "GOTIFY_URL", "COURIER_AUTH_TOKEN",
            "KNOCK_API_KEY", "RESEND_API_KEY", "POSTMARK_SERVER_TOKEN",
            "SENDGRID_API_KEY", "MAILGUN_API_KEY", "MAILCHIMP_API_KEY",
            "KLAVIYO_API_KEY", "BREVO_API_KEY", "ZENDESK_API_TOKEN",
            "FRESHDESK_API_KEY", "HELPSCOUT_ACCESS_TOKEN", "GORGIAS_API_KEY",
            "INTERCOM_ACCESS_TOKEN", "RINGCENTRAL_ACCESS_TOKEN", "SINCH_API_TOKEN",
            "BANDWIDTH_PASSWORD", "TELNYX_API_KEY", "SIGNALWIRE_TOKEN", "SMTP_HOST"]
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in keys},
            "live_gate": "MESSAGING_ENV=production + MESSAGING_ALLOW_LIVE=1 (Tier 3)",
            "write_gate": "MESSAGING_ALLOW_WRITE=1"}


def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          auth: tuple[str, str] | None = None, params: Mapping[str, Any] | None = None,
          json_body: Any = None, form: Mapping[str, Any] | None = None,
          require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}) if params else None,
                                      auth=auth, json=json_body,
                                      data=dict(form or {}) if form is not None else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": gate["env"]}
    try:
        out["data"] = response.json()
    except Exception:
        out["text"] = response.text[:2000]
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def _plain(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool, list, dict)):
        return obj
    for attr in ("to_dict", "dict"):
        fn = getattr(obj, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    data = getattr(obj, "__dict__", None)
    if isinstance(data, dict):
        return {k: (v if isinstance(v, (str, int, float, bool, list, dict, type(None))) else str(v))
                for k, v in data.items() if not k.startswith("_")}
    return str(obj)


# --------------------------------------------------------------------------- #
# SMS
# --------------------------------------------------------------------------- #
def _twilio_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    sid = (os.getenv("TWILIO_ACCOUNT_SID") or "").strip()
    token = (os.getenv("TWILIO_AUTH_TOKEN") or "").strip()
    if not sid or not token:
        return None, {"ok": False,
                      "error": "missing credentials: set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN"}
    try:
        from twilio.rest import Client  # type: ignore

        return Client(sid, token), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def twilio_list_messages(limit: int = 20) -> dict[str, Any]:
    client, info = _twilio_client()
    if client is None:
        return info
    try:
        rows = [{"sid": m.sid, "to": m.to, "from": m.from_, "status": m.status,
                 "body": (m.body or "")[:200]}
                for m in client.messages.list(limit=int(limit or 20))]
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "count": len(rows), "messages": rows}


def twilio_send_sms(to: str, body: str, from_: str = "") -> dict[str, Any]:
    to = str(to or "").strip()
    body = str(body or "").strip()
    if not to or not body:
        return {"ok": False, "error": "to and body are required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    client, info = _twilio_client()
    if client is None:
        return info
    sender = (str(from_ or "") or os.getenv("TWILIO_FROM") or "").strip()
    if not sender:
        return {"ok": False, "error": "from_ is required (arg or TWILIO_FROM)"}
    try:
        msg = client.messages.create(to=to, from_=sender, body=body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info["env"], "sid": getattr(msg, "sid", ""),
            "status": getattr(msg, "status", "")}


def vonage_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("VONAGE_API_KEY") or "").strip()
    secret = (os.getenv("VONAGE_API_SECRET") or "").strip()
    sender = (str(from_ or "") or os.getenv("VONAGE_FROM") or "").strip()
    to = str(to or "").strip()
    text = str(text or "").strip()
    if not key or not secret:
        return {"ok": False, "error": "missing credentials: set VONAGE_API_KEY and VONAGE_API_SECRET"}
    if not to or not text or not sender:
        return {"ok": False, "error": "to, text and from_ are required"}
    return {"ok": True, "method": "POST", "url": "https://rest.nexmo.com/sms/json",
            "headers": {"Content-Type": "application/x-www-form-urlencoded"},
            "form": {"api_key": key, "api_secret": secret, "to": to,
                     "from": sender, "text": text},
            "env": gate["env"]}


def vonage_send_sms(to: str, text: str, from_: str = "") -> dict[str, Any]:
    built = vonage_build_request(to, text, from_)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], form=built["form"],
                 require_write=True)


def messagebird_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("MESSAGEBIRD_API_KEY") or "").strip()
    sender = (str(from_ or "") or os.getenv("MESSAGEBIRD_FROM") or "").strip()
    to = str(to or "").strip()
    text = str(text or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set MESSAGEBIRD_API_KEY"}
    if not to or not text:
        return {"ok": False, "error": "to and text are required"}
    return {"ok": True, "method": "POST", "url": "https://rest.messagebird.com/messages",
            "headers": {"Authorization": f"AccessKey {key}", "Content-Type": "application/json"},
            "body": {"recipients": [to], "originator": sender or "MessageBird", "body": text},
            "env": gate["env"]}


def messagebird_send_sms(to: str, text: str, from_: str = "") -> dict[str, Any]:
    built = messagebird_build_request(to, text, from_)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def plivo_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    auth_id = (os.getenv("PLIVO_AUTH_ID") or "").strip()
    token = (os.getenv("PLIVO_AUTH_TOKEN") or "").strip()
    if not auth_id or not token:
        return None, {"ok": False,
                      "error": "missing credentials: set PLIVO_AUTH_ID and PLIVO_AUTH_TOKEN"}
    try:
        import plivo  # type: ignore

        return plivo.RestClient(auth_id, token), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def plivo_send_sms(src: str, dst: str, text: str) -> dict[str, Any]:
    src = str(src or "").strip() or (os.getenv("PLIVO_FROM") or "").strip()
    dst = str(dst or "").strip()
    text = str(text or "").strip()
    if not src or not dst or not text:
        return {"ok": False, "error": "src, dst and text are required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    client, info = plivo_client()
    if client is None:
        return info
    try:
        result = client.messages.create(src=src, dst=dst, text=text)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info["env"], "data": _plain(result)}


def africastalking_build_request(to: str, message: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    username = (os.getenv("AFRICASTALKING_USERNAME") or "").strip()
    key = (os.getenv("AFRICASTALKING_API_KEY") or "").strip()
    to = str(to or "").strip()
    message = str(message or "").strip()
    if not username or not key:
        return {"ok": False,
                "error": "missing credentials: set AFRICASTALKING_USERNAME and AFRICASTALKING_API_KEY"}
    if not to or not message:
        return {"ok": False, "error": "to and message are required"}
    form = {"username": username, "to": to, "message": message}
    if from_:
        form["from"] = str(from_)
    return {"ok": True, "method": "POST",
            "url": "https://api.africastalking.com/version1/messaging",
            "headers": {"apiKey": key, "Accept": "application/json",
                        "Content-Type": "application/x-www-form-urlencoded"},
            "form": form, "env": gate["env"]}


def smpp_status() -> dict[str, Any]:
    """SMPP library availability + config (live needs SMPP server)."""
    try:
        import smpplib  # type: ignore
        available = True
    except Exception:
        available = False
    configured = bool(os.getenv("SMPP_HOST") and os.getenv("SMPP_SYSTEM_ID"))
    return {"ok": True, "available": available, "configured": configured,
            "note": ("SMPP needs an external SMSC host; covered via smpplib presence. "
                     "Live send not implemented (protocol/session heavy) — use provider REST like Twilio/Vonage."),
            "env_optional": ["SMPP_HOST", "SMPP_PORT", "SMPP_SYSTEM_ID", "SMPP_PASSWORD", "SMPP_SENDER"]}


def telnyx_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("TELNYX_API_KEY") or "").strip()
    sender = (str(from_ or "") or os.getenv("TELNYX_FROM") or "").strip()
    to = str(to or "").strip()
    text = str(text or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set TELNYX_API_KEY"}
    if not to or not text or not sender:
        return {"ok": False, "error": "to, text and from_ are required"}
    return {"ok": True, "method": "POST", "url": "https://api.telnyx.com/v2/messages",
            "headers": {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            "body": {"to": to, "from": sender, "text": text}, "env": gate["env"]}


def telnyx_send_sms(to: str, text: str, from_: str = "") -> dict[str, Any]:
    built = telnyx_build_request(to, text, from_)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def bandwidth_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    user = (os.getenv("BANDWIDTH_USERNAME") or "").strip()
    password = (os.getenv("BANDWIDTH_PASSWORD") or "").strip()
    account = (os.getenv("BANDWIDTH_ACCOUNT_ID") or "").strip()
    sender = (str(from_ or "") or os.getenv("BANDWIDTH_FROM") or "").strip()
    if not user or not password or not account:
        return {"ok": False, "error": "missing credentials: set BANDWIDTH_USERNAME, BANDWIDTH_PASSWORD and BANDWIDTH_ACCOUNT_ID"}
    if not to or not text or not sender:
        return {"ok": False, "error": "to, text and from_ are required"}
    return {"ok": True, "method": "POST",
            "url": f"https://messaging.bandwidth.com/api/v2/users/{quote(account)}/messages",
            "auth": (user, password),
            "headers": {"Content-Type": "application/json"},
            "body": {"to": [str(to)], "from": sender, "text": str(text), "applicationId": os.getenv("BANDWIDTH_APPLICATION_ID", "")},
            "env": gate["env"]}


def sinch_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    plan = (os.getenv("SINCH_SERVICE_PLAN_ID") or "").strip()
    token = (os.getenv("SINCH_API_TOKEN") or "").strip()
    if not plan or not token:
        return {"ok": False, "error": "missing credentials: set SINCH_SERVICE_PLAN_ID and SINCH_API_TOKEN"}
    if not to or not text:
        return {"ok": False, "error": "to and text are required"}
    return {"ok": True, "method": "POST",
            "url": f"https://sms.api.sinch.com/xms/v1/{quote(plan)}/batches",
            "headers": {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            "body": {"from": str(from_ or os.getenv("SINCH_FROM", "")), "to": [str(to)], "body": str(text)},
            "env": gate["env"]}


def signalwire_build_request(to: str, text: str, from_: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    space = (os.getenv("SIGNALWIRE_SPACE") or "").strip()
    project = (os.getenv("SIGNALWIRE_PROJECT_ID") or "").strip()
    token = (os.getenv("SIGNALWIRE_TOKEN") or "").strip()
    sender = (str(from_ or "") or os.getenv("SIGNALWIRE_FROM") or "").strip()
    if not space or not project or not token:
        return {"ok": False, "error": "missing credentials: set SIGNALWIRE_SPACE, SIGNALWIRE_PROJECT_ID and SIGNALWIRE_TOKEN"}
    if not to or not text or not sender:
        return {"ok": False, "error": "to, text and from_ are required"}
    return {"ok": True, "method": "POST",
            "url": f"https://{space}.signalwire.com/api/laml/2010-04-01/Accounts/{quote(project)}/Messages.json",
            "auth": (project, token),
            "headers": {"Content-Type": "application/x-www-form-urlencoded"},
            "form": {"To": str(to), "From": sender, "Body": str(text)},
            "env": gate["env"]}


# --------------------------------------------------------------------------- #
# Push / notifications
# --------------------------------------------------------------------------- #
def onesignal_build_request(title: str, message: str, player_ids: list | None = None,
                            include_segments: list | None = None) -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    app_id = (os.getenv("ONESIGNAL_APP_ID") or "").strip()
    key = (os.getenv("ONESIGNAL_REST_API_KEY") or "").strip()
    if not app_id or not key:
        return {"ok": False, "error": "missing credentials: set ONESIGNAL_APP_ID and ONESIGNAL_REST_API_KEY"}
    if not title or not message:
        return {"ok": False, "error": "title and message are required"}
    body: dict[str, Any] = {"app_id": app_id,
                            "headings": {"en": str(title)}, "contents": {"en": str(message)}}
    if player_ids:
        body["include_player_ids"] = [str(p) for p in player_ids]
    else:
        body["included_segments"] = [str(s) for s in (include_segments or ["All"])]
    return {"ok": True, "method": "POST", "url": "https://onesignal.com/api/v1/notifications",
            "headers": {"Authorization": f"Basic {key}", "Content-Type": "application/json"},
            "body": body, "env": gate["env"]}


def onesignal_send(title: str, message: str, player_ids: list | None = None) -> dict[str, Any]:
    built = onesignal_build_request(title, message, player_ids)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def fcm_send(token: str, title: str, body: str, data: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Firebase Cloud Messaging send (needs FIREBASE_CREDENTIALS_FILE)."""
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    cred_file = (os.getenv("FIREBASE_CREDENTIALS_FILE") or "").strip()
    if not cred_file:
        return {"ok": False, "error": "missing credentials: set FIREBASE_CREDENTIALS_FILE"}
    token = str(token or "").strip()
    if not token or not title:
        return {"ok": False, "error": "token and title are required"}
    try:
        import firebase_admin  # type: ignore
        from firebase_admin import credentials, messaging  # type: ignore

        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(cred_file))
        message = messaging.Message(
            token=token,
            notification=messaging.Notification(title=str(title), body=str(body or "")),
            data={str(k): str(v) for k, v in dict(data or {}).items()},
        )
        msg_id = messaging.send(message)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "message_id": str(msg_id)}


def gotify_build_request(title: str, message: str, priority: int = 5) -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    base = (os.getenv("GOTIFY_URL") or "").strip().rstrip("/")
    token = (os.getenv("GOTIFY_APP_TOKEN") or "").strip()
    if not base or not token:
        return {"ok": False, "error": "missing credentials: set GOTIFY_URL and GOTIFY_APP_TOKEN"}
    if not title or not message:
        return {"ok": False, "error": "title and message are required"}
    return {"ok": True, "method": "POST", "url": f"{base}/message?token={quote(token)}",
            "headers": {"Content-Type": "application/json"},
            "body": {"title": str(title), "message": str(message), "priority": int(priority or 5)},
            "env": gate["env"]}


def gotify_send(title: str, message: str, priority: int = 5) -> dict[str, Any]:
    built = gotify_build_request(title, message, priority)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def courier_build_request(to: str, title: str, body: str) -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    token = (os.getenv("COURIER_AUTH_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set COURIER_AUTH_TOKEN"}
    if not to or not title:
        return {"ok": False, "error": "to and title are required"}
    return {"ok": True, "method": "POST", "url": "https://api.courier.com/send",
            "headers": {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            "body": {"message": {"to": {"user_id": str(to)},
                                 "content": {"title": str(title), "body": str(body or "")}}},
            "env": gate["env"]}


def knock_build_request(workflow_key: str, recipients: list | None = None,
                        data: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("KNOCK_API_KEY") or "").strip()
    workflow_key = str(workflow_key or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set KNOCK_API_KEY"}
    if not workflow_key:
        return {"ok": False, "error": "workflow_key is required"}
    return {"ok": True, "method": "POST",
            "url": f"https://api.knock.app/v1/workflows/{quote(workflow_key)}/trigger",
            "headers": {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            "body": {"recipients": [str(r) for r in (recipients or [])],
                     "data": dict(data or {})},
            "env": gate["env"]}


# --------------------------------------------------------------------------- #
# Email
# --------------------------------------------------------------------------- #
def resend_build_params(from_: str, to: str, subject: str, html: str = "",
                        text: str = "") -> dict[str, Any]:
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    params: dict[str, Any] = {"from": str(from_), "to": [str(to)], "subject": str(subject)}
    if html:
        params["html"] = str(html)
    if text:
        params["text"] = str(text)
    return {"ok": True, "params": params}


def resend_send(from_: str, to: str, subject: str, html: str = "",
                text: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("RESEND_API_KEY") or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set RESEND_API_KEY"}
    built = resend_build_params(from_, to, subject, html, text)
    if not built.get("ok"):
        return built
    try:
        import resend  # type: ignore

        resend.api_key = key
        result = resend.Emails.send(built["params"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "data": _plain(result)}


def sendgrid_build_mail(from_: str, to: str, subject: str, html: str = "",
                        text: str = "") -> dict[str, Any]:
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    try:
        from sendgrid.helpers.mail import Mail  # type: ignore

        mail = Mail(from_email=str(from_), to_emails=str(to), subject=str(subject),
                    html_content=str(html) if html else None,
                    plain_text_content=str(text) if text else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "mail": mail}


def sendgrid_send(from_: str, to: str, subject: str, html: str = "",
                  text: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("SENDGRID_API_KEY") or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set SENDGRID_API_KEY"}
    built = sendgrid_build_mail(from_, to, subject, html, text)
    if not built.get("ok"):
        return built
    try:
        from sendgrid import SendGridAPIClient  # type: ignore

        sg = SendGridAPIClient(key)
        response = sg.send(built["mail"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"],
            "status": getattr(response, "status_code", None)}


def mailgun_build_request(from_: str, to: str, subject: str, text: str = "",
                          html: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("MAILGUN_API_KEY") or "").strip()
    domain = (os.getenv("MAILGUN_DOMAIN") or "").strip()
    if not key or not domain:
        return {"ok": False, "error": "missing credentials: set MAILGUN_API_KEY and MAILGUN_DOMAIN"}
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    form: dict[str, Any] = {"from": str(from_), "to": str(to), "subject": str(subject)}
    if text:
        form["text"] = str(text)
    if html:
        form["html"] = str(html)
    return {"ok": True, "method": "POST",
            "url": f"https://api.mailgun.net/v3/{quote(domain)}/messages",
            "auth": ("api", key),
            "headers": {"Content-Type": "application/x-www-form-urlencoded"},
            "form": form, "env": gate["env"]}


def mailgun_send(from_: str, to: str, subject: str, text: str = "",
                 html: str = "") -> dict[str, Any]:
    built = mailgun_build_request(from_, to, subject, text, html)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], auth=built["auth"],
                 form=built["form"], require_write=True)


def postmark_build_request(from_: str, to: str, subject: str, text: str = "",
                           html: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    token = (os.getenv("POSTMARK_SERVER_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set POSTMARK_SERVER_TOKEN"}
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    body = {"From": str(from_), "To": str(to), "Subject": str(subject)}
    if text:
        body["TextBody"] = str(text)
    if html:
        body["HtmlBody"] = str(html)
    return {"ok": True, "method": "POST", "url": "https://api.postmarkapp.com/email",
            "headers": {"X-Postmark-Server-Token": token, "Content-Type": "application/json",
                        "Accept": "application/json"},
            "body": body, "env": gate["env"]}


def postmark_send(from_: str, to: str, subject: str, text: str = "",
                  html: str = "") -> dict[str, Any]:
    built = postmark_build_request(from_, to, subject, text, html)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def brevo_build_request(from_: str, to: str, subject: str, html: str = "",
                        text: str = "") -> dict[str, Any]:
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    key = (os.getenv("BREVO_API_KEY") or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set BREVO_API_KEY"}
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    body: dict[str, Any] = {"sender": {"email": str(from_)}, "to": [{"email": str(to)}],
                            "subject": str(subject)}
    if html:
        body["htmlContent"] = str(html)
    if text:
        body["textContent"] = str(text)
    return {"ok": True, "method": "POST", "url": "https://api.brevo.com/v3/smtp/email",
            "headers": {"api-key": key, "Content-Type": "application/json",
                        "Accept": "application/json"},
            "body": body, "env": gate["env"]}


def brevo_send(from_: str, to: str, subject: str, html: str = "",
               text: str = "") -> dict[str, Any]:
    built = brevo_build_request(from_, to, subject, html, text)
    if not built.get("ok"):
        return built
    return _http("POST", built["url"], headers=built["headers"], json_body=built["body"],
                 require_write=True)


def mailchimp_client() -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    key = (os.getenv("MAILCHIMP_API_KEY") or "").strip()
    server = (os.getenv("MAILCHIMP_SERVER_PREFIX") or "").strip()
    if not key or not server:
        return None, {"ok": False,
                      "error": "missing credentials: set MAILCHIMP_API_KEY and MAILCHIMP_SERVER_PREFIX"}
    try:
        import mailchimp_marketing as mc  # type: ignore

        client = mc.Client()
        client.set_config({"api_key": key, "server": server})
        return client, {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mailchimp_list_audiences() -> dict[str, Any]:
    client, info = mailchimp_client()
    if client is None:
        return info
    try:
        result = client.lists.get_all_lists()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "data": _plain(result)}


def klaviyo_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    key = (os.getenv("KLAVIYO_API_KEY") or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set KLAVIYO_API_KEY"}
    p = str(path or "").strip().lstrip("/")
    if not p:
        return {"ok": False, "error": "path is required"}
    url = "https://a.klaviyo.com/api/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "method": "GET", "url": url,
            "headers": {"Authorization": f"Klaviyo-API-Key {key}",
                        "revision": "2024-10-15",
                        "Accept": "application/vnd.api+json"}}


def klaviyo_list_profiles(page_size: int = 20) -> dict[str, Any]:
    built = klaviyo_build_request("profiles", {"page[size]": int(page_size or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def smtp_send(from_: str, to: str, subject: str, text: str = "",
              html: str = "") -> dict[str, Any]:
    """Plain SMTP send via smtplib (env: SMTP_HOST/PORT/USER/PASSWORD/FROM)."""
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    host = (os.getenv("SMTP_HOST") or "").strip()
    if not host:
        return {"ok": False, "error": "missing credentials: set SMTP_HOST"}
    from_ = str(from_ or os.getenv("SMTP_FROM") or os.getenv("SMTP_USER") or "").strip()
    if not from_ or not to or not subject:
        return {"ok": False, "error": "from_, to and subject are required"}
    try:
        msg = EmailMessage()
        msg["From"] = from_
        msg["To"] = str(to)
        msg["Subject"] = str(subject)
        msg.set_content(str(text or ""))
        if html:
            msg.add_alternative(str(html), subtype="html")
        port = int(os.getenv("SMTP_PORT") or 587)
        use_tls = (os.getenv("SMTP_USE_TLS") or "1") == "1"
        with smtplib.SMTP(host, port, timeout=30) as server:
            if use_tls:
                server.starttls()
            user = (os.getenv("SMTP_USER") or "").strip()
            password = os.getenv("SMTP_PASSWORD") or ""
            if user:
                server.login(user, password)
            server.send_message(msg)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": gate["env"], "to": str(to)}


# --------------------------------------------------------------------------- #
# Helpdesk (clean-room)
# --------------------------------------------------------------------------- #
def zendesk_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    sub = (os.getenv("ZENDESK_SUBDOMAIN") or "").strip()
    email = (os.getenv("ZENDESK_EMAIL") or "").strip()
    token = (os.getenv("ZENDESK_API_TOKEN") or "").strip()
    if not sub or not email or not token:
        return {"ok": False, "error": "missing credentials: set ZENDESK_SUBDOMAIN, ZENDESK_EMAIL and ZENDESK_API_TOKEN"}
    p = str(path or "").strip().lstrip("/")
    url = f"https://{sub}.zendesk.com/api/v2/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url, "auth": (f"{email}/token", token),
            "headers": {"Accept": "application/json"}}


def zendesk_list_tickets(per_page: int = 20) -> dict[str, Any]:
    built = zendesk_build_request("tickets.json", {"per_page": int(per_page or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def freshdesk_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    domain = (os.getenv("FRESHDESK_DOMAIN") or "").strip()
    key = (os.getenv("FRESHDESK_API_KEY") or "").strip()
    if not domain or not key:
        return {"ok": False, "error": "missing credentials: set FRESHDESK_DOMAIN and FRESHDESK_API_KEY"}
    p = str(path or "").strip().lstrip("/")
    if not domain.startswith("http"):
        base = f"https://{domain}.freshdesk.com/api/v2/"
    else:
        base = domain.rstrip("/") + "/api/v2/"
    url = base + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url, "auth": (key, "X"),
            "headers": {"Accept": "application/json"}}


def freshdesk_list_tickets(per_page: int = 20) -> dict[str, Any]:
    built = freshdesk_build_request("tickets", {"per_page": int(per_page or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def helpscout_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    token = (os.getenv("HELPSCOUT_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set HELPSCOUT_ACCESS_TOKEN"}
    p = str(path or "").strip().lstrip("/")
    url = "https://api.helpscout.net/v2/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url,
            "headers": {"Authorization": f"Bearer {token}", "Accept": "application/json"}}


def helpscout_list_conversations(limit: int = 20) -> dict[str, Any]:
    built = helpscout_build_request("conversations", {"perPage": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def gorgias_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    domain = (os.getenv("GORGIAS_DOMAIN") or "").strip()
    email = (os.getenv("GORGIAS_EMAIL") or "").strip()
    key = (os.getenv("GORGIAS_API_KEY") or "").strip()
    if not domain or not email or not key:
        return {"ok": False, "error": "missing credentials: set GORGIAS_DOMAIN, GORGIAS_EMAIL and GORGIAS_API_KEY"}
    p = str(path or "").strip().lstrip("/")
    url = f"https://{domain}.gorgias.com/api/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url, "auth": (email, key),
            "headers": {"Accept": "application/json"}}


def gorgias_list_tickets(limit: int = 20) -> dict[str, Any]:
    built = gorgias_build_request("tickets", {"limit": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def intercom_build_request(path: str, method: str = "GET",
                           params: Mapping[str, Any] | None = None,
                           body: Any = None) -> dict[str, Any]:
    token = (os.getenv("INTERCOM_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set INTERCOM_ACCESS_TOKEN"}
    p = str(path or "").strip().lstrip("/")
    url = "https://api.intercom.io/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json",
               "Intercom-Version": "2.11"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    return {"ok": True, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "body": body}


def intercom_list_contacts(per_page: int = 20) -> dict[str, Any]:
    built = intercom_build_request("contacts", "GET", {"per_page": int(per_page or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def ringcentral_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    token = (os.getenv("RINGCENTRAL_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "missing credentials: set RINGCENTRAL_ACCESS_TOKEN"}
    server = (os.getenv("RINGCENTRAL_SERVER") or "https://platform.ringcentral.com").rstrip("/")
    p = str(path or "").strip().lstrip("/")
    url = f"{server}/restapi/v1.0/" + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url,
            "headers": {"Authorization": f"Bearer {token}", "Accept": "application/json"}}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def messaging_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS email / SMS / push / helpdesk platforms",
        "rows": {
            "699": "Twilio (SDK)", "700": "Vonage REST", "701": "MessageBird REST",
            "702": "Plivo (SDK)", "703": "Africa's Talking REST", "704": "SMPP (smpplib presence)",
            "705": "OneSignal REST", "706": "Firebase FCM (SDK)", "707": "Gotify REST",
            "711": "Courier REST", "712": "Knock REST", "714": "Resend (SDK)",
            "715": "Postmark REST", "716": "SendGrid (SDK)", "717": "Mailgun REST",
            "720": "Mailchimp (SDK)", "721": "Klaviyo REST", "722": "Brevo REST",
            "730": "Intercom REST", "731": "Zendesk REST", "732": "Freshdesk REST",
            "733": "Help Scout REST", "734": "Gorgias REST", "738": "RingCentral REST",
            "743": "Sinch REST", "745": "Bandwidth REST", "746": "Telnyx REST",
            "747": "SignalWire REST",
        },
        "available": is_messaging_available(),
        "default_env": "sandbox",
        "live_gate": "MESSAGING_ENV=production + MESSAGING_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "MESSAGING_ALLOW_WRITE=1",
        "capabilities": [
            "is_messaging_available", "messaging_config_summary",
            "twilio_list_messages", "twilio_send_sms",
            "vonage_build_request", "vonage_send_sms",
            "messagebird_build_request", "messagebird_send_sms",
            "plivo_send_sms", "africastalking_build_request", "smpp_status",
            "telnyx_build_request", "telnyx_send_sms",
            "bandwidth_build_request", "sinch_build_request", "signalwire_build_request",
            "onesignal_build_request", "onesignal_send", "fcm_send",
            "gotify_build_request", "gotify_send",
            "courier_build_request", "knock_build_request",
            "resend_build_params", "resend_send",
            "sendgrid_build_mail", "sendgrid_send",
            "mailgun_build_request", "mailgun_send",
            "postmark_build_request", "postmark_send",
            "brevo_build_request", "brevo_send",
            "mailchimp_list_audiences", "klaviyo_build_request", "klaviyo_list_profiles",
            "smtp_send",
            "zendesk_build_request", "zendesk_list_tickets",
            "freshdesk_build_request", "freshdesk_list_tickets",
            "helpscout_build_request", "helpscout_list_conversations",
            "gorgias_build_request", "gorgias_list_tickets",
            "intercom_build_request", "intercom_list_contacts",
            "ringcentral_build_request",
        ],
    }


__all__ = [
    "is_messaging_available", "messaging_config_summary", "messaging_get_info",
    "twilio_list_messages", "twilio_send_sms",
    "vonage_build_request", "vonage_send_sms",
    "messagebird_build_request", "messagebird_send_sms",
    "plivo_client", "plivo_send_sms", "africastalking_build_request", "smpp_status",
    "telnyx_build_request", "telnyx_send_sms",
    "bandwidth_build_request", "sinch_build_request", "signalwire_build_request",
    "onesignal_build_request", "onesignal_send", "fcm_send",
    "gotify_build_request", "gotify_send",
    "courier_build_request", "knock_build_request",
    "resend_build_params", "resend_send",
    "sendgrid_build_mail", "sendgrid_send",
    "mailgun_build_request", "mailgun_send",
    "postmark_build_request", "postmark_send",
    "brevo_build_request", "brevo_send",
    "mailchimp_client", "mailchimp_list_audiences",
    "klaviyo_build_request", "klaviyo_list_profiles", "smtp_send",
    "zendesk_build_request", "zendesk_list_tickets",
    "freshdesk_build_request", "freshdesk_list_tickets",
    "helpscout_build_request", "helpscout_list_conversations",
    "gorgias_build_request", "gorgias_list_tickets",
    "intercom_build_request", "intercom_list_contacts",
    "ringcentral_build_request",
]
