"""Chargebee integration for OKTIMAS — official Chargebee Python SDK v3.

Official artefact
-----------------
* Repo   : https://github.com/chargebee/chargebee-python (MIT, verified 2026-12-19)
* Package: ``chargebee==3.34.0`` (PyPI)
* API    : Chargebee API v2 via SDK; endpoint derived from ``site``
  (``{site}.chargebee.com``), optional ``CHARGEBEE_DOMAIN``.

SDK v3 usage (verified locally):
    from chargebee.main import Chargebee
    client = Chargebee(api_key, site)
    client.Subscription.list() / .retrieve(id) / .create(params) / .cancel(id)

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``CHARGEBEE_ENV=sandbox``). Production double-gated:
  ``CHARGEBEE_ENV=production`` + ``CHARGEBEE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (create/update/cancel) require ``CHARGEBEE_ALLOW_WRITE=1``.
* Secrets only from env: ``CHARGEBEE_API_KEY``, ``CHARGEBEE_SITE``.

Attribution: Chargebee Python SDK — MIT, Copyright Chargebee.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.chargebee")

_REPO_URL = "https://github.com/chargebee/chargebee-python"
_LICENSE = "MIT"
_PACKAGE = "chargebee"
_ENV_KEYS = ("CHARGEBEE_API_KEY", "CHARGEBEE_SITE", "CHARGEBEE_ENV",
             "CHARGEBEE_ALLOW_LIVE", "CHARGEBEE_ALLOW_WRITE", "CHARGEBEE_DOMAIN")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        from chargebee.main import Chargebee  # type: ignore
        return Chargebee
    except Exception:  # pragma: no cover
        return None


def is_chargebee_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("CHARGEBEE_ENV") or "sandbox").strip().lower()
    api_key = (os.getenv("CHARGEBEE_API_KEY") or "").strip()
    site = (os.getenv("CHARGEBEE_SITE") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "CHARGEBEE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not api_key or not site:
        return {"ok": False, "env": env,
                "error": "missing credentials: set CHARGEBEE_API_KEY and CHARGEBEE_SITE"}
    if env == "production" and os.getenv("CHARGEBEE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Chargebee refused: set CHARGEBEE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("CHARGEBEE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set CHARGEBEE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "api_key": api_key, "site": site}


def chargebee_config_summary() -> dict[str, Any]:
    env = (os.getenv("CHARGEBEE_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "site": (os.getenv("CHARGEBEE_SITE") or ""),
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("CHARGEBEE_API_KEY")),
        "live_gate": "CHARGEBEE_ALLOW_LIVE=1",
        "write_gate": "CHARGEBEE_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "chargebee SDK not installed: pip install chargebee==3.34.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        domain = (os.getenv("CHARGEBEE_DOMAIN") or "").strip()
        if domain:
            client = sdk(state["api_key"], state["site"], chargebee_domain=domain)
        else:
            client = sdk(state["api_key"], state["site"])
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
    return data if isinstance(data, dict) else str(value)


def _call(model: str, method: str, *args: Any, require_write: bool = False,
          **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        target = getattr(client, model)
        response = getattr(target, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(response)}


# --------------------------------------------------------------------------- #
# subscriptions
# --------------------------------------------------------------------------- #
def chargebee_list_subscriptions(params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _call("Subscription", "list", params)


def chargebee_get_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("Subscription", "retrieve", subscription_id)


def chargebee_create_subscription(params: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(params, Mapping):
        return {"ok": False, "error": "params must be a mapping"}
    return _call("Subscription", "create", dict(params), require_write=True)


def chargebee_cancel_subscription(subscription_id: str,
                                  params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("Subscription", "cancel", subscription_id, params, require_write=True)


# --------------------------------------------------------------------------- #
# customers / invoices
# --------------------------------------------------------------------------- #
def chargebee_list_customers(params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _call("Customer", "list", params)


def chargebee_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _call("Customer", "retrieve", customer_id)


def chargebee_create_customer(params: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(params, Mapping):
        return {"ok": False, "error": "params must be a mapping"}
    return _call("Customer", "create", dict(params), require_write=True)


def chargebee_list_invoices(params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _call("Invoice", "list", params)


def chargebee_get_invoice(invoice_id: str) -> dict[str, Any]:
    invoice_id = str(invoice_id or "").strip()
    if not invoice_id:
        return {"ok": False, "error": "invoice_id is required"}
    return _call("Invoice", "retrieve", invoice_id)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def chargebee_get_info() -> dict[str, Any]:
    return {
        "name": "Chargebee",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_chargebee_available(),
        "env_required": ["CHARGEBEE_API_KEY", "CHARGEBEE_SITE"],
        "env_present": {
            "CHARGEBEE_API_KEY": bool(os.getenv("CHARGEBEE_API_KEY")),
            "CHARGEBEE_SITE": bool(os.getenv("CHARGEBEE_SITE")),
        },
        "default_env": "sandbox",
        "live_gate": "CHARGEBEE_ENV=production + CHARGEBEE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "CHARGEBEE_ALLOW_WRITE=1",
        "capabilities": [
            "is_chargebee_available",
            "chargebee_config_summary",
            "chargebee_list_subscriptions",
            "chargebee_get_subscription",
            "chargebee_create_subscription",
            "chargebee_cancel_subscription",
            "chargebee_list_customers",
            "chargebee_get_customer",
            "chargebee_create_customer",
            "chargebee_list_invoices",
            "chargebee_get_invoice",
        ],
    }


__all__ = [
    "is_chargebee_available",
    "chargebee_get_info",
    "chargebee_config_summary",
    "chargebee_list_subscriptions",
    "chargebee_get_subscription",
    "chargebee_create_subscription",
    "chargebee_cancel_subscription",
    "chargebee_list_customers",
    "chargebee_get_customer",
    "chargebee_create_customer",
    "chargebee_list_invoices",
    "chargebee_get_invoice",
]
