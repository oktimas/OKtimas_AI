"""Celery integration for OKTIMAS.

Provides select Celery capabilities integrated into the OKTIMAS framework.
Celery is a distributed task queue for Python.

License: BSD-3-Clause (compatible with OKTIMAS)
Original: https://github.com/celery/celery
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

_CELERY_AVAILABLE = False

try:
    import celery
    _CELERY_AVAILABLE = True
except Exception:
    _CELERY_AVAILABLE = False

_logger = logging.getLogger("oktimas.celery")


def is_celery_available() -> bool:
    """Check if Celery is available in the current environment."""
    return _CELERY_AVAILABLE


def celery_memory_add(text: str, namespace: str = "celery") -> str:
    """Add memory using Celery format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def celery_memory_search(query: str, namespace: str = "celery", k: int = 3) -> list:
    """Search memory using Celery query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def _local_celery_app():
    if not _CELERY_AVAILABLE:
        raise RuntimeError("Celery is unavailable; install the optional `celery` extra")
    from celery import Celery

    app = Celery(
        "oktimas",
        broker="amqp://guest:guest@127.0.0.1:5672//",
        backend=None,
    )
    app.conf.update(
        broker_connection_timeout=2,
        broker_connection_retry_on_startup=False,
        task_publish_retry=False,
    )
    return app


def celery_get_info() -> dict:
    """Return real package metadata; does not imply a broker or worker is online."""
    info = {
        "name": "Celery",
        "repo": "https://github.com/celery/celery",
        "license": "BSD-3-Clause",
        "available": _CELERY_AVAILABLE,
        "broker_reachable": None,
        "capabilities": [
            "celery_memory_add",
            "celery_memory_search",
            "inspect_workers",
            "send_task",
        ],
    }
    if _CELERY_AVAILABLE:
        info["version"] = celery.__version__
    return info


def celery_inspect_workers(timeout: float = 2.0) -> dict[str, Any]:
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= 10:
        raise ValueError("timeout must be greater than 0 and at most 10 seconds")
    app = _local_celery_app()
    inspector = app.control.inspect(timeout=float(timeout))
    return {
        "ping": inspector.ping() or {},
        "active": inspector.active() or {},
        "registered": inspector.registered() or {},
    }


def celery_send_task(
    task_name: str,
    args: list[Any] | None = None,
    kwargs: dict[str, Any] | None = None,
    *,
    approved: bool = False,
) -> dict[str, str]:
    if approved is not True:
        raise PermissionError("Sending a Celery task requires approved=True")
    if not isinstance(task_name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]{0,199}", task_name):
        raise ValueError("task_name must be a dotted Python task name")
    if args is not None and not isinstance(args, list):
        raise ValueError("args must be a JSON array")
    if args is not None and len(args) > 100:
        raise ValueError("args must contain at most 100 items")
    if kwargs is not None and (
        not isinstance(kwargs, dict)
        or not all(isinstance(key, str) for key in kwargs)
    ):
        raise ValueError("kwargs must be a JSON object with string keys")
    if kwargs is not None and len(kwargs) > 100:
        raise ValueError("kwargs must contain at most 100 keys")
    try:
        payload_size = len(
            json.dumps(
                {"args": args or [], "kwargs": kwargs or {}},
                ensure_ascii=False,
                allow_nan=False,
            ).encode("utf-8")
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("args and kwargs must contain only finite JSON values") from exc
    if payload_size > 65_536:
        raise ValueError("serialized args and kwargs must not exceed 65,536 bytes")
    result = _local_celery_app().send_task(task_name, args=args or [], kwargs=kwargs or {})
    return {"task_id": str(result.id), "task_name": task_name, "status": "queued"}


def celery_runtime_tool(
    op: str = "info",
    task_name: str = "",
    args: list[Any] | None = None,
    kwargs: dict[str, Any] | None = None,
    timeout: float = 2.0,
    approved: bool = False,
):
    if op == "info":
        return celery_get_info()
    if op == "inspect_workers":
        return celery_inspect_workers(timeout)
    if op == "send_task":
        return celery_send_task(task_name, args, kwargs, approved=approved)
    raise ValueError("op must be one of: info, inspect_workers, send_task")


__all__ = [
    "is_celery_available",
    "celery_get_info",
    "celery_memory_add",
    "celery_memory_search",
    "celery_inspect_workers",
    "celery_runtime_tool",
    "celery_send_task",
]

if _CELERY_AVAILABLE:
    _logger.info("Celery integration loaded successfully")
else:
    _logger.debug("Celery not available - integration will be no-op")
