"""LDAP directory integration for OKTIMAS — rows #446 (389 DS) & #447 (OpenLDAP).

Uses the standard ``ldap3`` Python library (LGPL — import only, no code copied).
Read-only directory queries (search, whoami, root DSE) — koi modification nahi.

Verified ldap3 usage (2026-12-20):
    from ldap3 import Server, Connection, ALL, SUBTREE
    server = Server(host, port=..., use_ssl=..., get_info=ALL)
    conn = Connection(server, user=bind_dn, password=..., auto_bind=True)
    conn.search(base_dn, "(objectClass=*)", search_scope=SUBTREE, attributes=[...], size_limit=50)
    conn.entries / conn.extend.standard.who_am_i()

Safety
------
* Import never blocked; ldap3 missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``LDAP_ENV=sandbox``). Production double-gated:
  ``LDAP_ENV=production`` + ``LDAP_ALLOW_LIVE=1`` (Tier 3).
* Read-only: no add/modify/delete functions exposed.
* Credentials only from env: ``LDAP_SERVER`` (e.g. ldap://host:389 or host),
  ``LDAP_BIND_DN``, ``LDAP_PASSWORD``, ``LDAP_BASE_DN``, optional
  ``LDAP_PORT``, ``LDAP_USE_SSL``, ``LDAP_START_TLS``.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Iterable
from urllib.parse import urlsplit

_logger = logging.getLogger("oktimas.ldap")

_LICENSE = "uses ldap3 (LGPL-3.0, import only)"
_REPOS = {"389ds": "https://github.com/389ds/389-ds-base",
          "openldap": "https://github.com/openldap/openldap"}
_ENV_KEYS = ("LDAP_SERVER", "LDAP_PORT", "LDAP_BIND_DN", "LDAP_PASSWORD",
             "LDAP_BASE_DN", "LDAP_USE_SSL", "LDAP_START_TLS",
             "LDAP_ENV", "LDAP_ALLOW_LIVE")


def _sdk() -> Any | None:
    try:
        import ldap3  # type: ignore
        return ldap3
    except Exception:  # pragma: no cover
        return None


def is_ldap_available() -> bool:
    return _sdk() is not None


def _env_state() -> dict[str, Any]:
    env = (os.getenv("LDAP_ENV") or "sandbox").strip().lower()
    server = (os.getenv("LDAP_SERVER") or "").strip()
    bind_dn = (os.getenv("LDAP_BIND_DN") or "").strip()
    password = (os.getenv("LDAP_PASSWORD") or "")
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "LDAP_ENV must be 'sandbox' or 'production', got %r" % env}
    if not server:
        return {"ok": False, "env": env,
                "error": "missing credentials: set LDAP_SERVER"}
    if not bind_dn or not password:
        return {"ok": False, "env": env,
                "error": "missing credentials: set LDAP_BIND_DN and LDAP_PASSWORD"}
    if env == "production" and os.getenv("LDAP_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production LDAP refused: set LDAP_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "server": _parse_server(server),
            "bind_dn": bind_dn, "password": password,
            "base_dn": (os.getenv("LDAP_BASE_DN") or "").strip()}


def _parse_server(value: str) -> dict[str, Any]:
    """Parse LDAP_SERVER (ldap://host:389, ldaps://host:636 or host)."""
    raw = str(value or "").strip()
    if "://" not in raw:
        raw = "ldap://" + raw
    parts = urlsplit(raw)
    use_ssl = parts.scheme.lower() == "ldaps"
    port = parts.port or (636 if use_ssl else 389)
    return {"host": parts.hostname or "", "port": port, "use_ssl": use_ssl}


def ldap_config_summary() -> dict[str, Any]:
    env = (os.getenv("LDAP_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "server_present": bool(os.getenv("LDAP_SERVER")),
        "bind_dn_present": bool(os.getenv("LDAP_BIND_DN")),
        "base_dn_present": bool(os.getenv("LDAP_BASE_DN")),
        "live_gate": "LDAP_ENV=production + LDAP_ALLOW_LIVE=1 (Tier 3)",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _connection() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False, "error": "ldap3 not installed: pip install ldap3"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    srv = state["server"]
    try:
        server = sdk.Server(srv["host"], port=srv["port"], use_ssl=srv["use_ssl"],
                            get_info=sdk.ALL, connect_timeout=10)
        conn = sdk.Connection(server, user=state["bind_dn"], password=state["password"],
                              auto_bind=sdk.AUTO_BIND_NO_TLS if not srv["use_ssl"] else True,
                              receive_timeout=15)
        if not srv["use_ssl"] and os.getenv("LDAP_START_TLS") == "1":
            conn.start_tls()
        if not conn.bind():
            return None, {"ok": False, "error": f"bind failed: {getattr(conn, 'result', {})}"}
        return conn, {"ok": True, "env": state["env"], "base_dn": state["base_dn"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def ldap_whoami() -> dict[str, Any]:
    conn, info = _connection()
    if conn is None:
        return info
    try:
        result = conn.extend.standard.who_am_i()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        try:
            conn.unbind()
        except Exception:
            pass
    return {"ok": True, "env": info.get("env"), "whoami": str(result)}

def ldap_root_dse() -> dict[str, Any]:
    conn, info = _connection()
    if conn is None:
        return info
    try:
        srv = conn.server
        dsa = getattr(srv.info, "other", {}) if getattr(srv, "info", None) else {}
        naming = list(getattr(srv.info, "naming_contexts", []) or []) if getattr(srv, "info", None) else []
        vendors = str(getattr(srv.info, "vendor_name", "") or "")
        version = str(getattr(srv.info, "vendor_version", "") or "")
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        try:
            conn.unbind()
        except Exception:
            pass
    return {"ok": True, "env": info.get("env"), "vendor_name": vendors,
            "vendor_version": version,
            "naming_contexts": [str(n) for n in naming][:20]}


def ldap_search(base_dn: str = "", ldap_filter: str = "(objectClass=*)",
                attributes: Iterable[str] | None = None,
                size_limit: int = 50) -> dict[str, Any]:
    """Read-only LDAP search; returns entry dicts (capped)."""
    conn, info = _connection()
    if conn is None:
        return info
    base = str(base_dn or info.get("base_dn") or "").strip()
    if not base:
        try:
            conn.unbind()
        except Exception:
            pass
        return {"ok": False, "error": "base_dn is required (arg or LDAP_BASE_DN)"}
    filt = str(ldap_filter or "(objectClass=*)")
    attrs = list(attributes) if attributes else None
    sdk = _sdk()
    try:
        ok = conn.search(base, filt, search_scope=sdk.SUBTREE,
                         attributes=attrs, size_limit=int(size_limit or 50))
        rows = []
        for entry in list(conn.entries)[: int(size_limit or 50)]:
            try:
                rows.append(entry.entry_attributes_as_dict)
            except Exception:
                rows.append({"dn": str(getattr(entry, "entry_dn", ""))})
        return {"ok": bool(ok), "env": info.get("env"), "base_dn": base,
                "count": len(rows), "entries": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        try:
            conn.unbind()
        except Exception:
            pass


def ldap_get_info() -> dict[str, Any]:
    return {
        "name": "LDAP directory (389 Directory Server / OpenLDAP)",
        "license": _LICENSE,
        "repos": dict(_REPOS),
        "available": is_ldap_available(),
        "env_required": ["LDAP_SERVER", "LDAP_BIND_DN", "LDAP_PASSWORD"],
        "env_present": {
            "LDAP_SERVER": bool(os.getenv("LDAP_SERVER")),
            "LDAP_BIND_DN": bool(os.getenv("LDAP_BIND_DN")),
            "LDAP_PASSWORD": bool(os.getenv("LDAP_PASSWORD")),
        },
        "default_env": "sandbox",
        "live_gate": "LDAP_ENV=production + LDAP_ALLOW_LIVE=1 (Tier 3)",
        "read_only": True,
        "capabilities": [
            "is_ldap_available",
            "ldap_config_summary",
            "ldap_whoami",
            "ldap_root_dse",
            "ldap_search",
        ],
    }


__all__ = [
    "is_ldap_available",
    "ldap_config_summary",
    "ldap_whoami",
    "ldap_root_dse",
    "ldap_search",
    "ldap_get_info",
]
