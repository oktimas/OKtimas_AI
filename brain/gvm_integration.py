"""Greenbone Vulnerability Manager (GVM / OpenVAS) integration for OKTIMAS.

Row #423 (`greenbone/*`). Official Greenbone Python library **python-gvm**
(PyPI; GMP protocol over TLS).

Verified API (2026-12-19):
* ``gvm.connections.TLSConnection(hostname=..., port=9390, certfile=..., keyfile=...,
  cafile=..., timeout=...)``
* ``gvm.protocols.gmp.Gmp(connection)`` — context manager; methods include
  ``get_version()``, ``get_targets()``, ``get_tasks()``, ``get_reports()``,
  ``get_scan_configs()``.

Safety
------
* Import never blocked; library missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``GVM_ENV=sandbox``). Production double-gated:
  ``GVM_ENV=production`` + ``GVM_ALLOW_LIVE=1`` (Tier 3).
* Write/scan-start calls require ``GVM_ALLOW_WRITE=1``.
* Credentials only from env: ``GVM_HOST``, ``GVM_PORT``, ``GVM_USERNAME``,
  ``GVM_PASSWORD``, plus optional ``GVM_CERTFILE``/``GVM_KEYFILE``/``GVM_CAFILE``.
"""

from __future__ import annotations

import logging
import os
from typing import Any

_logger = logging.getLogger("oktimas.gvm")

_PACKAGE = "python-gvm"
_LICENSE = "GPL-3.0 (library)"
_REPO = "https://github.com/greenbone/python-gvm"
_ENV_KEYS = ("GVM_HOST", "GVM_PORT", "GVM_USERNAME", "GVM_PASSWORD",
             "GVM_CERTFILE", "GVM_KEYFILE", "GVM_CAFILE",
             "GVM_ENV", "GVM_ALLOW_LIVE", "GVM_ALLOW_WRITE")


def _sdk() -> Any | None:
    try:
        from gvm.connections import TLSConnection  # type: ignore
        from gvm.protocols.gmp import Gmp  # type: ignore
        return {"TLSConnection": TLSConnection, "Gmp": Gmp}
    except Exception:  # pragma: no cover
        return None


def is_gvm_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("GVM_ENV") or "sandbox").strip().lower()
    host = (os.getenv("GVM_HOST") or "").strip()
    user = (os.getenv("GVM_USERNAME") or "").strip()
    password = (os.getenv("GVM_PASSWORD") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "GVM_ENV must be 'sandbox' or 'production', got %r" % env}
    if not host or not user or not password:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set GVM_HOST, GVM_USERNAME and "
                          "GVM_PASSWORD")}
    if env == "production" and os.getenv("GVM_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production GVM refused: set GVM_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("GVM_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set GVM_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "host": host,
            "port": int(os.getenv("GVM_PORT") or 9390),
            "username": user, "password": password}


def gvm_config_summary() -> dict[str, Any]:
    env = (os.getenv("GVM_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "host_present": bool(os.getenv("GVM_HOST")),
        "username_present": bool(os.getenv("GVM_USERNAME")),
        "password_present": bool(os.getenv("GVM_PASSWORD")),
        "certfile_present": bool(os.getenv("GVM_CERTFILE")),
        "live_gate": "GVM_ENV=production + GVM_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "GVM_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def gvm_call(method: str, *args: Any, require_write: bool = False) -> dict[str, Any]:
    """Call a GMP method on the configured GVM socket (TLS)."""
    sdk = _sdk()
    if sdk is None:
        return {"ok": False, "error": "python-gvm not installed: pip install python-gvm==27.12.0"}
    state = _env_state(require_write=require_write)
    if not state.get("ok"):
        return dict(state)
    certfile = (os.getenv("GVM_CERTFILE") or "").strip() or None
    keyfile = (os.getenv("GVM_KEYFILE") or "").strip() or None
    cafile = (os.getenv("GVM_CAFILE") or "").strip() or None
    try:
        connection = sdk["TLSConnection"](
            hostname=state["host"], port=state["port"],
            certfile=certfile, keyfile=keyfile, cafile=cafile, timeout=30)
        with sdk["Gmp"](connection, username=state["username"],
                        password=state["password"]) as gmp:
            target = getattr(gmp, str(method or ""), None)
            if target is None:
                return {"ok": False, "error": f"unknown GMP method {method!r}"}
            result = target(*args)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": state["env"], "method": method,
            "data": str(result)[:20000]}


def gvm_get_version() -> dict[str, Any]:
    return gvm_call("get_version")


def gvm_get_targets() -> dict[str, Any]:
    return gvm_call("get_targets")


def gvm_get_tasks() -> dict[str, Any]:
    return gvm_call("get_tasks")


def gvm_get_reports() -> dict[str, Any]:
    return gvm_call("get_reports")


def gvm_get_scan_configs() -> dict[str, Any]:
    return gvm_call("get_scan_configs")


def gvm_start_task(task_id: str) -> dict[str, Any]:
    task_id = str(task_id or "").strip()
    if not task_id:
        return {"ok": False, "error": "task_id is required"}
    return gvm_call("start_task", task_id, require_write=True)


def gvm_get_info() -> dict[str, Any]:
    return {
        "name": "Greenbone Vulnerability Manager (GVM / OpenVAS)",
        "repo": _REPO,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_gvm_available(),
        "env_required": ["GVM_HOST", "GVM_USERNAME", "GVM_PASSWORD"],
        "env_present": {
            "GVM_HOST": bool(os.getenv("GVM_HOST")),
            "GVM_USERNAME": bool(os.getenv("GVM_USERNAME")),
            "GVM_PASSWORD": bool(os.getenv("GVM_PASSWORD")),
        },
        "default_env": "sandbox",
        "live_gate": "GVM_ENV=production + GVM_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "GVM_ALLOW_WRITE=1",
        "capabilities": [
            "is_gvm_available",
            "gvm_config_summary",
            "gvm_call",
            "gvm_get_version",
            "gvm_get_targets",
            "gvm_get_tasks",
            "gvm_get_reports",
            "gvm_get_scan_configs",
            "gvm_start_task",
        ],
    }


__all__ = [
    "is_gvm_available",
    "gvm_get_info",
    "gvm_config_summary",
    "gvm_call",
    "gvm_get_version",
    "gvm_get_targets",
    "gvm_get_tasks",
    "gvm_get_reports",
    "gvm_get_scan_configs",
    "gvm_start_task",
]
