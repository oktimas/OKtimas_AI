"""Recurly integration for OKTIMAS — official Recurly Python SDK.

Official artefact
-----------------
* Repo   : https://github.com/recurly/recurly-client-python (MIT, verified 2026-12-19)
* Package: ``recurly==4.81.0`` (PyPI)
* API    : Recurly v3 REST via SDK; ``recurly.Client(api_key=...)``.

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``RECURLY_ENV=sandbox``). Production double-gated:
  ``RECURLY_ENV=production`` + ``RECURLY_ALLOW_LIVE=1`` (Tier 3).
* Write calls (create account/purchase) require ``RECURLY_ALLOW_WRITE=1``.
* API key only from env ``RECURLY_API_KEY``; never logged.

Attribution: Recurly Python client — MIT, Copyright Recurly.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.recurly")

_REPO_URL = "https://github.com/recurly/recurly-client-python"
_LICENSE = "MIT"
_PACKAGE = "recurly"
_ENV_KEYS = ("RECURLY_API_KEY", "RECURLY_ENV", "RECURLY_ALLOW_LIVE",
             "RECURLY_ALLOW_WRITE", "RECURLY_BASE_URL")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import recurly  # type: ignore
        return recurly
    except Exception:  # pragma: no cover
        return None


def is_recurly_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("RECURLY_ENV") or "sandbox").strip().lower()
    api_key = (os.getenv("RECURLY_API_KEY") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "RECURLY_ENV must be 'sandbox' or 'production', got %r" % env}
    if not api_key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set RECURLY_API_KEY"}
    if env == "production" and os.getenv("RECURLY_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Recurly refused: set RECURLY_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("RECURLY_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set RECURLY_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "api_key": api_key}


def recurly_config_summary() -> dict[str, Any]:
    env = (os.getenv("RECURLY_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("RECURLY_API_KEY")),
        "base_url": (os.getenv("RECURLY_BASE_URL") or ""),
        "live_gate": "RECURLY_ALLOW_LIVE=1",
        "write_gate": "RECURLY_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "recurly SDK not installed: pip install recurly==4.81.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        base = (os.getenv("RECURLY_BASE_URL") or "").strip()
        if base:
            client = sdk.Client(api_key=state["api_key"], base_url=base)
        else:
            client = sdk.Client(api_key=state["api_key"])
        return client, {"ok": True, "env": state["env"]}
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
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if not k.startswith("_")}
    return str(value)


def _call(method: str, *args: Any, require_write: bool = False,
          **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        response = getattr(client, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(response)}


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def recurly_list_accounts(**options: Any) -> dict[str, Any]:
    return _call("list_accounts", **options)


def recurly_get_account(account_id: str) -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _call("get_account", account_id)


def recurly_list_subscriptions(**options: Any) -> dict[str, Any]:
    return _call("list_subscriptions", **options)


def recurly_get_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("get_subscription", subscription_id)


def recurly_list_invoices(**options: Any) -> dict[str, Any]:
    return _call("list_invoices", **options)


def recurly_get_invoice(invoice_number: str) -> dict[str, Any]:
    invoice_number = str(invoice_number or "").strip()
    if not invoice_number:
        return {"ok": False, "error": "invoice_number is required"}
    return _call("get_invoice", invoice_number)


def recurly_list_plans(**options: Any) -> dict[str, Any]:
    return _call("list_plans", **options)


def recurly_list_transactions(**options: Any) -> dict[str, Any]:
    return _call("list_transactions", **options)


def recurly_list_account_notes(account_id: str) -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _call("list_account_notes", account_id)


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def recurly_create_account(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _call("create_account", dict(payload), require_write=True)


def recurly_create_purchase(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _call("create_purchase", dict(payload), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def recurly_get_info() -> dict[str, Any]:
    return {
        "name": "Recurly",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_recurly_available(),
        "env_required": ["RECURLY_API_KEY"],
        "env_present": {"RECURLY_API_KEY": bool(os.getenv("RECURLY_API_KEY"))},
        "default_env": "sandbox",
        "live_gate": "RECURLY_ENV=production + RECURLY_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "RECURLY_ALLOW_WRITE=1",
        "capabilities": [
            "is_recurly_available",
            "recurly_config_summary",
            "recurly_list_accounts",
            "recurly_get_account",
            "recurly_list_subscriptions",
            "recurly_get_subscription",
            "recurly_list_invoices",
            "recurly_get_invoice",
            "recurly_list_plans",
            "recurly_list_transactions",
            "recurly_list_account_notes",
            "recurly_create_account",
            "recurly_create_purchase",
        ],
    }


__all__ = [
    "is_recurly_available",
    "recurly_get_info",
    "recurly_config_summary",
    "recurly_list_accounts",
    "recurly_get_account",
    "recurly_list_subscriptions",
    "recurly_get_subscription",
    "recurly_list_invoices",
    "recurly_get_invoice",
    "recurly_list_plans",
    "recurly_list_transactions",
    "recurly_list_account_notes",
    "recurly_create_account",
    "recurly_create_purchase",
]
