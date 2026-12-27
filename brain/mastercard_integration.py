"""Mastercard integration for OKTIMAS — official OAuth1 signing + payload encryption.

Official artefacts (MIT)
------------------------
* https://github.com/Mastercard/oauth1-signer-python  (PyPI ``mastercard-oauth1-signer``)
  ``OAuth.get_authorization_header(uri, method, payload, consumer_key, signing_key)``
  supports RSA-SHA256 (default) and RSA-PSS-SHA256.
* https://github.com/Mastercard/client-encryption-python
  (PyPI ``mastercard-client-encryption``) — JWE (RSA-OAEP-256 + A256GCM) and
  field-level encryption configs.

This environment: Python 3.15. Both libraries import successfully; the signer's
PyPI metadata caps at 3.14, so it was installed with
``--ignore-requires-python`` and verified here. ``pycryptodome`` provides the
``Crypto`` module the encryption library needs.

Safety
------
* Import never blocked; missing libraries => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``MASTERCARD_ENV=sandbox``). Production double-gated:
  ``MASTERCARD_ENV=production`` + ``MASTERCARD_ALLOW_LIVE=1``.
* Secrets/keys only from env/paths; never logged or returned.
* This module signs and encrypts; it does not move money.

Attribution: Mastercard OAuth1 Signer and Client Encryption — MIT,
Copyright Mastercard.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.mastercard")

_REPO_SIGNER = "https://github.com/Mastercard/oauth1-signer-python"
_REPO_ENCRYPTION = "https://github.com/Mastercard/client-encryption-python"
_LICENSE = "MIT"
_HOSTS = {
    "sandbox": "https://sandbox.api.mastercard.com",
    "production": "https://api.mastercard.com",
}
_ENV_KEYS = ("MASTERCARD_CONSUMER_KEY", "MASTERCARD_SIGNING_KEY",
             "MASTERCARD_SIGNING_KEY_PASSWORD", "MASTERCARD_ENV",
             "MASTERCARD_ALLOW_LIVE", "MASTERCARD_ENCRYPTION_CERT",
             "MASTERCARD_DECRYPTION_KEY", "MASTERCARD_DECRYPTION_KEY_PASSWORD",
             "MASTERCARD_ENCRYPTED_FIELD", "MASTERCARD_BASE_URL")


# --------------------------------------------------------------------------- #
# availability
# --------------------------------------------------------------------------- #
def _signer() -> Any | None:
    try:
        from oauth1 import authenticationutils  # type: ignore
        from oauth1.oauth import OAuth, SignatureMethod  # type: ignore
        return {"authenticationutils": authenticationutils, "OAuth": OAuth,
                "SignatureMethod": SignatureMethod}
    except Exception:  # pragma: no cover
        return None


def _encryption() -> Any | None:
    try:
        from client_encryption.jwe_encryption import (  # type: ignore
            decrypt_payload, encrypt_payload)
        from client_encryption.jwe_encryption_config import (  # type: ignore
            JweEncryptionConfig)
        return {"encrypt": encrypt_payload, "decrypt": decrypt_payload,
                "config": JweEncryptionConfig}
    except Exception:  # pragma: no cover
        return None


def is_mastercard_available() -> bool:
    return _signer() is not None and _encryption() is not None


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


# --------------------------------------------------------------------------- #
# environment
# --------------------------------------------------------------------------- #
def _env_state() -> dict[str, Any]:
    env = (os.getenv("MASTERCARD_ENV") or "sandbox").strip().lower()
    consumer_key = (os.getenv("MASTERCARD_CONSUMER_KEY") or "").strip()
    signing_key = (os.getenv("MASTERCARD_SIGNING_KEY") or "").strip()
    if env not in _HOSTS:
        return {"ok": False, "env": env,
                "error": "MASTERCARD_ENV must be 'sandbox' or 'production', got %r" % env}
    if not consumer_key or not signing_key:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set MASTERCARD_CONSUMER_KEY and "
                          "MASTERCARD_SIGNING_KEY (PKCS#12 path)")}
    if not os.path.isfile(signing_key):
        return {"ok": False, "env": env, "error": "MASTERCARD_SIGNING_KEY file not found"}
    if env == "production" and os.getenv("MASTERCARD_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Mastercard refused: set MASTERCARD_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "consumer_key": consumer_key,
            "signing_key": signing_key,
            "password": (os.getenv("MASTERCARD_SIGNING_KEY_PASSWORD") or "").strip()}


def mastercard_config_summary() -> dict[str, Any]:
    env = (os.getenv("MASTERCARD_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": (os.getenv("MASTERCARD_BASE_URL") or _HOSTS.get(env, _HOSTS["sandbox"])),
        "ready": bool(state.get("ok")),
        "consumer_key_present": bool(os.getenv("MASTERCARD_CONSUMER_KEY")),
        "signing_key_present": bool(os.getenv("MASTERCARD_SIGNING_KEY")),
        "encryption_cert_present": bool(os.getenv("MASTERCARD_ENCRYPTION_CERT")),
        "decryption_key_present": bool(os.getenv("MASTERCARD_DECRYPTION_KEY")),
        "live_gate": "MASTERCARD_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# OAuth1 signing
# --------------------------------------------------------------------------- #
def mastercard_oauth_header(uri: str, method: str = "GET", payload: Any = None,
                            consumer_key: str = "", signing_key_path: str = "",
                            signing_key_password: str = "",
                            signature_method: str = "RSA-SHA256") -> dict[str, Any]:
    """Build the Mastercard OAuth1 ``Authorization`` header value."""
    signer = _signer()
    if signer is None:
        return {"ok": False,
                "error": "mastercard-oauth1-signer not installed"}
    uri = str(uri or "").strip()
    if not uri:
        return {"ok": False, "error": "uri is required"}
    state = _env_state()
    if not state.get("ok") and not (consumer_key and signing_key_path):
        return dict(state)
    consumer_key = str(consumer_key or state.get("consumer_key") or "").strip()
    signing_key_path = str(signing_key_path or state.get("signing_key") or "").strip()
    password = (str(signing_key_password) if signing_key_password is not None
                else state.get("password") or "")
    try:
        signing_key = signer["authenticationutils"].load_signing_key(signing_key_path, password)
        method_name = "RSA_PSS_SHA256" if str(signature_method).upper() == "RSA-PSS-SHA256" else "RSA_SHA256"
        header = signer["OAuth"].get_authorization_header(
            uri, str(method or "GET").upper(), payload, consumer_key, signing_key,
            getattr(signer["SignatureMethod"], method_name))
        return {"ok": True, "authorization": header,
                "signature_method": method_name.replace("_", "-")}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# JWE payload encryption / decryption
# --------------------------------------------------------------------------- #
def _encryption_config(to_encrypt: Mapping[str, str] | None = None,
                       to_decrypt: Mapping[str, str] | None = None) -> dict[str, Any]:
    enc = _encryption()
    if enc is None:
        return {"ok": False, "error": "mastercard-client-encryption not installed"}
    cert = (os.getenv("MASTERCARD_ENCRYPTION_CERT") or "").strip()
    key = (os.getenv("MASTERCARD_DECRYPTION_KEY") or "").strip()
    if not cert or not key:
        return {"ok": False,
                "error": ("missing encryption config: set MASTERCARD_ENCRYPTION_CERT "
                          "(PEM/DER) and MASTERCARD_DECRYPTION_KEY")}
    conf: dict[str, Any] = {
        "paths": {"$": {"toEncrypt": dict(to_encrypt or {}),
                        "toDecrypt": dict(to_decrypt or {})}},
        "encryptionCertificate": cert,
        "decryptionKey": key,
        "encryptedValueFieldName": (os.getenv("MASTERCARD_ENCRYPTED_FIELD")
                                    or "encryptedPayload"),
    }
    password = (os.getenv("MASTERCARD_DECRYPTION_KEY_PASSWORD") or "").strip()
    if password:
        conf["decryptionKeyPassword"] = password
    try:
        return {"ok": True, "config": enc["config"](conf), "lib": enc}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mastercard_jwe_encrypt(payload: Any, fields: Mapping[str, str]) -> dict[str, Any]:
    """Encrypt given payload fields (JWE). ``fields`` maps field path -> target path."""
    built = _encryption_config(to_encrypt=fields)
    if not built.get("ok"):
        return built
    try:
        return {"ok": True, "data": built["lib"]["encrypt"](payload, built["config"])}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def mastercard_jwe_decrypt(payload: Any, fields: Mapping[str, str]) -> dict[str, Any]:
    """Decrypt given payload fields (JWE). ``fields`` maps encrypted path -> target path."""
    built = _encryption_config(to_decrypt=fields)
    if not built.get("ok"):
        return built
    try:
        return {"ok": True, "data": built["lib"]["decrypt"](payload, built["config"])}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# signed API request
# --------------------------------------------------------------------------- #
def mastercard_api_request(method: str, path: str, payload: Any = None) -> dict[str, Any]:
    """Signed Mastercard API request (sandbox default; production gated)."""
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    base = (os.getenv("MASTERCARD_BASE_URL") or _HOSTS[state["env"]]).rstrip("/")
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    uri = base + path
    special = {"ok": True, "authorization": "", "signature_method": ""}
    try:
        signing_key = _signer()["authenticationutils"].load_signing_key(
            state["signing_key"], state["password"])
        special = _signer()["OAuth"].get_authorization_header(
            uri, str(method or "GET").upper(), payload, state["consumer_key"],
            signing_key)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    headers = {"Authorization": special if isinstance(special, str) else special.get("authorization", "")}
    headers["Content-Type"] = "application/json; charset=utf-8"
    body = None
    if payload is not None:
        import json as _json
        body = _json.dumps(payload)
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(str(method or "GET").upper(), uri,
                                      headers=headers, content=body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def mastercard_get_info() -> dict[str, Any]:
    return {
        "name": "Mastercard",
        "repos": {"signer": _REPO_SIGNER, "encryption": _REPO_ENCRYPTION},
        "license": _LICENSE,
        "available": is_mastercard_available(),
        "hosts": dict(_HOSTS),
        "env_required": ["MASTERCARD_CONSUMER_KEY", "MASTERCARD_SIGNING_KEY"],
        "env_present": {
            "MASTERCARD_CONSUMER_KEY": bool(os.getenv("MASTERCARD_CONSUMER_KEY")),
            "MASTERCARD_SIGNING_KEY": bool(os.getenv("MASTERCARD_SIGNING_KEY")),
        },
        "default_env": "sandbox",
        "live_gate": "MASTERCARD_ENV=production + MASTERCARD_ALLOW_LIVE=1 (Tier 3)",
        "encryption": "JWE RSA-OAEP-256 + A256GCM via official client-encryption",
        "capabilities": [
            "is_mastercard_available",
            "mastercard_config_summary",
            "mastercard_oauth_header",
            "mastercard_jwe_encrypt",
            "mastercard_jwe_decrypt",
            "mastercard_api_request",
        ],
    }


__all__ = [
    "is_mastercard_available",
    "mastercard_get_info",
    "mastercard_config_summary",
    "mastercard_oauth_header",
    "mastercard_jwe_encrypt",
    "mastercard_jwe_decrypt",
    "mastercard_api_request",
]
