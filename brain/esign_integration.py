"""E-signature integration for OKTIMAS — rows #599–#602.

| Row | Platform | Binding | Base URL |
|---|---|---|---|
| 599 | DocuSign eSignature | official ``docusign-esign==9.0.0`` SDK | https://demo.docusign.net/restapi (sandbox) / https://www.docusign.net/restapi |
| 600 | Dropbox Sign (HelloSign) | official ``dropbox-sign==2.1.0`` SDK | https://api.hellosign.com/v3 |
| 601 | Adobe Sign | clean-room native REST (httpx) | https://api.na1.echosign.com/api/rest/v6 (override ADOBE_SIGN_BASE_URL) |
| 602 | SignNow | clean-room native REST (httpx) | https://api.signnow.com (override SIGNNOW_BASE_URL) |

Auth (tokens only from env, never logged):
* DocuSign    : ``DOCUSIGN_ACCESS_TOKEN`` + ``DOCUSIGN_ACCOUNT_ID`` (+ host via ``DOCUSIGN_BASE_URL``)
* Dropbox Sign: ``DROPBOX_SIGN_ACCESS_TOKEN`` (+ optional account_id in calls)
* Adobe Sign  : ``ADOBE_SIGN_ACCESS_TOKEN``
* SignNow     : ``SIGNNOW_ACCESS_TOKEN``

Safety
------
* Import never blocked; missing SDK/token => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``ESIGN_ENV=sandbox``). Production double-gated:
  ``ESIGN_ENV=production`` + ``ESIGN_ALLOW_LIVE=1`` (Tier 3).
* Send/create (write) calls require ``ESIGN_ALLOW_WRITE=1`` — sending an
  envelope is an external, legal-action side effect.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.esign")

_REPOS = {
    "docusign": "https://github.com/docusign/docusign-esign-python-client",
    "dropbox_sign": "https://github.com/hellosign/dropbox-sign-python",
    "adobe_sign": "https://github.com/adobe",
    "signnow": "https://github.com/signnow",
}
_LICENSES = {"docusign": "MIT", "dropbox_sign": "MIT",
             "adobe_sign": "API docs (clean-room)", "signnow": "API docs (clean-room)"}
_ENV_KEYS = ("ESIGN_ENV", "ESIGN_ALLOW_LIVE", "ESIGN_ALLOW_WRITE",
             "DOCUSIGN_ACCESS_TOKEN", "DOCUSIGN_ACCOUNT_ID", "DOCUSIGN_BASE_URL",
             "DROPBOX_SIGN_ACCESS_TOKEN", "ADOBE_SIGN_ACCESS_TOKEN",
             "ADOBE_SIGN_BASE_URL", "SIGNNOW_ACCESS_TOKEN", "SIGNNOW_BASE_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_esign_available() -> bool:
    return _httpx() is not None


def _env_state(require_write: bool = False, platform: str = "") -> dict[str, Any]:
    env = (os.getenv("ESIGN_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "ESIGN_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("ESIGN_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production e-sign refused: set ESIGN_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("ESIGN_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set ESIGN_ALLOW_WRITE=1 (envelope send is external)"}
    return {"ok": True, "env": env}


def esign_config_summary() -> dict[str, Any]:
    env = (os.getenv("ESIGN_ENV") or "sandbox").strip().lower()
    return {
        "env": env,
        "docusign_token_present": bool(os.getenv("DOCUSIGN_ACCESS_TOKEN")),
        "docusign_account_present": bool(os.getenv("DOCUSIGN_ACCOUNT_ID")),
        "dropbox_sign_token_present": bool(os.getenv("DROPBOX_SIGN_ACCESS_TOKEN")),
        "adobe_sign_token_present": bool(os.getenv("ADOBE_SIGN_ACCESS_TOKEN")),
        "signnow_token_present": bool(os.getenv("SIGNNOW_ACCESS_TOKEN")),
        "live_gate": "ESIGN_ENV=production + ESIGN_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "ESIGN_ALLOW_WRITE=1",
    }


# --------------------------------------------------------------------------- #
# DocuSign (#599) — official SDK
# --------------------------------------------------------------------------- #
def _docusign_sdk() -> Any | None:
    try:
        import docusign_esign  # type: ignore
        return docusign_esign
    except Exception:  # pragma: no cover
        return None


def _docu_state(require_write: bool = False) -> dict[str, Any]:
    gate = _env_state(require_write=require_write, platform="docusign")
    if not gate.get("ok"):
        return gate
    token = (os.getenv("DOCUSIGN_ACCESS_TOKEN") or "").strip()
    account = (os.getenv("DOCUSIGN_ACCOUNT_ID") or "").strip()
    if not token or not account:
        return {"ok": False, "env": gate["env"],
                "error": "missing credentials: set DOCUSIGN_ACCESS_TOKEN and DOCUSIGN_ACCOUNT_ID"}
    return {"ok": True, "env": gate["env"], "token": token, "account_id": account}


def docusign_build_client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _docusign_sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "docusign-esign not installed: pip install docusign-esign==9.0.0"}
    state = _docu_state()
    if not state.get("ok"):
        return None, state
    host = (os.getenv("DOCUSIGN_BASE_URL") or "https://demo.docusign.net/restapi").strip()
    try:
        api_client = sdk.ApiClient(host=host)
        api_client.set_default_header("Authorization", "Bearer " + state["token"])
        return api_client, {"ok": True, "env": state["env"], "host": host}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _ds_plain(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool, list)):
        return obj
    for attr in ("to_dict", "dict"):
        fn = getattr(obj, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    if isinstance(obj, dict):
        return obj
    data = getattr(obj, "__dict__", None)
    return data if isinstance(data, dict) else str(obj)


def docusign_list_envelopes(from_date: str = "", account_id: str = "") -> dict[str, Any]:
    """List envelopes via EnvelopesApi.list_status_changes (official SDK)."""
    client, info = docusign_build_client()
    if client is None:
        return info
    state = _docu_state()
    account = str(account_id or state.get("account_id") or "").strip()
    if not account:
        return {"ok": False, "error": "account_id is required"}
    sdk = _docusign_sdk()
    try:
        api = sdk.EnvelopesApi(client)
        kwargs = {}
        if from_date:
            kwargs["from_date"] = str(from_date)
        result = api.list_status_changes(account, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _ds_plain(result)}


def docusign_get_envelope(envelope_id: str, account_id: str = "") -> dict[str, Any]:
    envelope_id = str(envelope_id or "").strip()
    if not envelope_id:
        return {"ok": False, "error": "envelope_id is required"}
    client, info = docusign_build_client()
    if client is None:
        return info
    account = str(account_id or os.getenv("DOCUSIGN_ACCOUNT_ID") or "").strip()
    sdk = _docusign_sdk()
    try:
        result = sdk.EnvelopesApi(client).get_envelope(account, envelope_id)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _ds_plain(result)}


def docusign_send_envelope(envelope_data: Mapping[str, Any],
                           account_id: str = "") -> dict[str, Any]:
    """Create + send an envelope (write gate). envelope_data: subject/status/documents/recipients..."""
    if not isinstance(envelope_data, Mapping):
        return {"ok": False, "error": "envelope_data must be a mapping"}
    gate = _env_state(require_write=True, platform="docusign")
    if not gate.get("ok"):
        return gate
    client, info = docusign_build_client()
    if client is None:
        return info
    account = str(account_id or os.getenv("DOCUSIGN_ACCOUNT_ID") or "").strip()
    sdk = _docusign_sdk()
    try:
        definition = sdk.EnvelopeDefinition(**dict(envelope_data))
        result = sdk.EnvelopesApi(client).create_envelope(
            account, envelope_definition=definition)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _ds_plain(result)}


# --------------------------------------------------------------------------- #
# Dropbox Sign (#600) — official SDK
# --------------------------------------------------------------------------- #
def _dbs_sdk() -> Any | None:
    try:
        import dropbox_sign  # type: ignore
        return dropbox_sign
    except Exception:  # pragma: no cover
        return None


def _dbs_state(require_write: bool = False) -> dict[str, Any]:
    gate = _env_state(require_write=require_write, platform="dropbox_sign")
    if not gate.get("ok"):
        return gate
    token = (os.getenv("DROPBOX_SIGN_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "env": gate["env"],
                "error": "missing credentials: set DROPBOX_SIGN_ACCESS_TOKEN"}
    return {"ok": True, "env": gate["env"], "token": token}


def dropbox_sign_build_client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _dbs_sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "dropbox-sign not installed: pip install dropbox-sign==2.1.0"}
    state = _dbs_state()
    if not state.get("ok"):
        return None, state
    try:
        config = sdk.Configuration(host="https://api.hellosign.com/v3",
                                   access_token=state["token"])
        client = sdk.ApiClient(config)
        return client, {"ok": True, "env": state["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _dbs_plain(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool, list, dict)):
        return obj
    for attr in ("to_dict", "dict"):
        fn = getattr(obj, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    data = getattr(obj, "__dict__", None)
    return data if isinstance(data, dict) else str(obj)


def dropbox_sign_list(account_id: str = "") -> dict[str, Any]:
    client, info = dropbox_sign_build_client()
    if client is None:
        return info
    sdk = _dbs_sdk()
    try:
        api = sdk.SignatureRequestApi(client)
        result = api.signature_request_list(account_id or None)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _dbs_plain(result)}


def dropbox_sign_get(signature_request_id: str) -> dict[str, Any]:
    signature_request_id = str(signature_request_id or "").strip()
    if not signature_request_id:
        return {"ok": False, "error": "signature_request_id is required"}
    client, info = dropbox_sign_build_client()
    if client is None:
        return info
    sdk = _dbs_sdk()
    try:
        result = sdk.SignatureRequestApi(client).signature_request_get(signature_request_id)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _dbs_plain(result)}


def dropbox_sign_send(request_data: Mapping[str, Any]) -> dict[str, Any]:
    """Send a signature request via official SDK (write gate)."""
    if not isinstance(request_data, Mapping):
        return {"ok": False, "error": "request_data must be a mapping"}
    gate = _env_state(require_write=True, platform="dropbox_sign")
    if not gate.get("ok"):
        return gate
    sdk = _dbs_sdk()
    if sdk is None:
        return {"ok": False, "error": "dropbox-sign not installed"}
    client, info = dropbox_sign_build_client()
    if client is None:
        return info
    try:
        model = sdk.SignatureRequestSendRequest(**dict(request_data))
        result = sdk.SignatureRequestApi(client).signature_request_send(
            signature_request_send_request=model)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _dbs_plain(result)}


# --------------------------------------------------------------------------- #
# Adobe Sign (#601) — clean-room REST
# --------------------------------------------------------------------------- #
def _adobe_base() -> str:
    return (os.getenv("ADOBE_SIGN_BASE_URL") or "https://api.na1.echosign.com/api/rest/v6").rstrip("/")


def adobe_sign_build_request(path: str, method: str = "GET", params: Mapping[str, Any] | None = None,
                             body: Any = None, require_write: bool = False) -> dict[str, Any]:
    gate = _env_state(require_write=require_write, platform="adobe_sign")
    if not gate.get("ok"):
        return gate
    token = (os.getenv("ADOBE_SIGN_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "env": gate["env"],
                "error": "missing credentials: set ADOBE_SIGN_ACCESS_TOKEN"}
    p = str(path or "").strip()
    if not p:
        return {"ok": False, "error": "path is required"}
    if not p.startswith("/"):
        p = "/" + p
    url = _adobe_base() + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        import json as _json
        payload = body if isinstance(body, str) else _json.dumps(body, separators=(",", ":"))
    return {"ok": True, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "body": payload, "env": gate["env"]}


def _adobe_call(method: str, path: str, *, params: Mapping[str, Any] | None = None,
                body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = adobe_sign_build_request(path, method=method, params=params, body=body,
                                     require_write=require_write)
    if not built.get("ok"):
        return built
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(built["method"], built["url"], headers=built["headers"],
                                      content=built["body"].encode("utf-8") if built["body"] else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": built["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def adobe_sign_get_user() -> dict[str, Any]:
    return _adobe_call("GET", "/users/me")


def adobe_sign_list_agreements() -> dict[str, Any]:
    return _adobe_call("GET", "/agreements")


def adobe_sign_get_agreement(agreement_id: str) -> dict[str, Any]:
    agreement_id = str(agreement_id or "").strip()
    if not agreement_id:
        return {"ok": False, "error": "agreement_id is required"}
    return _adobe_call("GET", f"/agreements/{quote(agreement_id, safe='')}")


# --------------------------------------------------------------------------- #
# SignNow (#602) — clean-room REST
# --------------------------------------------------------------------------- #
def _signnow_base() -> str:
    return (os.getenv("SIGNNOW_BASE_URL") or "https://api.signnow.com").rstrip("/")


def signnow_build_request(path: str, method: str = "GET", params: Mapping[str, Any] | None = None,
                          body: Any = None, require_write: bool = False) -> dict[str, Any]:
    gate = _env_state(require_write=require_write, platform="signnow")
    if not gate.get("ok"):
        return gate
    token = (os.getenv("SIGNNOW_ACCESS_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "env": gate["env"],
                "error": "missing credentials: set SIGNNOW_ACCESS_TOKEN"}
    p = str(path or "").strip()
    if not p:
        return {"ok": False, "error": "path is required"}
    if not p.startswith("/"):
        p = "/" + p
    url = _signnow_base() + p
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        import json as _json
        payload = body if isinstance(body, str) else _json.dumps(body, separators=(",", ":"))
    return {"ok": True, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "body": payload, "env": gate["env"]}


def _signnow_call(method: str, path: str, *, params: Mapping[str, Any] | None = None,
                  require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = signnow_build_request(path, method=method, params=params, require_write=require_write)
    if not built.get("ok"):
        return built
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(built["method"], built["url"], headers=built["headers"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": built["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def signnow_get_user() -> dict[str, Any]:
    return _signnow_call("GET", "/user")


def signnow_list_documents() -> dict[str, Any]:
    return _signnow_call("GET", "/document")


def signnow_get_document(document_id: str) -> dict[str, Any]:
    document_id = str(document_id or "").strip()
    if not document_id:
        return {"ok": False, "error": "document_id is required"}
    return _signnow_call("GET", f"/document/{quote(document_id, safe='')}")


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def esign_get_info() -> dict[str, Any]:
    docusign_sdk = _docusign_sdk() is not None
    dbs_sdk = _dbs_sdk() is not None
    return {
        "name": "OKTIMAS e-signature platforms (DocuSign, Dropbox Sign, Adobe Sign, SignNow)",
        "repos": dict(_REPOS),
        "licenses": dict(_LICENSES),
        "available": is_esign_available(),
        "sdk_available": {"docusign": docusign_sdk, "dropbox_sign": dbs_sdk},
        "default_env": "sandbox",
        "live_gate": "ESIGN_ENV=production + ESIGN_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "ESIGN_ALLOW_WRITE=1",
        "capabilities": [
            "is_esign_available", "esign_config_summary",
            "docusign_build_client", "docusign_list_envelopes", "docusign_get_envelope",
            "docusign_send_envelope",
            "dropbox_sign_build_client", "dropbox_sign_list", "dropbox_sign_get",
            "dropbox_sign_send",
            "adobe_sign_build_request", "adobe_sign_get_user", "adobe_sign_list_agreements",
            "adobe_sign_get_agreement",
            "signnow_build_request", "signnow_get_user", "signnow_list_documents",
            "signnow_get_document",
        ],
    }


__all__ = [
    "is_esign_available", "esign_config_summary", "esign_get_info",
    "docusign_build_client", "docusign_list_envelopes", "docusign_get_envelope",
    "docusign_send_envelope",
    "dropbox_sign_build_client", "dropbox_sign_list", "dropbox_sign_get",
    "dropbox_sign_send",
    "adobe_sign_build_request", "adobe_sign_get_user", "adobe_sign_list_agreements",
    "adobe_sign_get_agreement",
    "signnow_build_request", "signnow_get_user", "signnow_list_documents",
    "signnow_get_document",
]
