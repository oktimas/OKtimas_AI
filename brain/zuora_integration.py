"""Zuora integration for OKTIMAS — official Zuora Python SDK.

Official artefact
-----------------
* Package: ``zuora-sdk==3.23.0`` (PyPI, MIT; generated Zuora API reference)
* Hosts  : https://rest.apisandbox.zuora.com (sandbox) /
           https://rest.zuora.com (production)
* Auth   : OAuth2 client_credentials — POST ``/oauth/token``
           (client_id, client_secret), then Bearer token.

SDK usage (verified locally):
    cfg = zuora_sdk.Configuration(host=host, access_token=token)
    client = zuora_sdk.ApiClient(cfg)
    zuora_sdk.AccountsApi(client).get_account(account_key)

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``ZUORA_ENV=sandbox``). Production double-gated:
  ``ZUORA_ENV=production`` + ``ZUORA_ALLOW_LIVE=1`` (Tier 3).
* Read helpers only; writes intentionally omitted (Tier 3 review needed).
* Secrets only from env: ``ZUORA_CLIENT_ID``, ``ZUORA_CLIENT_SECRET``.

Attribution: Zuora SDK — MIT.
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.zuora")

_LICENSE = "MIT"
_PACKAGE = "zuora-sdk"
_HOSTS = {
    "sandbox": "https://rest.apisandbox.zuora.com",
    "production": "https://rest.zuora.com",
}
_ENV_KEYS = ("ZUORA_CLIENT_ID", "ZUORA_CLIENT_SECRET", "ZUORA_ENV",
             "ZUORA_ALLOW_LIVE", "ZUORA_BASE_URL")

_TOKEN_CACHE: dict[str, dict[str, Any]] = {}


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import zuora_sdk  # type: ignore
        return zuora_sdk
    except Exception:  # pragma: no cover
        return None


def is_zuora_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state() -> dict[str, Any]:
    env = (os.getenv("ZUORA_ENV") or "sandbox").strip().lower()
    client_id = (os.getenv("ZUORA_CLIENT_ID") or "").strip()
    client_secret = (os.getenv("ZUORA_CLIENT_SECRET") or "").strip()
    if env not in _HOSTS:
        return {"ok": False, "env": env,
                "error": "ZUORA_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not client_secret:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set ZUORA_CLIENT_ID and "
                          "ZUORA_CLIENT_SECRET")}
    if env == "production" and os.getenv("ZUORA_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Zuora refused: set ZUORA_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "client_id": client_id,
            "client_secret": client_secret}


def _base_url(env: str) -> str:
    return (os.getenv("ZUORA_BASE_URL") or _HOSTS.get(env) or "").rstrip("/")


def zuora_config_summary() -> dict[str, Any]:
    env = (os.getenv("ZUORA_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": _base_url(env if env in _HOSTS else "sandbox"),
        "ready": bool(state.get("ok")),
        "client_id_present": bool(os.getenv("ZUORA_CLIENT_ID")),
        "client_secret_present": bool(os.getenv("ZUORA_CLIENT_SECRET")),
        "live_gate": "ZUORA_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# OAuth2 token
# --------------------------------------------------------------------------- #
def zuora_auth_token() -> dict[str, Any]:
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    key = state["client_id"]
    cached = _TOKEN_CACHE.get(key)
    if cached and cached.get("expires_at", 0) > time.time() + 60:
        return {"ok": True, "env": state["env"], "access_token": cached["token"],
                "cached": True}
    try:
        import httpx  # type: ignore

        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.post(_base_url(state["env"]) + "/oauth/token", data={
                "grant_type": "client_credentials",
                "client_id": state["client_id"],
                "client_secret": state["client_secret"],
            })
        payload: Any = response.json()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if not response.is_success:
        return {"ok": False, "status": response.status_code,
                "error": f"HTTP {response.status_code}",
                "data": payload}
    token = payload.get("access_token")
    if not token:
        return {"ok": False, "error": "no access_token in Zuora response"}
    expires_in = int(payload.get("expires_in") or 3600)
    _TOKEN_CACHE[key] = {"token": token, "expires_at": time.time() + expires_in}
    return {"ok": True, "env": state["env"], "access_token": token, "cached": False}


def zuora_clear_token_cache() -> dict[str, Any]:
    _TOKEN_CACHE.clear()
    return {"ok": True, "cleared": True}


# --------------------------------------------------------------------------- #
# client + reads
# --------------------------------------------------------------------------- #
def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "zuora-sdk not installed: pip install zuora-sdk==3.23.0"}
    token = zuora_auth_token()
    if not token.get("ok"):
        return None, token
    try:
        cfg = sdk.Configuration(host=_base_url(token["env"]),
                                access_token=token["access_token"])
        return sdk.ApiClient(cfg), {"ok": True, "env": token["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool, dict, list)):
        return value
    for attr in ("to_dict", "dict"):
        fn = getattr(value, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    data = getattr(value, "__dict__", None)
    return data if isinstance(data, dict) else str(value)


def _call(api: str, method: str, *args: Any, **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    try:
        sdk = _sdk()
        api_obj = getattr(sdk, api)(client)
        response = getattr(api_obj, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(response)}


def zuora_get_account(account_key: str) -> dict[str, Any]:
    account_key = str(account_key or "").strip()
    if not account_key:
        return {"ok": False, "error": "account_key is required"}
    return _call("AccountsApi", "get_account", account_key=account_key)


def zuora_get_account_summary(account_key: str) -> dict[str, Any]:
    account_key = str(account_key or "").strip()
    if not account_key:
        return {"ok": False, "error": "account_key is required"}
    return _call("AccountsApi", "get_account_summary", account_key=account_key)


def zuora_get_account_payment_methods(account_key: str) -> dict[str, Any]:
    account_key = str(account_key or "").strip()
    if not account_key:
        return {"ok": False, "error": "account_key is required"}
    return _call("AccountsApi", "get_account_payment_methods", account_key=account_key)


def zuora_api_health() -> dict[str, Any]:
    return _call("APIHealthApi", "get_system_health_api_volume_summary")


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def zuora_get_info() -> dict[str, Any]:
    return {
        "name": "Zuora",
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_zuora_available(),
        "hosts": dict(_HOSTS),
        "env_required": ["ZUORA_CLIENT_ID", "ZUORA_CLIENT_SECRET"],
        "env_present": {
            "ZUORA_CLIENT_ID": bool(os.getenv("ZUORA_CLIENT_ID")),
            "ZUORA_CLIENT_SECRET": bool(os.getenv("ZUORA_CLIENT_SECRET")),
        },
        "default_env": "sandbox",
        "live_gate": "ZUORA_ENV=production + ZUORA_ALLOW_LIVE=1 (Tier 3)",
        "capabilities": [
            "is_zuora_available",
            "zuora_config_summary",
            "zuora_auth_token",
            "zuora_clear_token_cache",
            "zuora_get_account",
            "zuora_get_account_summary",
            "zuora_get_account_payment_methods",
            "zuora_api_health",
        ],
    }


__all__ = [
    "is_zuora_available",
    "zuora_get_info",
    "zuora_config_summary",
    "zuora_auth_token",
    "zuora_clear_token_cache",
    "zuora_get_account",
    "zuora_get_account_summary",
    "zuora_get_account_payment_methods",
    "zuora_api_health",
]
