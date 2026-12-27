"""MX Platform integration for OKTIMAS — official ``mx-platform-python`` SDK.

Official artefact
-----------------
* Repo   : https://github.com/mxenabled/mx-platform-python (MIT)
* Package: ``mx-platform-python==1.12.0`` (PyPI)
* Hosts  : https://int-api.mx.com (integration/sandbox), https://api.mx.com (production)
* Auth   : HTTP Basic — Client ID (username) + API Key (password) from dashboard.mx.com

The SDK is generated (urllib3 + pydantic v1-style models). This environment has
pydantic 2.x; imports/models work (with deprecation warnings), so the module is
usable. Installed with ``--no-deps`` to avoid touching shared dependency pins.

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``MX_ENV=sandbox`` → int-api host). Production double-gated:
  ``MX_ENV=production`` + ``MX_ALLOW_LIVE=1``.
* Write calls require ``MX_ALLOW_WRITE=1`` (user/member mutation).
* Secrets only from env: ``MX_CLIENT_ID``, ``MX_API_KEY``; never logged.

Attribution: MX Platform Python — MIT, Copyright MX Technologies Inc.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.mx")

_PACKAGE = "mx-platform-python"
_REPO_URL = "https://github.com/mxenabled/mx-platform-python"
_LICENSE = "MIT"
_HOSTS = {
    "sandbox": "https://int-api.mx.com",
    "production": "https://api.mx.com",
}
_ENV_KEYS = ("MX_CLIENT_ID", "MX_API_KEY", "MX_ENV", "MX_ALLOW_LIVE", "MX_ALLOW_WRITE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import mx_platform_python  # type: ignore
        return mx_platform_python
    except Exception:  # pragma: no cover
        return None


def is_mx_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("MX_ENV") or "sandbox").strip().lower()
    client_id = (os.getenv("MX_CLIENT_ID") or "").strip()
    api_key = (os.getenv("MX_API_KEY") or "").strip()

    if env not in _HOSTS:
        return {"ok": False, "env": env,
                "error": "MX_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not api_key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set MX_CLIENT_ID and MX_API_KEY"}
    if env == "production" and os.getenv("MX_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production MX refused: set MX_ALLOW_LIVE=1 (Tier 3 live banking gate)"}
    if require_write and os.getenv("MX_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set MX_ALLOW_WRITE=1 (mutates external state)"}
    return {"ok": True, "env": env, "client_id": client_id, "api_key": api_key,
            "host": _HOSTS[env]}


def mx_config_summary() -> dict[str, Any]:
    env = (os.getenv("MX_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "host": _HOSTS.get(env, ""),
        "ready": bool(state.get("ok")),
        "client_id_present": bool(os.getenv("MX_CLIENT_ID")),
        "api_key_present": bool(os.getenv("MX_API_KEY")),
        "live_gate": "MX_ALLOW_LIVE=1",
        "write_gate": "MX_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# client + call plumbing
# --------------------------------------------------------------------------- #
def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "mx-platform-python not installed: pip install mx-platform-python==1.12.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, state
    try:
        configuration = sdk.Configuration(username=state["client_id"],
                                          password=state["api_key"],
                                          host=state["host"])
        return sdk.ApiClient(configuration), {"ok": True, "env": state["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        try:
            return to_dict()
        except Exception:
            pass
    if isinstance(value, (dict, list)):
        return value
    return str(value)


def _call(api_name: str, method: str, *args: Any, require_write: bool = False,
          **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        sdk = _sdk()
        api = getattr(sdk, api_name)(client)
        response = getattr(api, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(response)}


def _require(value: Any, label: str) -> str | None:
    text = str(value or "").strip()
    return text or None


# --------------------------------------------------------------------------- #
# users
# --------------------------------------------------------------------------- #
def mx_list_users(page: int = 1, records_per_page: int = 25, email: str = "") -> dict[str, Any]:
    kwargs: dict[str, Any] = {"page": int(page or 1),
                              "records_per_page": int(records_per_page or 25)}
    if email:
        kwargs["email"] = str(email)
    return _call("UsersApi", "list_users", **kwargs)


def mx_read_user(user_guid: str) -> dict[str, Any]:
    user_guid = _require(user_guid, "user_guid")
    if user_guid is None:
        return {"ok": False, "error": "user_guid is required"}
    return _call("UsersApi", "read_user", user_guid=user_guid)


def mx_create_user(email: str, user_id: str = "", is_disabled: bool = False,
                   metadata: str = "") -> dict[str, Any]:
    email = _require(email, "email")
    if email is None:
        return {"ok": False, "error": "email is required"}
    sdk = _sdk()
    if sdk is None:
        return {"ok": False, "error": "mx-platform-python not installed"}
    try:
        body = sdk.UserCreateRequestBody(email=email, id=user_id or None,
                                         is_disabled=bool(is_disabled),
                                         metadata=metadata or None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return _call("UsersApi", "create_user", user_create_request_body=body,
                 require_write=True)


# --------------------------------------------------------------------------- #
# members / accounts / transactions / institutions
# --------------------------------------------------------------------------- #
def mx_list_members(user_guid: str, page: int = 1, records_per_page: int = 25) -> dict[str, Any]:
    user_guid = _require(user_guid, "user_guid")
    if user_guid is None:
        return {"ok": False, "error": "user_guid is required"}
    return _call("MembersApi", "list_members", user_guid=user_guid,
                 page=int(page or 1), records_per_page=int(records_per_page or 25))


def mx_list_accounts(user_guid: str, page: int = 1, records_per_page: int = 25) -> dict[str, Any]:
    user_guid = _require(user_guid, "user_guid")
    if user_guid is None:
        return {"ok": False, "error": "user_guid is required"}
    return _call("AccountsApi", "list_user_accounts", user_guid=user_guid,
                 page=int(page or 1), records_per_page=int(records_per_page or 25))


def mx_list_transactions(user_guid: str, page: int = 1, records_per_page: int = 25,
                         from_date: str = "", to_date: str = "") -> dict[str, Any]:
    user_guid = _require(user_guid, "user_guid")
    if user_guid is None:
        return {"ok": False, "error": "user_guid is required"}
    kwargs: dict[str, Any] = {"user_guid": user_guid, "page": int(page or 1),
                              "records_per_page": int(records_per_page or 25)}
    if from_date:
        kwargs["from_date"] = str(from_date)
    if to_date:
        kwargs["to_date"] = str(to_date)
    return _call("TransactionsApi", "list_transactions", **kwargs)


def mx_list_institutions(name: str = "", iso_country_code: str = "",
                         page: int = 1, records_per_page: int = 25) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"page": int(page or 1),
                              "records_per_page": int(records_per_page or 25)}
    if name:
        kwargs["name"] = str(name)
    if iso_country_code:
        kwargs["iso_country_code"] = [str(iso_country_code)]
    return _call("InstitutionsApi", "list_institutions", **kwargs)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def mx_get_info() -> dict[str, Any]:
    return {
        "name": "MX Platform",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_mx_available(),
        "hosts": dict(_HOSTS),
        "env_required": ["MX_CLIENT_ID", "MX_API_KEY"],
        "env_present": {
            "MX_CLIENT_ID": bool(os.getenv("MX_CLIENT_ID")),
            "MX_API_KEY": bool(os.getenv("MX_API_KEY")),
        },
        "default_env": "sandbox",
        "live_gate": "MX_ENV=production + MX_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "MX_ALLOW_WRITE=1",
        "capabilities": [
            "is_mx_available",
            "mx_config_summary",
            "mx_list_users",
            "mx_read_user",
            "mx_create_user",
            "mx_list_members",
            "mx_list_accounts",
            "mx_list_transactions",
            "mx_list_institutions",
        ],
    }


__all__ = [
    "is_mx_available",
    "mx_get_info",
    "mx_config_summary",
    "mx_list_users",
    "mx_read_user",
    "mx_create_user",
    "mx_list_members",
    "mx_list_accounts",
    "mx_list_transactions",
    "mx_list_institutions",
]
