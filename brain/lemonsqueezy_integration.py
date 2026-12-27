"""Lemon Squeezy integration for OKTIMAS — native REST client (API v1).

Facts verified from the official JS SDK (MIT, 2026-12-19):
* Repo   : https://github.com/lmsqueezy/lemonsqueezy.js
* Base   : https://api.lemonsqueezy.com          (paths: /v1/...)
* Headers: Accept: application/vnd.api+json
           Content-Type: application/vnd.api+json
           Authorization: Bearer <API_KEY>
* Webhook: HMAC-SHA256(raw_body, signing_secret) hex in ``X-Signature`` header.

No official Python SDK exists (official JS SDK + Swift lib only), so this is a
clean-room native httpx client built from the documented API shape.

Safety
------
* Import never blocked; missing creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``LEMONSQUEEZY_ENV=sandbox`` — LMS test mode uses the same
  API host with a test-mode API key). Production double-gated:
  ``LEMONSQUEEZY_ENV=production`` + ``LEMONSQUEEZY_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PATCH/DELETE) require ``LEMONSQUEEZY_ALLOW_WRITE=1``.
* API key only from env ``LEMONSQUEEZY_API_KEY``; never logged.

Attribution: API facts from lmsqueezy/lemonsqueezy.js (MIT, Copyright Lemon
Squeezy). No code copied.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.lemonsqueezy")

_REPO_URL = "https://github.com/lmsqueezy/lemonsqueezy.js"
_LICENSE = "MIT"
_BASE = "https://api.lemonsqueezy.com"
_JSONAPI = "application/vnd.api+json"
_ENV_KEYS = ("LEMONSQUEEZY_API_KEY", "LEMONSQUEEZY_ENV",
             "LEMONSQUEEZY_ALLOW_LIVE", "LEMONSQUEEZY_ALLOW_WRITE",
             "LEMONSQUEEZY_SIGNING_SECRET")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_lemonsqueezy_available() -> bool:
    return _httpx() is not None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("LEMONSQUEEZY_ENV") or "sandbox").strip().lower()
    api_key = (os.getenv("LEMONSQUEEZY_API_KEY") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "LEMONSQUEEZY_ENV must be 'sandbox' or 'production', got %r" % env}
    if not api_key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set LEMONSQUEEZY_API_KEY"}
    if env == "production" and os.getenv("LEMONSQUEEZY_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production Lemon Squeezy refused: set "
                          "LEMONSQUEEZY_ALLOW_LIVE=1 (Tier 3)")}
    if require_write and os.getenv("LEMONSQUEEZY_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set LEMONSQUEEZY_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "api_key": api_key}


def lemonsqueezy_config_summary() -> dict[str, Any]:
    env = (os.getenv("LEMONSQUEEZY_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": _BASE,
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("LEMONSQUEEZY_API_KEY")),
        "signing_secret_present": bool(os.getenv("LEMONSQUEEZY_SIGNING_SECRET")),
        "live_gate": "LEMONSQUEEZY_ALLOW_LIVE=1",
        "write_gate": "LEMONSQUEEZY_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def lemonsqueezy_verify_signature(body: Any, signature: str,
                                  signing_secret: str = "") -> dict[str, Any]:
    """Verify ``X-Signature`` = hex(HMAC-SHA256(raw_body, signing_secret))."""
    secret = str(signing_secret or os.getenv("LEMONSQUEEZY_SIGNING_SECRET") or "").strip()
    if not secret:
        return {"ok": False, "verified": False,
                "error": "signing secret required (arg or LEMONSQUEEZY_SIGNING_SECRET)"}
    if not signature:
        return {"ok": False, "verified": False, "error": "signature is required"}
    raw = body if isinstance(body, (str, bytes)) else json.dumps(body, separators=(",", ":"))
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    expected = hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()
    valid = hmac.compare_digest(expected, str(signature).strip().lower())
    return {"ok": True, "verified": valid,
            **({} if valid else {"error": "signature mismatch"})}


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
def _request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
             body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state(require_write=require_write or method in ("POST", "PATCH", "DELETE"))
    if not state.get("ok"):
        return dict(state)
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    url = _BASE + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {
        "Accept": _JSONAPI,
        "Content-Type": _JSONAPI,
        "Authorization": f"Bearer {state['api_key']}",
    }
    payload = None
    if body is not None:
        payload = body if isinstance(body, str) else json.dumps(body)
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=headers, content=payload)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": state["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def lemonsqueezy_get_me() -> dict[str, Any]:
    return _request("GET", "/v1/users/me")


def lemonsqueezy_list_stores() -> dict[str, Any]:
    return _request("GET", "/v1/stores")


def lemonsqueezy_list_customers(store_id: str = "", email: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {}
    if store_id:
        params["filter[store_id]"] = str(store_id)
    if email:
        params["filter[email]"] = str(email)
    return _request("GET", "/v1/customers", params=params or None)


def lemonsqueezy_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _request("GET", f"/v1/customers/{customer_id}")


def lemonsqueezy_list_products(store_id: str = "") -> dict[str, Any]:
    params = {"filter[store_id]": str(store_id)} if store_id else None
    return _request("GET", "/v1/products", params=params)


def lemonsqueezy_list_variants(product_id: str = "") -> dict[str, Any]:
    params = {"filter[product_id]": str(product_id)} if product_id else None
    return _request("GET", "/v1/variants", params=params)


def lemonsqueezy_list_orders(store_id: str = "", status: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {}
    if store_id:
        params["filter[store_id]"] = str(store_id)
    if status:
        params["filter[status]"] = str(status)
    return _request("GET", "/v1/orders", params=params or None)


def lemonsqueezy_list_subscriptions(store_id: str = "", status: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {}
    if store_id:
        params["filter[store_id]"] = str(store_id)
    if status:
        params["filter[status]"] = str(status)
    return _request("GET", "/v1/subscriptions", params=params or None)


def lemonsqueezy_get_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _request("GET", f"/v1/subscriptions/{subscription_id}")


def lemonsqueezy_list_license_keys(store_id: str = "") -> dict[str, Any]:
    params = {"filter[store_id]": str(store_id)} if store_id else None
    return _request("GET", "/v1/license-keys", params=params)


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def lemonsqueezy_create_checkout(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _request("POST", "/v1/checkouts", body=dict(payload), require_write=True)


def lemonsqueezy_update_subscription(subscription_id: str,
                                     attributes: Mapping[str, Any]) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    if not isinstance(attributes, Mapping):
        return {"ok": False, "error": "attributes must be a mapping"}
    body = {"data": {"type": "subscriptions", "id": subscription_id,
                     "attributes": dict(attributes)}}
    return _request("PATCH", f"/v1/subscriptions/{subscription_id}", body=body,
                    require_write=True)


def lemonsqueezy_cancel_subscription(subscription_id: str) -> dict[str, Any]:
    return lemonsqueezy_update_subscription(subscription_id, {"cancelled": True})


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def lemonsqueezy_get_info() -> dict[str, Any]:
    return {
        "name": "Lemon Squeezy",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_lemonsqueezy_available(),
        "base_url": _BASE,
        "note": "No official Python SDK (official JS SDK + Swift); native REST client.",
        "env_required": ["LEMONSQUEEZY_API_KEY"],
        "env_present": {
            "LEMONSQUEEZY_API_KEY": bool(os.getenv("LEMONSQUEEZY_API_KEY")),
            "LEMONSQUEEZY_SIGNING_SECRET": bool(os.getenv("LEMONSQUEEZY_SIGNING_SECRET")),
        },
        "default_env": "sandbox",
        "live_gate": "LEMONSQUEEZY_ENV=production + LEMONSQUEEZY_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "LEMONSQUEEZY_ALLOW_WRITE=1",
        "capabilities": [
            "is_lemonsqueezy_available",
            "lemonsqueezy_config_summary",
            "lemonsqueezy_verify_signature",
            "lemonsqueezy_get_me",
            "lemonsqueezy_list_stores",
            "lemonsqueezy_list_customers",
            "lemonsqueezy_get_customer",
            "lemonsqueezy_list_products",
            "lemonsqueezy_list_variants",
            "lemonsqueezy_list_orders",
            "lemonsqueezy_list_subscriptions",
            "lemonsqueezy_get_subscription",
            "lemonsqueezy_list_license_keys",
            "lemonsqueezy_create_checkout",
            "lemonsqueezy_update_subscription",
            "lemonsqueezy_cancel_subscription",
        ],
    }


__all__ = [
    "is_lemonsqueezy_available",
    "lemonsqueezy_get_info",
    "lemonsqueezy_config_summary",
    "lemonsqueezy_verify_signature",
    "lemonsqueezy_get_me",
    "lemonsqueezy_list_stores",
    "lemonsqueezy_list_customers",
    "lemonsqueezy_get_customer",
    "lemonsqueezy_list_products",
    "lemonsqueezy_list_variants",
    "lemonsqueezy_list_orders",
    "lemonsqueezy_list_subscriptions",
    "lemonsqueezy_get_subscription",
    "lemonsqueezy_list_license_keys",
    "lemonsqueezy_create_checkout",
    "lemonsqueezy_update_subscription",
    "lemonsqueezy_cancel_subscription",
]
