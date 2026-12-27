"""Salt Edge integration for OKTIMAS — real Open Banking gateway client (API v6).

Facts verified from Salt Edge's official Python example (2026-12-10):
* Repo    : https://github.com/saltedge/saltedge-examples (python/ directory)
* Base URL: https://www.saltedge.com/api/v6
* Auth    : headers ``App-id``, ``Secret``, ``Expires-at``, ``Signature``
* Signature: base64( RSA-PKCS1v15-SHA256( "{expire}|{METHOD}|{full_url}|{payload}" ) )
* Webhooks: RSA-SHA256 PKCS1v15 verification against Salt Edge's public key.

There is no official Salt Edge Python SDK (only examples + mobile SDKs), so
this is a clean-room native client built from the documented protocol facts.

Safety
------
* Import never blocked; missing credentials => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Read-only GETs are sandbox-friendly. **Writes** (customer/connection
  creation, deletions, connect sessions) require ``SALTEDGE_ALLOW_WRITE=1``.
* Live (non-sandbox connect sessions) additionally require
  ``SALTEDGE_ALLOW_LIVE=1`` (Tier 3 — real bank connections / payments).
* Secrets + private key live only in OS env; never logged or returned.

Attribution: protocol facts from Salt Edge public API docs/examples (no code
copied). Salt Edge is a trademark of Salt Edge Inc.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import time
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.saltedge")

_BASE = "https://www.saltedge.com/api/v6"
_ENV_KEYS = ("SALTEDGE_APP_ID", "SALTEDGE_SECRET",
             "SALTEDGE_PRIVATE_KEY", "SALTEDGE_PRIVATE_KEY_FILE",
             "SALTEDGE_ENV", "SALTEDGE_ALLOW_WRITE", "SALTEDGE_ALLOW_LIVE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _crypto() -> Any | None:
    try:
        from cryptography.hazmat.primitives import hashes, serialization  # type: ignore
        from cryptography.hazmat.primitives.asymmetric import padding  # type: ignore
        return {"hashes": hashes, "serialization": serialization, "padding": padding}
    except Exception:  # pragma: no cover
        return None


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_saltedge_available() -> bool:
    """True when cryptography + httpx are importable (no creds needed)."""
    return _crypto() is not None and _httpx() is not None


def _private_key_pem() -> str | None:
    pem = (os.getenv("SALTEDGE_PRIVATE_KEY") or "").strip()
    if pem:
        return pem
    path = (os.getenv("SALTEDGE_PRIVATE_KEY_FILE") or "").strip()
    if path and os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return fh.read()
        except Exception:
            return None
    return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    app_id = (os.getenv("SALTEDGE_APP_ID") or "").strip()
    secret = (os.getenv("SALTEDGE_SECRET") or "").strip()
    pem = _private_key_pem()
    env = (os.getenv("SALTEDGE_ENV") or "sandbox").strip().lower()

    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "SALTEDGE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not app_id or not secret:
        return {"ok": False, "env": env,
                "error": "missing credentials: set SALTEDGE_APP_ID and SALTEDGE_SECRET"}
    if not pem:
        return {"ok": False, "env": env,
                "error": "missing private key: set SALTEDGE_PRIVATE_KEY or SALTEDGE_PRIVATE_KEY_FILE"}
    if require_write and os.getenv("SALTEDGE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set SALTEDGE_ALLOW_WRITE=1 (connections/customers mutate external state)"}
    if env == "production" and os.getenv("SALTEDGE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Salt Edge refused: set SALTEDGE_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "app_id": app_id, "secret": secret, "pem": pem}


def saltedge_config_summary() -> dict[str, Any]:
    state = _env_state()
    return {
        "env": (os.getenv("SALTEDGE_ENV") or "sandbox").strip().lower(),
        "base_url": _BASE,
        "app_id_present": bool(os.getenv("SALTEDGE_APP_ID")),
        "secret_present": bool(os.getenv("SALTEDGE_SECRET")),
        "private_key_present": bool(_private_key_pem()),
        "write_gate": "SALTEDGE_ALLOW_WRITE=1",
        "live_gate": "SALTEDGE_ALLOW_LIVE=1",
        "ready": bool(state.get("ok")),
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# signing (RSA-SHA256 over expire|METHOD|url|payload)
# --------------------------------------------------------------------------- #
def _expire_at(offset_seconds: int = 60) -> str:
    return str(int(time.time()) + int(offset_seconds))


def saltedge_signature(method: str, url: str, payload: str = "",
                       expire: str = "", private_key_pem: str | None = None) -> dict[str, Any]:
    """Build the ``Signature`` header value for a request (pure)."""
    crypto = _crypto()
    if crypto is None:
        return {"ok": False, "error": "cryptography not installed"}
    pem = private_key_pem or _private_key_pem()
    if not pem:
        return {"ok": False, "error": "private key required (arg or SALTEDGE_PRIVATE_KEY[_FILE])"}
    expire = str(expire or _expire_at())
    message = "{expire}|{method}|{url}|{payload}".format(
        expire=expire, method=str(method or "GET").upper(),
        url=url, payload=payload or "")
    try:
        key = crypto["serialization"].load_pem_private_key(pem.encode("utf-8"), password=None)
        signature = key.sign(message.encode("utf-8"),
                             crypto["padding"].PKCS1v15(),
                             crypto["hashes"].SHA256())
        return {"ok": True, "expire": expire, "signature": base64.b64encode(signature).decode("ascii")}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def saltedge_headers(method: str, url: str, payload: str = "",
                     expire: str = "", private_key_pem: str | None = None) -> dict[str, Any]:
    """Full signed headers for a Salt Edge request (secrets stay out of errors)."""
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    signed = saltedge_signature(method, url, payload, expire, private_key_pem or state["pem"])
    if not signed.get("ok"):
        return signed
    return {
        "ok": True,
        "headers": {
            "Accept": "application/json",
            "Content-type": "application/json",
            "Expires-at": signed["expire"],
            "App-id": state["app_id"],
            "Secret": state["secret"],
            "Signature": signed["signature"],
        },
    }


def saltedge_verify_webhook(public_key_pem: str, message: str, signature: str) -> dict[str, Any]:
    """Verify a Salt Edge webhook/callback signature with the public key."""
    crypto = _crypto()
    if crypto is None:
        return {"ok": False, "error": "cryptography not installed"}
    if not public_key_pem or message is None or not signature:
        return {"ok": False, "error": "public_key_pem, message and signature are required"}
    try:
        public_key = crypto["serialization"].load_pem_public_key(public_key_pem.encode("utf-8"))
        public_key.verify(base64.b64decode(signature), message.encode("utf-8"),
                          crypto["padding"].PKCS1v15(), crypto["hashes"].SHA256())
        return {"ok": True, "verified": True}
    except Exception as exc:
        return {"ok": False, "verified": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# HTTP plumbing
# --------------------------------------------------------------------------- #
def _full_url(path: str, params: Mapping[str, Any] | None = None) -> str:
    from urllib.parse import urlencode

    url = str(path or "")
    if not url.startswith("http"):
        url = _BASE + ("" if url.startswith("/") else "/") + url
    if params:
        clean = {k: v for k, v in params.items() if v is not None and v != ""}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return url


def _request(method: str, path: str, *, payload: Any = None,
             params: Mapping[str, Any] | None = None, require_write: bool = False) -> dict[str, Any]:
    method = str(method or "GET").upper()
    state = _env_state(require_write=require_write or method in ("POST", "PUT", "PATCH", "DELETE"))
    if not state.get("ok"):
        return dict(state)
    url = _full_url(path, params)
    body = "" if payload is None else (
        payload if isinstance(payload, str)
        else json.dumps(payload, separators=(",", ":")))
    built = saltedge_headers(method, url, body, private_key_pem=state["pem"])
    if not built.get("ok"):
        return built
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url,
                                      headers=built["headers"],
                                      content=body.encode("utf-8") if body else None)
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
# read endpoints
# --------------------------------------------------------------------------- #
def saltedge_get_countries() -> dict[str, Any]:
    return _request("GET", "/countries")


def saltedge_list_customers() -> dict[str, Any]:
    return _request("GET", "/customers")


def saltedge_list_connections(customer_id: str = "") -> dict[str, Any]:
    params = {"customer_id": customer_id} if customer_id else None
    return _request("GET", "/connections", params=params)


def saltedge_get_connection(connection_id: str) -> dict[str, Any]:
    connection_id = str(connection_id or "").strip()
    if not connection_id:
        return {"ok": False, "error": "connection_id is required"}
    return _request("GET", f"/connections/{connection_id}")


def saltedge_list_accounts(connection_id: str = "") -> dict[str, Any]:
    params = {"connection_id": connection_id} if connection_id else None
    return _request("GET", "/accounts", params=params)


def saltedge_list_transactions(connection_id: str = "", from_id: str = "",
                               per_page: int = 100) -> dict[str, Any]:
    params = {"connection_id": connection_id} if connection_id else None
    params = params or {}
    if from_id:
        params["from_id"] = from_id
    if per_page:
        params["per_page"] = int(per_page)
    return _request("GET", "/transactions", params=params)


def saltedge_list_providers(country_code: str = "", per_page: int = 100) -> dict[str, Any]:
    params: dict[str, Any] = {"per_page": int(per_page or 100)}
    if country_code:
        params["country_code"] = country_code
    return _request("GET", "/providers", params=params)


# --------------------------------------------------------------------------- #
# write endpoints (gated)
# --------------------------------------------------------------------------- #
def saltedge_create_customer(identifier: str) -> dict[str, Any]:
    identifier = str(identifier or "").strip()
    if not identifier:
        return {"ok": False, "error": "identifier is required"}
    return _request("POST", "/customers", payload={"data": {"identifier": identifier}},
                    require_write=True)


def saltedge_create_connect_session(connection_id: str = "", provider_code: str = "",
                                    customer_id: str = "", sandbox: bool = True) -> dict[str, Any]:
    """Create a connect session (sandbox flag by default; live needs gates)."""
    data: dict[str, Any] = {"consent": {"scopes": ["account_details", "transactions_details"]}}
    if connection_id:
        data["connection_id"] = str(connection_id)
    if provider_code:
        data["provider_code"] = str(provider_code)
    if customer_id:
        data["customer_id"] = str(customer_id)
    data["sandbox"] = bool(sandbox)
    return _request("POST", "/connections/connect", payload={"data": data}, require_write=True)


def saltedge_delete_connection(connection_id: str) -> dict[str, Any]:
    connection_id = str(connection_id or "").strip()
    if not connection_id:
        return {"ok": False, "error": "connection_id is required"}
    return _request("DELETE", f"/connections/{connection_id}", require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def saltedge_get_info() -> dict[str, Any]:
    return {
        "name": "Salt Edge",
        "repo": "https://github.com/saltedge/saltedge-examples",
        "license": "examples repo (protocol facts only; no code copied)",
        "api_version": "v6",
        "base_url": _BASE,
        "available": is_saltedge_available(),
        "env_required": ["SALTEDGE_APP_ID", "SALTEDGE_SECRET",
                         "SALTEDGE_PRIVATE_KEY or SALTEDGE_PRIVATE_KEY_FILE"],
        "env_present": {
            "SALTEDGE_APP_ID": bool(os.getenv("SALTEDGE_APP_ID")),
            "SALTEDGE_SECRET": bool(os.getenv("SALTEDGE_SECRET")),
            "SALTEDGE_PRIVATE_KEY": bool(_private_key_pem()),
        },
        "default_env": "sandbox",
        "write_gate": "SALTEDGE_ALLOW_WRITE=1",
        "live_gate": "SALTEDGE_ALLOW_LIVE=1",
        "capabilities": [
            "is_saltedge_available",
            "saltedge_config_summary",
            "saltedge_signature",
            "saltedge_verify_webhook",
            "saltedge_get_countries",
            "saltedge_list_customers",
            "saltedge_list_connections",
            "saltedge_get_connection",
            "saltedge_list_accounts",
            "saltedge_list_transactions",
            "saltedge_list_providers",
            "saltedge_create_customer",
            "saltedge_create_connect_session",
            "saltedge_delete_connection",
        ],
    }


__all__ = [
    "is_saltedge_available",
    "saltedge_get_info",
    "saltedge_config_summary",
    "saltedge_signature",
    "saltedge_headers",
    "saltedge_verify_webhook",
    "saltedge_get_countries",
    "saltedge_list_customers",
    "saltedge_list_connections",
    "saltedge_get_connection",
    "saltedge_list_accounts",
    "saltedge_list_transactions",
    "saltedge_list_providers",
    "saltedge_create_customer",
    "saltedge_create_connect_session",
    "saltedge_delete_connection",
]
