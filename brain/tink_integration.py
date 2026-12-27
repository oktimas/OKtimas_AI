"""Tink integration for OKTIMAS — real Open Banking (AIS/PIS) telephone client.

Facts verified from Tink's official MIT example (2026-12-10):
* Repo    : https://github.com/tink-ab/tink-link-web-payment-example
* API base: https://api.tink.com/
* OAuth2  : POST /api/v1/oauth/token
            form: client_id, client_secret, grant_type=client_credentials, scope
* Payments: POST /api/v1/payments/requests
            GET  /api/v1/payments/requests/{requestId}/transfers
* Tink Link: hosted auth flow (link.tink.com) — URL builder below.

No official Tink Python SDK exists (iOS/Android Link SDKs + web examples only),
so this is a clean-room native client from documented protocol facts.

Safety
------
* Import never blocked; missing package/creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Client tokens are cached in memory only (never on disk, never logged).
* Sandbox/test is the default (``TINK_ENV=sandbox``). Production is
  double-gated: ``TINK_ENV=production`` + ``TINK_ALLOW_LIVE=1``.
* Payment requests in production additionally require
  ``TINK_ALLOW_PAYMENTS=1`` (Tier 3 real money rail).
* Secrets only from env: ``TINK_CLIENT_ID``, ``TINK_CLIENT_SECRET``.

Attribution: protocol facts from Tink public examples/docs (MIT example repo);
no source code copied. Tink is a trademark of Tink AB.
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.tink")

_API_URL = "https://api.tink.com"
_LINK_URL = "https://link.tink.com/1.0/transactions/connect-accounts"
_ENV_KEYS = ("TINK_CLIENT_ID", "TINK_CLIENT_SECRET", "TINK_ENV",
             "TINK_ALLOW_LIVE", "TINK_ALLOW_PAYMENTS")

_TOKEN_CACHE: dict[str, dict[str, Any]] = {}


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_tink_available() -> bool:
    """True when httpx is importable (no credentials needed)."""
    return _httpx() is not None


def tink_config_summary() -> dict[str, Any]:
    env = (os.getenv("TINK_ENV") or "sandbox").strip().lower()
    return {
        "env": env,
        "api_url": _API_URL,
        "link_url": _LINK_URL,
        "client_id_present": bool(os.getenv("TINK_CLIENT_ID")),
        "client_secret_present": bool(os.getenv("TINK_CLIENT_SECRET")),
        "live_gate": "TINK_ALLOW_LIVE=1",
        "payments_gate": "TINK_ALLOW_PAYMENTS=1",
        "ready": bool(_env_state().get("ok")),
        "error": _env_state().get("error", ""),
    }


def _env_state(require_payments: bool = False) -> dict[str, Any]:
    env = (os.getenv("TINK_ENV") or "sandbox").strip().lower()
    client_id = (os.getenv("TINK_CLIENT_ID") or "").strip()
    secret = (os.getenv("TINK_CLIENT_SECRET") or "").strip()

    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "TINK_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not secret:
        return {"ok": False, "env": env,
                "error": "missing credentials: set TINK_CLIENT_ID and TINK_CLIENT_SECRET"}
    if env == "production" and os.getenv("TINK_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production Tink refused: set TINK_ALLOW_LIVE=1 "
                          "(Tier 3 live banking gate; sandbox is the default)")}
    if require_payments and env == "production" and os.getenv("TINK_ALLOW_PAYMENTS") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production payments refused: set TINK_ALLOW_PAYMENTS=1"}
    return {"ok": True, "env": env, "client_id": client_id, "secret": secret}


# --------------------------------------------------------------------------- #
# HTTP plumbing
# --------------------------------------------------------------------------- #
def _request(method: str, url: str, *, headers: Mapping[str, str] | None = None,
             data: Mapping[str, Any] | None = None, json_body: Any = None) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      data=dict(data or {}), json=json_body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        payload: Any = response.json()
    except Exception:
        payload = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "data": payload}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# OAuth2 client credentials (memory-cached token)
# --------------------------------------------------------------------------- #
def tink_get_access_token(scope: str = "payment:read,payment:write") -> dict[str, Any]:
    """Client-credentials token (cached in memory until ~30s before expiry)."""
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    scope = str(scope or "payment:read,payment:write").strip()
    cached = _TOKEN_CACHE.get(scope)
    if cached and cached.get("expires_at", 0) > time.time() + 30:
        return {"ok": True, "env": state["env"], "access_token": cached["access_token"],
                "expires_in": int(cached["expires_at"] - time.time()), "cached": True}

    out = _request("POST", _API_URL + "/api/v1/oauth/token", data={
        "client_id": state["client_id"],
        "client_secret": state["secret"],
        "grant_type": "client_credentials",
        "scope": scope,
    }, headers={"Content-Type": "application/x-www-form-urlencoded; charset=utf-8"})
    if not out.get("ok"):
        return out
    payload = out.get("data") or {}
    token = payload.get("access_token")
    if not token:
        return {"ok": False, "error": "no access_token in Tink response", "status": out.get("status")}
    expires_in = int(payload.get("expires_in") or 3600)
    _TOKEN_CACHE[scope] = {"access_token": token,
                           "expires_at": time.time() + expires_in}
    return {"ok": True, "env": state["env"], "access_token": token,
            "expires_in": expires_in, "cached": False}


def tink_clear_token_cache() -> dict[str, Any]:
    _TOKEN_CACHE.clear()
    return {"ok": True, "cleared": True}


# --------------------------------------------------------------------------- #
# Tink Link (hosted auth) URL builder
# --------------------------------------------------------------------------- #
def tink_link_url(redirect_uri: str = "", client_id: str = "", market: str = "SE",
                  locale: str = "en_US", state: str = "") -> dict[str, Any]:
    """Build a Tink Link connect-accounts URL (pure, offline)."""
    client_id = (client_id or os.getenv("TINK_CLIENT_ID") or "").strip()
    redirect_uri = str(redirect_uri or "").strip()
    if not client_id:
        return {"ok": False, "error": "client_id required (arg or TINK_CLIENT_ID)"}
    if not redirect_uri:
        return {"ok": False, "error": "redirect_uri is required"}
    query = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "market": str(market or "SE"),
        "locale": str(locale or "en_US"),
    }
    if state:
        query["state"] = str(state)
    return {"ok": True, "url": _LINK_URL + "?" + urlencode(query),
            "market": query["market"], "locale": query["locale"]}


# --------------------------------------------------------------------------- #
# Payments (Tier 3)
# --------------------------------------------------------------------------- #
def tink_create_payment_request(payment: Mapping[str, Any],
                                scope: str = "payment:read,payment:write") -> dict[str, Any]:
    """Create a payment request (sandbox allowed; production needs extra gate)."""
    if not isinstance(payment, Mapping):
        return {"ok": False, "error": "payment must be a mapping"}
    state = _env_state(require_payments=True)
    if not state.get("ok"):
        return dict(state)
    token = tink_get_access_token(scope)
    if not token.get("ok"):
        return token
    return _request("POST", _API_URL + "/api/v1/payments/requests", json_body=payment,
                    headers={"Authorization": f"Bearer {token['access_token']}",
                             "Content-Type": "application/json; charset=utf-8"})


def tink_get_transfers(request_id: str, scope: str = "payment:read,payment:write") -> dict[str, Any]:
    request_id = str(request_id or "").strip()
    if not request_id:
        return {"ok": False, "error": "request_id is required"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    token = tink_get_access_token(scope)
    if not token.get("ok"):
        return token
    return _request("GET", _API_URL + f"/api/v1/payments/requests/{request_id}/transfers",
                    headers={"Authorization": f"Bearer {token['access_token']}",
                             "Content-Type": "application/json;"})


# --------------------------------------------------------------------------- #
# generic API call (documented endpoints kebhi bhi)
# --------------------------------------------------------------------------- #
def tink_api_get(path: str, access_token: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    token = str(access_token or "").strip()
    path = str(path or "").strip()
    if not token:
        return {"ok": False, "error": "access_token is required"}
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    url = _API_URL + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return _request("GET", url, headers={"Authorization": f"Bearer {token}"})


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def tink_get_info() -> dict[str, Any]:
    return {
        "name": "Tink",
        "repo": "https://github.com/tink-ab/tink-link-web-payment-example",
        "license": "MIT (example repo; protocol facts only, no code copied)",
        "api_url": _API_URL,
        "link_url": _LINK_URL,
        "available": is_tink_available(),
        "env_required": ["TINK_CLIENT_ID", "TINK_CLIENT_SECRET"],
        "env_present": {
            "TINK_CLIENT_ID": bool(os.getenv("TINK_CLIENT_ID")),
            "TINK_CLIENT_SECRET": bool(os.getenv("TINK_CLIENT_SECRET")),
        },
        "default_env": "sandbox",
        "live_gate": "TINK_ENV=production + TINK_ALLOW_LIVE=1 (Tier 3)",
        "payments_gate": "production payments need TINK_ALLOW_PAYMENTS=1",
        "capabilities": [
            "is_tink_available",
            "tink_config_summary",
            "tink_link_url",
            "tink_get_access_token",
            "tink_clear_token_cache",
            "tink_create_payment_request",
            "tink_get_transfers",
            "tink_api_get",
        ],
    }


__all__ = [
    "is_tink_available",
    "tink_get_info",
    "tink_config_summary",
    "tink_link_url",
    "tink_get_access_token",
    "tink_clear_token_cache",
    "tink_create_payment_request",
    "tink_get_transfers",
    "tink_api_get",
]
