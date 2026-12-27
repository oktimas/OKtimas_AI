"""TrueLayer integration for OKTIMAS — real Open Banking (UK/EU) binding.

Upstream libraries / docs
-------------------------
* Official signing library : https://github.com/TrueLayer/truelayer-signing
  PyPI ``truelayer-signing==0.4.0`` (Apache-2.0 OR MIT)
* REST APIs (no official Python SDK): https://docs.truelayer.com/
  - Auth   : https://auth.truelayer-sandbox.com  (sandbox)
  - Data   : https://api.truelayer-sandbox.com/data/v1/...
  - Payments: https://api.truelayer-sandbox.com/payments/v1/...

Why this shape
--------------
TrueLayer publishes SDKs for .NET, Java, PHP, Rust, JS, iOS/Android — there is
no official Python API client. The official Python artefact is the request /
webhook **signing** library. So the honest integration is:

    signing library (official)  +  native REST client (httpx)

Safety model
------------
* Import never blocked; missing package => clean ``{"ok": False, ...}`` no-op.
* No network at import time.
* Credentials/signing keys come only from OS env, never logged or returned:
  ``TRUELAYER_CLIENT_ID``, ``TRUELAYER_CLIENT_SECRET``,
  ``TRUELAYER_SIGNING_KID`` + ``TRUELAYER_SIGNING_PRIVATE_KEY`` (PEM) or
  ``TRUELAYER_SIGNING_KEY_FILE``.
* Sandbox is the default. Production is double-gated:
  ``TRUELAYER_ENV=production`` **and** ``TRUELAYER_ALLOW_LIVE=1``.
* Payments in production additionally require ``TRUELAYER_ALLOW_PAYMENTS=1``
  (Tier 3 — real money rail).

Attribution: truelayer-signing — Apache-2.0 OR MIT, Copyright TrueLayer.
"""

from __future__ import annotations

import json
import logging
import os
import uuid
from typing import Any, Iterable, Mapping

_logger = logging.getLogger("oktimas.truelayer")

_REPO_URL = "https://github.com/TrueLayer/truelayer-signing"
_LICENSE = "Apache-2.0 OR MIT"
_SIGNING_PACKAGE = "truelayer-signing"

_AUTH_BASE = {
    "sandbox": "https://auth.truelayer-sandbox.com",
    "production": "https://auth.truelayer.com",
}
_API_BASE = {
    "sandbox": "https://api.truelayer-sandbox.com",
    "production": "https://api.truelayer.com",
}

_DEFAULT_SCOPE = "info accounts balance transactions offline_access"
_DEFAULT_PROVIDERS = "uk-ob-all uk-oauth-all"


# --------------------------------------------------------------------------- #
# availability
# --------------------------------------------------------------------------- #
def _signing_lib() -> Any | None:
    try:
        import truelayer_signing  # type: ignore
        return truelayer_signing
    except Exception:  # pragma: no cover - exercised when package is absent
        return None


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_truelayer_available() -> bool:
    """True when signing lib + HTTP client are both importable."""
    return _signing_lib() is not None and _httpx() is not None


# --------------------------------------------------------------------------- #
# environment
# --------------------------------------------------------------------------- #
def _env_state() -> dict[str, Any]:
    env = (os.getenv("TRUELAYER_ENV") or "sandbox").strip().lower()
    client_id = (os.getenv("TRUELAYER_CLIENT_ID") or "").strip()
    secret = (os.getenv("TRUELAYER_CLIENT_SECRET") or "").strip()

    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "TRUELAYER_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not secret:
        return {"ok": False, "env": env,
                "error": "missing credentials: set TRUELAYER_CLIENT_ID and TRUELAYER_CLIENT_SECRET"}
    if env == "production" and os.getenv("TRUELAYER_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production TrueLayer refused: set TRUELAYER_ALLOW_LIVE=1 "
                          "(Tier 3 live banking gate; sandbox is the default)")}
    return {"ok": True, "env": env, "client_id": client_id, "secret": secret}


def _signing_key(kid: str | None = None, pem: str | None = None) -> dict[str, Any]:
    kid = (kid or os.getenv("TRUELAYER_SIGNING_KID") or "").strip()
    pem = (pem or os.getenv("TRUELAYER_SIGNING_PRIVATE_KEY") or "").strip()
    if not pem:
        path = (os.getenv("TRUELAYER_SIGNING_KEY_FILE") or "").strip()
        if path and os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    pem = fh.read()
            except Exception as exc:
                return {"ok": False, "error": f"cannot read signing key file: {type(exc).__name__}"}
    if not kid or not pem:
        return {"ok": False,
                "error": ("missing signing key: set TRUELAYER_SIGNING_KID and "
                          "TRUELAYER_SIGNING_PRIVATE_KEY (PEM) or TRUELAYER_SIGNING_KEY_FILE")}
    return {"ok": True, "kid": kid, "pem": pem}


