"""Plaid integration for OKTIMAS — real Plaid API binding.

Upstream : https://github.com/plaid/plaid-python (MIT License)
Package  : plaid-python==48.0.0 (optional; pinned in requirements.txt)
Docs     : https://plaid.com/docs/api/

SDK note
--------
plaid-python v48 ships a new Fern-generated client and keeps the previous SDK
importable as ``plaid.legacy``. The legacy surface is the documented, stable
migration surface; this module binds to it explicitly (``plaid.legacy``),
so every call below matches the official README examples.

Safety model
------------
* Import is never blocked: package missing => every call returns a clean
  ``{"ok": False, "error": ...}`` no-op (OKTIMAS house rule).
* No network at import time.
* Credentials come only from OS environment:
  ``PLAID_CLIENT_ID``, ``PLAID_SECRET``, ``PLAID_ENV`` (sandbox|production).
  They are never logged, stored, or returned in any payload.
* Sandbox is the default environment. Production is double-gated:
  ``PLAID_ENV=production`` **and** ``OKTIMAS_ALLOW_LIVE_PLAID=1``; otherwise
  production calls are refused (Tier 3 — live money rails).
* Money-moving Plaid products (transfer / payment_initiation) are
  intentionally NOT implemented here; they need explicit per-call approval.

Attribution: MIT — Copyright (c) 2014-2021 Plaid Inc. <support@plaid.com>.
"""

from __future__ import annotations

import importlib
import importlib.metadata as _metadata
import json
import logging
import os
from datetime import date
from typing import Any, Iterable

_logger = logging.getLogger("oktimas.plaid")

_PACKAGE = "plaid-python"
_REPO_URL = "https://github.com/plaid/plaid-python"
_LICENSE = "MIT"
_API_VERSION = "2020-09-14"
_ENV_KEYS = ("PLAID_CLIENT_ID", "PLAID_SECRET", "PLAID_ENV")


# --------------------------------------------------------------------------- #
# availability / version
# --------------------------------------------------------------------------- #
def _load_sdk() -> tuple[Any | None, Any | None]:
    """Lazily import ``plaid.legacy`` (documented stable surface)."""
    try:
        plaid = importlib.import_module("plaid.legacy")
        plaid_api = importlib.import_module("plaid.legacy.api.plaid_api")
        return plaid, plaid_api
    except Exception:  # pragma: no cover - exercised when package is absent
        return None, None


def is_plaid_available() -> bool:
    """True when the optional ``plaid-python`` package can be imported."""
    plaid, _ = _load_sdk()
    return plaid is not None


def _plaid_spec_present() -> bool:
    """Cheap availability probe used at import time (no SDK import).

    `is_plaid_available()` is the *accurate* check and imports the package; this
    one only answers "is it installed", which is all the startup log needs.
    """
    import importlib.util as _ilu
    try:
        return _ilu.find_spec("plaid") is not None
    except Exception:
        return False


def _package_version() -> str | None:
    try:
        return _metadata.version(_PACKAGE)
    except Exception:
        return None


# --------------------------------------------------------------------------- #
# environment / client
# --------------------------------------------------------------------------- #
def _env_present() -> dict[str, bool]:
    return {key: bool(os.getenv(key)) for key in _ENV_KEYS}


def _env_state() -> dict[str, Any]:
    """Resolve credentials + environment. Never includes secrets in errors."""
    client_id = (os.getenv("PLAID_CLIENT_ID") or "").strip()
    secret = (os.getenv("PLAID_SECRET") or "").strip()
    env = (os.getenv("PLAID_ENV") or "sandbox").strip().lower()

    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "PLAID_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not secret:
        return {"ok": False, "env": env,
                "error": "missing credentials: set PLAID_CLIENT_ID and PLAID_SECRET"}
    if env == "production" and os.getenv("OKTIMAS_ALLOW_LIVE_PLAID") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production Plaid refused: set OKTIMAS_ALLOW_LIVE_PLAID=1 "
                          "(Tier 3 live-money gate; sandbox is the default)")}
    return {
        "ok": True,
        "env": env,
        "member": "Sandbox" if env == "sandbox" else "Production",
        "client_id": client_id,
        "secret": secret,
    }


