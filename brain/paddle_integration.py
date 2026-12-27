"""Paddle integration for OKTIMAS — official Paddle Python SDK (Billing v2).

Official artefact
-----------------
* Repo   : https://github.com/PaddleHQ/paddle-python-sdk (Apache-2.0)
* Package: ``paddle-python-sdk==1.20.1`` (PyPI; imports as ``paddle_billing``)
* API    : Paddle Billing — sandbox/production via ``Options(environment=...)``

Verified SDK v1.20 usage:
    from paddle_billing import Client, Environment, Options
    client = Client(api_key, options=Options(environment=Environment.SANDBOX))
    client.customers.list() / .get(id)
    client.transactions.list() / .get(id)
    client.subscriptions.list() / .get(id)
    client.products.list()

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``PADDLE_ENV=sandbox``). Production double-gated:
  ``PADDLE_ENV=production`` + ``PADDLE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (create/cancel/pause) require ``PADDLE_ALLOW_WRITE=1``.
* API key only from env ``PADDLE_API_KEY``; never logged.

Attribution: Paddle Python SDK — Apache-2.0, Copyright Paddle.com Market Ltd.
"""

from __future__ import annotations

import logging
import os
from typing import Any

_logger = logging.getLogger("oktimas.paddle")

_REPO_URL = "https://github.com/PaddleHQ/paddle-python-sdk"
_LICENSE = "Apache-2.0"
_PACKAGE = "paddle-python-sdk"
_ENV_KEYS = ("PADDLE_API_KEY", "PADDLE_ENV", "PADDLE_ALLOW_LIVE", "PADDLE_ALLOW_WRITE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import paddle_billing  # type: ignore
        return paddle_billing
    except Exception:  # pragma: no cover
        return None


def is_paddle_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("PADDLE_ENV") or "sandbox").strip().lower()
    api_key = (os.getenv("PADDLE_API_KEY") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "PADDLE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not api_key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set PADDLE_API_KEY"}
    if env == "production" and os.getenv("PADDLE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Paddle refused: set PADDLE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("PADDLE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set PADDLE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "api_key": api_key}


def paddle_config_summary() -> dict[str, Any]:
    env = (os.getenv("PADDLE_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("PADDLE_API_KEY")),
        "live_gate": "PADDLE_ALLOW_LIVE=1",
        "write_gate": "PADDLE_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "paddle-python-sdk not installed: pip install paddle-python-sdk==1.20.1"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        environment = (sdk.Environment.SANDBOX if state["env"] == "sandbox"
                       else sdk.Environment.PRODUCTION)
        client = sdk.Client(state["api_key"],
                            options=sdk.Options(environment=environment))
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
        return {k: (v if isinstance(v, (str, int, float, bool, dict, list, type(None)))
                    else str(v)) for k, v in data.items()}
    return str(value)


def _call(resource: str, method: str, *args: Any, require_write: bool = False,
          **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        target = getattr(client, resource)
        result = getattr(target, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(result)}


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def paddle_list_customers() -> dict[str, Any]:
    return _call("customers", "list")


def paddle_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _call("customers", "get", customer_id)


def paddle_list_transactions() -> dict[str, Any]:
    return _call("transactions", "list")


def paddle_get_transaction(transaction_id: str) -> dict[str, Any]:
    transaction_id = str(transaction_id or "").strip()
    if not transaction_id:
        return {"ok": False, "error": "transaction_id is required"}
    return _call("transactions", "get", transaction_id)


def paddle_list_subscriptions() -> dict[str, Any]:
    return _call("subscriptions", "list")


def paddle_get_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("subscriptions", "get", subscription_id)


def paddle_list_products() -> dict[str, Any]:
    return _call("products", "list")


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def paddle_cancel_subscription(subscription_id: str,
                               effective_from: str = "immediately") -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    sdk = _sdk()
    if sdk is None:
        return {"ok": False, "error": "paddle-python-sdk not installed"}
    try:
        operation = sdk.Resources.Subscriptions.Operations.CancelSubscription.CancelSubscription(
            effective_from=getattr(
                sdk.Resources.Subscriptions.Operations.CancelSubscription.CancelSubscriptionEffectiveFrom,
                "IMMEDIATELY" if effective_from == "immediately" else "NEXT_BILLING_PERIOD",
            )
        )
    except Exception:
        operation = None
    return _call("subscriptions", "cancel", subscription_id, operation, require_write=True)


def paddle_pause_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("subscriptions", "pause", subscription_id, require_write=True)


def paddle_resume_subscription(subscription_id: str) -> dict[str, Any]:
    subscription_id = str(subscription_id or "").strip()
    if not subscription_id:
        return {"ok": False, "error": "subscription_id is required"}
    return _call("subscriptions", "resume", subscription_id, require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def paddle_get_info() -> dict[str, Any]:
    return {
        "name": "Paddle (Billing v2)",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_paddle_available(),
        "env_required": ["PADDLE_API_KEY"],
        "env_present": {"PADDLE_API_KEY": bool(os.getenv("PADDLE_API_KEY"))},
        "default_env": "sandbox",
        "live_gate": "PADDLE_ENV=production + PADDLE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "PADDLE_ALLOW_WRITE=1",
        "capabilities": [
            "is_paddle_available",
            "paddle_config_summary",
            "paddle_list_customers",
            "paddle_get_customer",
            "paddle_list_transactions",
            "paddle_get_transaction",
            "paddle_list_subscriptions",
            "paddle_get_subscription",
            "paddle_list_products",
            "paddle_cancel_subscription",
            "paddle_pause_subscription",
            "paddle_resume_subscription",
        ],
    }


__all__ = [
    "is_paddle_available",
    "paddle_get_info",
    "paddle_config_summary",
    "paddle_list_customers",
    "paddle_get_customer",
    "paddle_list_transactions",
    "paddle_get_transaction",
    "paddle_list_subscriptions",
    "paddle_get_subscription",
    "paddle_list_products",
    "paddle_cancel_subscription",
    "paddle_pause_subscription",
    "paddle_resume_subscription",
]