def truelayer_config_summary() -> dict[str, Any]:
    """Secret-free configuration view (offline)."""
    env = (os.getenv("TRUELAYER_ENV") or "sandbox").strip().lower()
    summary: dict[str, Any] = {
        "env": env,
        "auth_host": _AUTH_BASE.get(env, ""),
        "api_host": _API_BASE.get(env, ""),
        "client_id_present": bool(os.getenv("TRUELAYER_CLIENT_ID")),
        "client_secret_present": bool(os.getenv("TRUELAYER_CLIENT_SECRET")),
        "signing_key_present": bool(os.getenv("TRUELAYER_SIGNING_PRIVATE_KEY")
                                    or os.getenv("TRUELAYER_SIGNING_KEY_FILE")),
        "payments_production_gate": "TRUELAYER_ALLOW_PAYMENTS=1",
        "live_gate": "TRUELAYER_ALLOW_LIVE=1",
    }
    state = _env_state()
    summary["ready"] = bool(state.get("ok"))
    if not state.get("ok"):
        summary["error"] = state["error"]
    return summary


# --------------------------------------------------------------------------- #
# HTTP plumbing
# --------------------------------------------------------------------------- #
def _request(method: str, url: str, *, headers: Mapping[str, str] | None = None,
             params: Mapping[str, Any] | None = None, data: Mapping[str, Any] | None = None,
             json_body: Any = None) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=20.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}), data=dict(data or {}),
                                      json=json_body)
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


def _bearer(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def _require(value: Any) -> str | None:
    text = str(value or "").strip()
    return text or None


# --------------------------------------------------------------------------- #
# auth / tokens
# --------------------------------------------------------------------------- #
def truelayer_auth_url(
    redirect_uri: str = "",
    client_id: str = "",
    scope: str = _DEFAULT_SCOPE,
    providers: str = _DEFAULT_PROVIDERS,
    state: str = "",
    nonce: str = "",
) -> dict[str, Any]:
    """Build the hosted-auth URL (pure function, no network)."""
    client_id = (client_id or os.getenv("TRUELAYER_CLIENT_ID") or "").strip()
    redirect_uri = str(redirect_uri or "").strip()
    if not client_id:
        return {"ok": False, "error": "client_id required (arg or TRUELAYER_CLIENT_ID)"}
    if not redirect_uri:
        return {"ok": False, "error": "redirect_uri is required"}
    env = (os.getenv("TRUELAYER_ENV") or "sandbox").strip().lower()
    base = _AUTH_BASE.get(env)
    if not base:
        return {"ok": False, "error": "invalid TRUELAYER_ENV"}
    from urllib.parse import urlencode

    query = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": str(scope or _DEFAULT_SCOPE),
        "providers": str(providers or _DEFAULT_PROVIDERS),
    }
    if state:
        query["state"] = str(state)
    if nonce:
        query["nonce"] = str(nonce)
    return {"ok": True, "env": env, "url": base + "/?" + urlencode(query)}