def _host_url(state: dict[str, Any]) -> str:
    return ("https://sandbox.plaid.com" if state.get("env") == "sandbox"
            else "https://production.plaid.com")


def plaid_config_summary() -> dict[str, Any]:
    """Safe, secret-free view of the active configuration (offline)."""
    state = _env_state()
    if not state.get("ok"):
        return {"ok": False, "ready": False, "env": state.get("env"),
                "error": state["error"]}
    return {"ok": True, "ready": True, "env": state["env"],
            "host": _host_url(state), "api_version": _API_VERSION}


def _client() -> tuple[Any | None, dict[str, Any]]:
    plaid, plaid_api = _load_sdk()
    if plaid is None:
        return None, {"ok": False,
                      "error": "plaid-python not installed: pip install plaid-python==48.0.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, state
    configuration = plaid.Configuration(
        host=getattr(plaid.Environment, state["member"]),
        api_key={
            "clientId": state["client_id"],
            "secret": state["secret"],
            "plaidVersion": _API_VERSION,
        },
    )
    api_client = plaid.ApiClient(configuration)
    return plaid_api.PlaidApi(api_client), {"ok": True, "env": state["env"]}


# --------------------------------------------------------------------------- #
# call plumbing
# --------------------------------------------------------------------------- #
def _plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (dict, list)):
        return value
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        try:
            return to_dict()
        except Exception:  # pragma: no cover - defensive
            pass
    return str(value)


def _error_payload(exc: Exception) -> dict[str, Any]:
    payload: dict[str, Any] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    body = getattr(exc, "body", None)
    status = getattr(exc, "status", None)
    if status:
        payload["status"] = status
    if body:
        try:
            parsed = json.loads(body)
            for key in ("error_type", "error_code", "error_message", "display_message",
                        "request_id"):
                if parsed.get(key):
                    payload[key] = parsed[key]
        except Exception:
            payload["body"] = str(body)[:500]
    return payload


