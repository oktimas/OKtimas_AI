"""Avalara AvaTax integration for OKTIMAS — official AvaTax REST v2 Python SDK.

Official artefact
-----------------
* Repo   : https://github.com/avadev/AvaTax-REST-V2-Python-SDK
* Package: ``avalara`` (PyPI; installed 26.12.1 from sdist)
* Licence: Apache-2.0 (verified via GitHub)
* API    : AvaTax REST v2 (sandbox https://sandbox-rest.avatax.com,
           production https://rest.avatax.com)

Usage (from official README):
    from avalara import AvataxClient
    client = AvataxClient(app_name, app_version, machine_name, environment)
    client.add_credentials(username, password)   # Basic auth
    client.ping(); client.create_transaction(model)

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``AVALARA_ENV=sandbox``). Production double-gated:
  ``AVALARA_ENV=production`` + ``AVALARA_ALLOW_LIVE=1`` (Tier 3).
* Credentials only from env: ``AVALARA_USERNAME``, ``AVALARA_PASSWORD``;
  never logged/returned.

Attribution: AvaTax REST V2 Python SDK — Apache-2.0, Copyright Avalara.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.avalara")

_REPO_URL = "https://github.com/avadev/AvaTax-REST-V2-Python-SDK"
_LICENSE = "Apache-2.0"
_PACKAGE = "avalara"
_ENV_KEYS = ("AVALARA_USERNAME", "AVALARA_PASSWORD", "AVALARA_ENV",
             "AVALARA_ALLOW_LIVE", "AVALARA_APP_NAME", "AVALARA_APP_VERSION")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        from avalara import AvataxClient  # type: ignore
        return AvataxClient
    except Exception:  # pragma: no cover
        return None


def is_avalara_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state() -> dict[str, Any]:
    env = (os.getenv("AVALARA_ENV") or "sandbox").strip().lower()
    username = (os.getenv("AVALARA_USERNAME") or "").strip()
    password = (os.getenv("AVALARA_PASSWORD") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "AVALARA_ENV must be 'sandbox' or 'production', got %r" % env}
    if not username or not password:
        return {"ok": False, "env": env,
                "error": "missing credentials: set AVALARA_USERNAME and AVALARA_PASSWORD"}
    if env == "production" and os.getenv("AVALARA_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production AvaTax refused: set AVALARA_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "username": username, "password": password}


def avalara_config_summary() -> dict[str, Any]:
    env = (os.getenv("AVALARA_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "username_present": bool(os.getenv("AVALARA_USERNAME")),
        "password_present": bool(os.getenv("AVALARA_PASSWORD")),
        "live_gate": "AVALARA_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "avalara SDK not installed: pip install avalara==26.12.1"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        client = sdk(
            (os.getenv("AVALARA_APP_NAME") or "OKTIMAS").strip(),
            (os.getenv("AVALARA_APP_VERSION") or "1.0").strip(),
            "oktimas",
            state["env"],
        )
        client.add_credentials(state["username"], state["password"])
        return client, {"ok": True, "env": state["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _plain(response: Any) -> Any:
    data = getattr(response, "json", None)
    if callable(data):
        try:
            return data()
        except Exception:
            pass
    text = getattr(response, "text", None)
    if text is not None:
        return str(text)[:4000]
    return response


def _call(method: str, *args: Any, **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    try:
        response = getattr(client, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    status = getattr(response, "status_code", None)
    ok = bool(getattr(response, "ok", status is not None and 200 <= status < 300))
    return {"ok": ok, "env": info.get("env"), "status": status,
            "data": _plain(response),
            **({"error": f"HTTP {status}"} if not ok else {})}


# --------------------------------------------------------------------------- #
# operations
# --------------------------------------------------------------------------- #
def avalara_ping() -> dict[str, Any]:
    return _call("ping")


def avalara_create_transaction(model: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(model, Mapping):
        return {"ok": False, "error": "model must be a mapping"}
    return _call("create_transaction", dict(model))


def avalara_get_transaction(company_code: str, transaction_code: str) -> dict[str, Any]:
    company_code = str(company_code or "").strip()
    transaction_code = str(transaction_code or "").strip()
    if not company_code or not transaction_code:
        return {"ok": False, "error": "company_code and transaction_code are required"}
    return _call("get_transaction_by_code", company_code, transaction_code)


def avalara_void_transaction(company_code: str, transaction_code: str,
                             model: Mapping[str, Any] | None = None) -> dict[str, Any]:
    company_code = str(company_code or "").strip()
    transaction_code = str(transaction_code or "").strip()
    if not company_code or not transaction_code:
        return {"ok": False, "error": "company_code and transaction_code are required"}
    return _call("void_transaction", company_code, transaction_code, dict(model or {}))


def avalara_tax_rates_by_zip(date: str) -> dict[str, Any]:
    date = str(date or "").strip()
    if not date:
        return {"ok": False, "error": "date is required (YYYY-MM-DD)"}
    return _call("download_tax_rates_by_zip_code", date)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def avalara_get_info() -> dict[str, Any]:
    return {
        "name": "Avalara AvaTax",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_avalara_available(),
        "env_required": ["AVALARA_USERNAME", "AVALARA_PASSWORD"],
        "env_present": {
            "AVALARA_USERNAME": bool(os.getenv("AVALARA_USERNAME")),
            "AVALARA_PASSWORD": bool(os.getenv("AVALARA_PASSWORD")),
        },
        "default_env": "sandbox",
        "live_gate": "AVALARA_ENV=production + AVALARA_ALLOW_LIVE=1 (Tier 3)",
        "capabilities": [
            "is_avalara_available",
            "avalara_config_summary",
            "avalara_ping",
            "avalara_create_transaction",
            "avalara_get_transaction",
            "avalara_void_transaction",
            "avalara_tax_rates_by_zip",
        ],
    }


__all__ = [
    "is_avalara_available",
    "avalara_get_info",
    "avalara_config_summary",
    "avalara_ping",
    "avalara_create_transaction",
    "avalara_get_transaction",
    "avalara_void_transaction",
    "avalara_tax_rates_by_zip",
]