def truelayer_exchange_code(code: str, redirect_uri: str = "") -> dict[str, Any]:
    """Exchange an authorization ``code`` for access/refresh tokens."""
    code = _require(code)
    redirect_uri = str(redirect_uri or "").strip()
    if code is None:
        return {"ok": False, "error": "code is required"}
    if not redirect_uri:
        return {"ok": False, "error": "redirect_uri is required"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    return _request("POST", _AUTH_BASE[state["env"]] + "/connect/token", data={
        "grant_type": "authorization_code",
        "client_id": state["client_id"],
        "client_secret": state["secret"],
        "redirect_uri": redirect_uri,
        "code": code,
    })


def truelayer_refresh(refresh_token: str) -> dict[str, Any]:
    """Refresh an access token."""
    token = _require(refresh_token)
    if token is None:
        return {"ok": False, "error": "refresh_token is required"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    return _request("POST", _AUTH_BASE[state["env"]] + "/connect/token", data={
        "grant_type": "refresh_token",
        "client_id": state["client_id"],
        "client_secret": state["secret"],
        "refresh_token": token,
    })


# --------------------------------------------------------------------------- #
# data API
# --------------------------------------------------------------------------- #
def _data_get(access_token: str, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    token = _require(access_token)
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    env = (os.getenv("TRUELAYER_ENV") or "sandbox").strip().lower()
    if env not in _API_BASE:
        return {"ok": False, "error": "invalid TRUELAYER_ENV"}
    return _request("GET", _API_BASE[env] + path, headers=_bearer(token), params=params)


def truelayer_get_me(access_token: str) -> dict[str, Any]:
    return _data_get(access_token, "/data/v1/me")


def truelayer_get_accounts(access_token: str) -> dict[str, Any]:
    return _data_get(access_token, "/data/v1/accounts")


def truelayer_get_account(access_token: str, account_id: str) -> dict[str, Any]:
    account_id = _require(account_id)
    if account_id is None:
        return {"ok": False, "error": "account_id is required"}
    return _data_get(access_token, f"/data/v1/accounts/{account_id}")


def truelayer_get_balance(access_token: str, account_id: str) -> dict[str, Any]:
    account_id = _require(account_id)
    if account_id is None:
        return {"ok": False, "error": "account_id is required"}
    return _data_get(access_token, f"/data/v1/accounts/{account_id}/balance")


def truelayer_get_transactions(access_token: str, account_id: str,
                               from_date: str = "", to_date: str = "") -> dict[str, Any]:
    account_id = _require(account_id)
    if account_id is None:
        return {"ok": False, "error": "account_id is required"}
    params = {}
    if from_date:
        params["from"] = str(from_date)
    if to_date:
        params["to"] = str(to_date)
    return _data_get(access_token, f"/data/v1/accounts/{account_id}/transactions", params)


def truelayer_get_cards(access_token: str) -> dict[str, Any]:
    return _data_get(access_token, "/data/v1/cards")


def truelayer_get_card_transactions(access_token: str, card_id: str,
                                    from_date: str = "", to_date: str = "") -> dict[str, Any]:
    card_id = _require(card_id)
    if card_id is None:
        return {"ok": False, "error": "card_id is required"}
    params = {}
    if from_date:
        params["from"] = str(from_date)
    if to_date:
        params["to"] = str(to_date)
    return _data_get(access_token, f"/data/v1/cards/{card_id}/transactions", params)


# --------------------------------------------------------------------------- #
# signing / webhooks
# --------------------------------------------------------------------------- #
def truelayer_sign_request(method: str, path: str, body: Any = "",
                           headers: Mapping[str, str] | None = None,
                           kid: str | None = None, private_key_pem: str | None = None) -> dict[str, Any]:
    """Sign a request → ``Tl-Signature`` (official signing library)."""
    lib = _signing_lib()
    if lib is None:
        return {"ok": False, "error": "truelayer-signing not installed"}
    key = _signing_key(kid, private_key_pem)
    if not key.get("ok"):
        return dict(key)
    method = str(method or "POST").upper()
    path = str(path or "/")
    if not path.startswith("/"):
        path = "/" + path
    body_text = body if isinstance(body, str) else json.dumps(body, separators=(",", ":"))
    try:
        signer = lib.sign_with_pem(key["kid"], key["pem"])
        signer.set_method(method)
        signer.set_path(path)
        for name, value in dict(headers or {}).items():
            signer.add_header(str(name), str(value))
        signer.set_body(body_text)
        return {"ok": True, "tl_signature": signer.sign(), "method": method, "path": path}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def truelayer_verify_webhook(tl_signature: str, body: Any,
                             public_key_pem: str | None = None,
                             jwks: Mapping[str, Any] | None = None,
                             method: str = "", path: str = "",
                             headers: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Verify a ``Tl-Signature`` (webhooks / inbound calls).

    Pass ``public_key_pem`` (offline) or ``jwks`` (PEM/JWKS obtained out of band).
    """
    lib = _signing_lib()
    if lib is None:
        return {"ok": False, "error": "truelayer-signing not installed"}
    signature = _require(tl_signature)
    if signature is None:
        return {"ok": False, "error": "tl_signature is required"}
    body_text = body if isinstance(body, str) else json.dumps(body, separators=(",", ":"))
    try:
        if public_key_pem:
            verifier = lib.verify_with_pem(public_key_pem)
        elif jwks:
            header = lib.extract_jws_header(signature)
            verifier = lib.verify_with_jwks(jwks, header)
        else:
            return {"ok": False, "error": "public_key_pem or jwks is required"}
        if method:
            verifier.set_method(str(method).upper())
        if path:
            verifier.set_path(str(path))
        for name, value in dict(headers or {}).items():
            verifier.add_header(str(name), str(value))
        verifier.set_body(body_text)
        verifier.verify(signature)
        return {"ok": True, "verified": True}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# payments (Tier 3)
# --------------------------------------------------------------------------- #
def truelayer_create_payment(access_token: str, payment: Mapping[str, Any],
                             idempotency_key: str = "",
                             kid: str | None = None,
                             private_key_pem: str | None = None) -> dict[str, Any]:
    """Create a payment (signed). Production requires TRUELAYER_ALLOW_PAYMENTS=1."""
    token = _require(access_token)
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    if not isinstance(payment, Mapping):
        return {"ok": False, "error": "payment must be a mapping"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    if state["env"] == "production" and os.getenv("TRUELAYER_ALLOW_PAYMENTS") != "1":
        return {"ok": False, "tier": 3, "env": "production",
                "error": "production payments refused: set TRUELAYER_ALLOW_PAYMENTS=1"}

    idem = str(idempotency_key or uuid.uuid4().hex)
    body_text = json.dumps(payment, separators=(",", ":"))
    signed = truelayer_sign_request("POST", "/payments/v1/payments", body_text,
                                    headers={"Idempotency-Key": idem},
                                    kid=kid, private_key_pem=private_key_pem)
    if not signed.get("ok"):
        return signed
    return _request("POST", _API_BASE[state["env"]] + "/payments/v1/payments", headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Idempotency-Key": idem,
        "Tl-Signature": signed["tl_signature"],
    }, json_body=payment)


def truelayer_get_payment(access_token: str, payment_id: str) -> dict[str, Any]:
    payment_id = _require(payment_id)
    if payment_id is None:
        return {"ok": False, "error": "payment_id is required"}
    token = _require(access_token)
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    env = (os.getenv("TRUELAYER_ENV") or "sandbox").strip().lower()
    if env not in _API_BASE:
        return {"ok": False, "error": "invalid TRUELAYER_ENV"}
    return _request("GET", _API_BASE[env] + f"/payments/v1/payments/{payment_id}",
                    headers=_bearer(token))


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def truelayer_get_info() -> dict[str, Any]:
    return {
        "name": "TrueLayer",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _SIGNING_PACKAGE,
        "package_version": _package_version(),
        "available": is_truelayer_available(),
        "note": "No official Python API client; official signing lib + native REST client (httpx).",
        "env_required": ["TRUELAYER_CLIENT_ID", "TRUELAYER_CLIENT_SECRET"],
        "env_present": {
            "TRUELAYER_CLIENT_ID": bool(os.getenv("TRUELAYER_CLIENT_ID")),
            "TRUELAYER_CLIENT_SECRET": bool(os.getenv("TRUELAYER_CLIENT_SECRET")),
            "TRUELAYER_SIGNING_KEY": bool(os.getenv("TRUELAYER_SIGNING_PRIVATE_KEY")
                                          or os.getenv("TRUELAYER_SIGNING_KEY_FILE")),
        },
        "default_env": "sandbox",
        "live_gate": "TRUELAYER_ENV=production + TRUELAYER_ALLOW_LIVE=1 (Tier 3)",
        "payments_gate": "production payments need TRUELAYER_ALLOW_PAYMENTS=1",
        "capabilities": [
            "is_truelayer_available",
            "truelayer_config_summary",
            "truelayer_auth_url",
            "truelayer_exchange_code",
            "truelayer_refresh",
            "truelayer_get_me",
            "truelayer_get_accounts",
            "truelayer_get_account",
            "truelayer_get_balance",
            "truelayer_get_transactions",
            "truelayer_get_cards",
            "truelayer_get_card_transactions",
            "truelayer_sign_request",
            "truelayer_verify_webhook",
            "truelayer_create_payment",
            "truelayer_get_payment",
        ],
    }


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_SIGNING_PACKAGE)
    except Exception:
        return None


__all__ = [
    "is_truelayer_available",
    "truelayer_get_info",
    "truelayer_config_summary",
    "truelayer_auth_url",
    "truelayer_exchange_code",
    "truelayer_refresh",
    "truelayer_get_me",
    "truelayer_get_accounts",
    "truelayer_get_account",
    "truelayer_get_balance",
    "truelayer_get_transactions",
    "truelayer_get_cards",
    "truelayer_get_card_transactions",
    "truelayer_sign_request",
    "truelayer_verify_webhook",
    "truelayer_create_payment",
    "truelayer_get_payment",
]

if is_truelayer_available():
    _logger.info("TrueLayer integration loaded (signing package %s)", _package_version())
else:
    _logger.debug("truelayer-signing/httpx unavailable - integration is a safe no-op")
