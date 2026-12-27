"""Visa integration for OKTIMAS — Visa Developer Platform (VDP) + Visa Direct.

Facts verified from Visa's official MIT repo (2026-12-18):
* Repo   : https://github.com/visa/ai — packages/api-client (MIT)
* X-Pay-Token (src/x-pay-token.ts):
    token = "xv2:{timestamp}:{hex(HMAC_SHA256(sharedSecret, preHash))}"
    preHash = timestamp + resourcePath + queryParams + requestBody
    resourcePath = pathname minus leading "/vdp/" or "/vacp/" (then leading "/")
    queryParams  = URL search without leading "?"
* VDP config env (src/config.ts): VISA_API_BASE_URL, VISA_VDP_API_KEY,
  VISA_VDP_API_KEY_SS; mutual TLS adds VISA_VDP_USER_ID, VISA_VDP_PASSWORD,
  VISA_VDP_CLIENT_CERT_PATH, VISA_VDP_PRIVATE_KEY_PATH (+ optional CA).
* Connectivity endpoint: GET /vdp/helloworld (verified in source).
* Visa Direct push funds endpoint (Visa Direct docs, not in this repo):
  POST /visadirect/fundstransfer/v1/pushfundstransactions

MLE (Message Level Encryption) is documented in visa/ai (`src/mle.ts`,
RSA-OAEP-256 + A128GCM JWE) but requires `node-jose`/`jwcrypto`; this
environment only has `cryptography`, so MLE is not implemented yet — honest
limit, not a silent no-op.

Safety
------
* Import never blocked; missing creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default. Production double-gated:
  ``VISA_ENV=production`` + ``VISA_ALLOW_LIVE=1`` (Tier 3).
* Money movement requires ``VISA_ALLOW_PAYMENTS=1`` (Tier 3).
* Secrets only from env; never logged/returned.

Attribution: protocol facts from visa/ai — MIT, Copyright Visa.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import time
import uuid
from typing import Any, Mapping
from urllib.parse import urlencode, urlsplit

_logger = logging.getLogger("oktimas.visa")

_REPO_URL = "https://github.com/visa/ai"
_LICENSE = "MIT"
_DEFAULT_BASE = "https://sandbox.api.visa.com"
_HOSTS = {"sandbox": _DEFAULT_BASE, "production": "https://api.visa.com"}
_ENV_KEYS = ("VISA_API_BASE_URL", "VISA_VDP_API_KEY", "VISA_VDP_API_KEY_SS",
             "VISA_ENV", "VISA_ALLOW_LIVE", "VISA_ALLOW_PAYMENTS",
             "VISA_VDP_USER_ID", "VISA_VDP_PASSWORD",
             "VISA_VDP_CLIENT_CERT_PATH", "VISA_VDP_PRIVATE_KEY_PATH",
             "VISA_VDP_CA_CERT_PATH")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_visa_available() -> bool:
    return _httpx() is not None


def _base_url(env: str) -> str:
    override = (os.getenv("VISA_API_BASE_URL") or "").strip()
    if override:
        return override.rstrip("/")
    return _HOSTS.get(env, _DEFAULT_BASE)


def _env_state(require_payments: bool = False) -> dict[str, Any]:
    env = (os.getenv("VISA_ENV") or "sandbox").strip().lower()
    api_key = (os.getenv("VISA_VDP_API_KEY") or "").strip()
    shared_secret = (os.getenv("VISA_VDP_API_KEY_SS") or "").strip()

    if env not in _HOSTS:
        return {"ok": False, "env": env,
                "error": "VISA_ENV must be 'sandbox' or 'production', got %r" % env}
    if not api_key or not shared_secret:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set VISA_VDP_API_KEY and "
                          "VISA_VDP_API_KEY_SS")}
    if env == "production" and os.getenv("VISA_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Visa refused: set VISA_ALLOW_LIVE=1 (Tier 3)"}
    if require_payments and os.getenv("VISA_ALLOW_PAYMENTS") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "payments refused: set VISA_ALLOW_PAYMENTS=1 (Tier 3 money rail)"}
    return {"ok": True, "env": env, "api_key": api_key, "shared_secret": shared_secret}


def visa_config_summary() -> dict[str, Any]:
    env = (os.getenv("VISA_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": _base_url(env if env in _HOSTS else "sandbox"),
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("VISA_VDP_API_KEY")),
        "shared_secret_present": bool(os.getenv("VISA_VDP_API_KEY_SS")),
        "mutual_tls_configured": bool(os.getenv("VISA_VDP_CLIENT_CERT_PATH")
                                      and os.getenv("VISA_VDP_PRIVATE_KEY_PATH")),
        "live_gate": "VISA_ALLOW_LIVE=1",
        "payments_gate": "VISA_ALLOW_PAYMENTS=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# X-Pay-Token (verified algorithm)
# --------------------------------------------------------------------------- #
def _normalize_body(body: Any) -> str:
    if body is None or body == "":
        return ""
    if isinstance(body, str):
        return body
    return json.dumps(body, separators=(",", ":"))


def visa_xpay_token(shared_secret: str, request_url: str, body: Any = "",
                    timestamp: int | None = None) -> dict[str, Any]:
    """Build the ``x-pay-token`` header value (pure, offline)."""
    secret = str(shared_secret or "").strip()
    url = str(request_url or "").strip()
    if not secret:
        return {"ok": False, "error": "shared_secret is required"}
    if not url:
        return {"ok": False, "error": "request_url is required"}
    ts = int(timestamp if timestamp is not None else time.time())
    parts = urlsplit(url)
    path = parts.path or "/"
    for prefix in ("/vacp/", "/vdp/"):
        if path.startswith(prefix):
            path = path[len(prefix):]
            break
    path = path.lstrip("/")
    query = parts.query
    payload = _normalize_body(body)
    pre_hash = f"{ts}{path}{query}{payload}"
    digest = hmac.new(secret.encode("utf-8"), pre_hash.encode("utf-8"),
                      hashlib.sha256).hexdigest()
    return {"ok": True, "token": f"xv2:{ts}:{digest}", "timestamp": ts,
            "pre_hash": pre_hash}


def visa_prepare_request(method: str, endpoint: str, body: Any = None) -> dict[str, Any]:
    """Prepare URL + headers for a VDP request (pure, no network)."""
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    endpoint = str(endpoint or "").strip()
    if not endpoint:
        return {"ok": False, "error": "endpoint is required"}
    if not endpoint.startswith("/"):
        endpoint = "/" + endpoint
    base = _base_url(state["env"])
    url = f"{base}{endpoint}?apikey={state['api_key']}"
    token = visa_xpay_token(state["shared_secret"], url, body)
    if not token.get("ok"):
        return token
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "x-pay-token": token["token"],
        "x-request-id": str(uuid.uuid4()),
    }
    return {"ok": True, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "body": _normalize_body(body)}


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
def _client_kwargs() -> dict[str, Any]:
    kwargs: dict[str, Any] = {"timeout": 30.0, "follow_redirects": False}
    cert = (os.getenv("VISA_VDP_CLIENT_CERT_PATH") or "").strip()
    key = (os.getenv("VISA_VDP_PRIVATE_KEY_PATH") or "").strip()
    if cert and key:
        kwargs["cert"] = (cert, key)
    ca = (os.getenv("VISA_VDP_CA_CERT_PATH") or "").strip()
    if ca:
        kwargs["verify"] = ca
    return kwargs


def visa_vdp_request(method: str, endpoint: str, body: Any = None) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    prepared = visa_prepare_request(method, endpoint, body)
    if not prepared.get("ok"):
        return prepared
    payload = prepared["body"] or None
    try:
        with httpx.Client(**_client_kwargs()) as client:
            response = client.request(prepared["method"], prepared["url"],
                                      headers=prepared["headers"],
                                      content=payload.encode("utf-8") if payload else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "data": data,
                           "correlation_id": response.headers.get("x-correlation-id", "")}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def visa_test_connection() -> dict[str, Any]:
    """GET /vdp/helloworld — verified connectivity endpoint from visa/ai."""
    return visa_vdp_request("GET", "/vdp/helloworld")


# --------------------------------------------------------------------------- #
# Visa Direct
# --------------------------------------------------------------------------- #
def visa_direct_push_funds(payment: Mapping[str, Any]) -> dict[str, Any]:
    """POST /visadirect/fundstransfer/v1/pushfundstransactions (Tier 3 gate)."""
    if not isinstance(payment, Mapping):
        return {"ok": False, "error": "payment must be a mapping"}
    gate = _env_state(require_payments=True)
    if not gate.get("ok"):
        return dict(gate)
    return visa_vdp_request("POST", "/visadirect/fundstransfer/v1/pushfundstransactions",
                            dict(payment))


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def visa_get_info() -> dict[str, Any]:
    return {
        "name": "Visa Developer Platform / Visa Direct",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_visa_available(),
        "base_urls": dict(_HOSTS),
        "env_required": ["VISA_VDP_API_KEY", "VISA_VDP_API_KEY_SS"],
        "env_present": {
            "VISA_VDP_API_KEY": bool(os.getenv("VISA_VDP_API_KEY")),
            "VISA_VDP_API_KEY_SS": bool(os.getenv("VISA_VDP_API_KEY_SS")),
            "mTLS_cert": bool(os.getenv("VISA_VDP_CLIENT_CERT_PATH")),
            "mTLS_key": bool(os.getenv("VISA_VDP_PRIVATE_KEY_PATH")),
        },
        "default_env": "sandbox",
        "live_gate": "VISA_ENV=production + VISA_ALLOW_LIVE=1 (Tier 3)",
        "payments_gate": "VISA_ALLOW_PAYMENTS=1",
        "mle_supported": False,
        "mle_note": "MLE JWE (RSA-OAEP-256/A128GCM) documented in visa/ai; needs jwcrypto — not implemented yet.",
        "capabilities": [
            "is_visa_available",
            "visa_config_summary",
            "visa_xpay_token",
            "visa_prepare_request",
            "visa_vdp_request",
            "visa_test_connection",
            "visa_direct_push_funds",
        ],
    }


__all__ = [
    "is_visa_available",
    "visa_get_info",
    "visa_config_summary",
    "visa_xpay_token",
    "visa_prepare_request",
    "visa_vdp_request",
    "visa_test_connection",
    "visa_direct_push_funds",
]