def _call(method: str, request: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    try:
        response = getattr(client, method)(request)
    except Exception as exc:  # plaid.ApiException and transport errors alike
        return _error_payload(exc)
    return {"ok": True, "env": info.get("env"), "data": _plain(response)}


def _require(value: Any, label: str) -> str | None:
    text = str(value or "").strip()
    if not text:
        return None
    return text


# --------------------------------------------------------------------------- #
# link / item lifecycle
# --------------------------------------------------------------------------- #
def plaid_create_link_token(
    user_id: str = "oktimas-user",
    client_name: str = "OKTIMAS",
    products: Iterable[str] | None = None,
    country_codes: Iterable[str] | None = None,
    language: str = "en",
    webhook: str = "",
) -> dict[str, Any]:
    """Create a Plaid Link token (the client-side entry point for Link)."""
    try:
        from plaid.legacy.model.country_code import CountryCode
        from plaid.legacy.model.link_token_create_request import (
            LinkTokenCreateRequest,
        )
        from plaid.legacy.model.link_token_create_request_user import (
            LinkTokenCreateRequestUser,
        )
        from plaid.legacy.model.products import Products

        request = LinkTokenCreateRequest(
            user=LinkTokenCreateRequestUser(client_user_id=str(user_id or "oktimas-user")),
            client_name=str(client_name or "OKTIMAS"),
            products=[Products(str(p)) for p in (products or ["auth", "transactions"])],
            country_codes=[CountryCode(str(c)) for c in (country_codes or ["US"])],
            language=str(language or "en"),
        )
        if webhook:
            request.webhook = str(webhook)
        return _call("link_token_create", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_create_sandbox_public_token(
    institution_id: str = "ins_109508",
    initial_products: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Sandbox-only helper: mint a public_token without a real bank login."""
    try:
        from plaid.legacy.model.products import Products
        from plaid.legacy.model.sandbox_public_token_create_request import (
            SandboxPublicTokenCreateRequest,
        )

        request = SandboxPublicTokenCreateRequest(
            institution_id=str(institution_id or "ins_109508"),
            initial_products=[Products(str(p)) for p in (initial_products or ["auth", "transactions"])],
        )
        return _call("sandbox_public_token_create", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_exchange_public_token(public_token: str) -> dict[str, Any]:
    """Exchange a Link ``public_token`` for the item ``access_token``."""
    token = _require(public_token, "public_token")
    if token is None:
        return {"ok": False, "error": "public_token is required"}
    try:
        from plaid.legacy.model.item_public_token_exchange_request import (
            ItemPublicTokenExchangeRequest,
        )

        return _call("item_public_token_exchange",
                     ItemPublicTokenExchangeRequest(public_token=token))
    except Exception as exc:
        return _error_payload(exc)


def plaid_item_remove(access_token: str) -> dict[str, Any]:
    """Revoke an Item (best-effort; Plaid is idempotent for removal)."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.item_remove_request import ItemRemoveRequest

        return _call("item_remove", ItemRemoveRequest(access_token=token))
    except Exception as exc:
        return _error_payload(exc)


# --------------------------------------------------------------------------- #
# data reads
# --------------------------------------------------------------------------- #
def plaid_get_accounts(access_token: str, account_ids: Iterable[str] | None = None) -> dict[str, Any]:
    """List accounts (bank, credit, loan, investment) for an Item."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.accounts_get_request import AccountsGetRequest

        request = AccountsGetRequest(access_token=token)
        if account_ids:
            from plaid.legacy.model.accounts_get_request_options import (
                AccountsGetRequestOptions,
            )
            request.options = AccountsGetRequestOptions(account_ids=[str(a) for a in account_ids])
        return _call("accounts_get", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_get_balance(access_token: str, account_ids: Iterable[str] | None = None) -> dict[str, Any]:
    """Real-time balance for accounts of an Item."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.accounts_balance_get_request import (
            AccountsBalanceGetRequest,
        )

        request = AccountsBalanceGetRequest(access_token=token)
        if account_ids:
            from plaid.legacy.model.accounts_balance_get_request_options import (
                AccountsBalanceGetRequestOptions,
            )
            request.options = AccountsBalanceGetRequestOptions(account_ids=[str(a) for a in account_ids])
        return _call("accounts_balance_get", request)
    except Exception as exc:
        return _error_payload(exc)


def _as_date(value: Any, fallback: str) -> date:
    if isinstance(value, date):
        return value
    text = str(value or fallback)
    try:
        return date.fromisoformat(text[:10])
    except Exception:
        return date.fromisoformat(fallback)


def plaid_get_transactions(
    access_token: str,
    start_date: Any = "2024-01-01",
    end_date: Any = "2025-01-01",
    count: int = 100,
    offset: int = 0,
) -> dict[str, Any]:
    """One page of transactions (older ``/transactions/get`` endpoint)."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.transactions_get_request import TransactionsGetRequest
        from plaid.legacy.model.transactions_get_request_options import (
            TransactionsGetRequestOptions,
        )

        request = TransactionsGetRequest(
            access_token=token,
            start_date=_as_date(start_date, "2024-01-01"),
            end_date=_as_date(end_date, "2025-01-01"),
            options=TransactionsGetRequestOptions(count=int(count or 100), offset=int(offset or 0)),
        )
        return _call("transactions_get", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_sync_transactions(access_token: str, cursor: str = "", count: int = 100) -> dict[str, Any]:
    """One page of ``/transactions/sync``; pass ``next_cursor`` back to continue."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.transactions_sync_request import TransactionsSyncRequest

        request = TransactionsSyncRequest(access_token=token, count=int(count or 100))
        if cursor:
            request.cursor = str(cursor)
        return _call("transactions_sync", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_get_identity(access_token: str) -> dict[str, Any]:
    """Account owner identity data (name, emails, phones, addresses)."""
    token = _require(access_token, "access_token")
    if token is None:
        return {"ok": False, "error": "access_token is required"}
    try:
        from plaid.legacy.model.identity_get_request import IdentityGetRequest

        return _call("identity_get", IdentityGetRequest(access_token=token))
    except Exception as exc:
        return _error_payload(exc)


def plaid_get_institutions(
    country_codes: Iterable[str] | None = None,
    count: int = 10,
    offset: int = 0,
) -> dict[str, Any]:
    """Institution directory (no access_token needed)."""
    try:
        from plaid.legacy.model.country_code import CountryCode
        from plaid.legacy.model.institutions_get_request import InstitutionsGetRequest

        request = InstitutionsGetRequest(
            count=int(count or 10),
            offset=int(offset or 0),
            country_codes=[CountryCode(str(c)) for c in (country_codes or ["US"])],
        )
        return _call("institutions_get", request)
    except Exception as exc:
        return _error_payload(exc)


def plaid_get_webhook_verification_key(key_id: str) -> dict[str, Any]:
    """Fetch the JWK Plaid uses to sign webhooks (verify before trusting)."""
    key = _require(key_id, "key_id")
    if key is None:
        return {"ok": False, "error": "key_id is required"}
    try:
        from plaid.legacy.model.webhook_verification_key_get_request import (
            WebhookVerificationKeyGetRequest,
        )

        return _call("webhook_verification_key_get",
                     WebhookVerificationKeyGetRequest(key_id=key))
    except Exception as exc:
        return _error_payload(exc)


# --------------------------------------------------------------------------- #
# memory helpers (backward compatible)
# --------------------------------------------------------------------------- #
def plaid_memory_add(text: str, namespace: str = "plaid") -> str:
    """Add memory using Plaid namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_add(text, ns=namespace)


def plaid_memory_search(query: str, namespace: str = "plaid", k: int = 3) -> list:
    """Search memory using Plaid query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml

    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def plaid_get_info() -> dict[str, Any]:
    """Discovery metadata for the registry / agent."""
    return {
        "name": "Plaid",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_plaid_available(),
        "sdk_surface": "plaid.legacy (stable, documented migration surface of v48)",
        "api_version": _API_VERSION,
        "env_required": list(_ENV_KEYS),
        "env_present": _env_present(),
        "default_env": "sandbox",
        "live_gate": "PLAID_ENV=production + OKTIMAS_ALLOW_LIVE_PLAID=1 (Tier 3)",
        "capabilities": [
            "is_plaid_available",
            "plaid_get_info",
            "plaid_config_summary",
            "plaid_create_link_token",
            "plaid_create_sandbox_public_token",
            "plaid_exchange_public_token",
            "plaid_get_accounts",
            "plaid_get_balance",
            "plaid_get_transactions",
            "plaid_sync_transactions",
            "plaid_get_identity",
            "plaid_get_institutions",
            "plaid_item_remove",
            "plaid_get_webhook_verification_key",
            "plaid_memory_add",
            "plaid_memory_search",
        ],
    }


__all__ = [
    "is_plaid_available",
    "plaid_get_info",
    "plaid_config_summary",
    "plaid_create_link_token",
    "plaid_create_sandbox_public_token",
    "plaid_exchange_public_token",
    "plaid_get_accounts",
    "plaid_get_balance",
    "plaid_get_transactions",
    "plaid_sync_transactions",
    "plaid_get_identity",
    "plaid_get_institutions",
    "plaid_item_remove",
    "plaid_get_webhook_verification_key",
    "plaid_memory_add",
    "plaid_memory_search",
]

# Availability at import time must NOT import the SDK: `is_plaid_available()`
# imports plaid.legacy (and its hundreds of model modules), which cost ~8 s per
# registry start once the programme grew large.  find_spec answers the same
# question in milliseconds; the real import still happens on first tool call.
if _plaid_spec_present():
    _logger.debug("Plaid integration loaded (package %s)", _package_version())
else:
    _logger.debug("plaid-python not installed - Plaid integration is a safe no-op")
