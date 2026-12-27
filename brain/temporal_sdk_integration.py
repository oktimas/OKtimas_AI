"""Temporal Python SDK integration for real, durable workflow execution.

The Temporal service is deployed separately; this module connects to it through
the official ``temporalio`` Python SDK when that optional dependency is present.
"""

from __future__ import annotations

import asyncio
import logging
import os
from collections.abc import Mapping, Sequence
from typing import Any

_LOGGER = logging.getLogger("oktimas.temporal_sdk")
_SDK_IMPORT_ERROR = None
try:
    from temporalio.client import Client as _TemporalClient
except Exception as exc:
    _TemporalClient = None
    _SDK_IMPORT_ERROR = type(exc).__name__
    _LOGGER.warning("Temporal Python SDK unavailable (%s)", _SDK_IMPORT_ERROR)

def _is_temporal_sdk_available() -> bool:
    """Return whether the official Temporal Python SDK can be imported."""
    return _TemporalClient is not None


def _temporal_sdk_get_info() -> dict[str, Any]:
    """Return SDK discovery metadata; this does not probe a Temporal server."""
    version = None
    if _is_temporal_sdk_available():
        try:
            from importlib.metadata import version as distribution_version

            version = distribution_version("temporalio")
        except Exception:
            version = None
    return {
        "name": "Temporal Python SDK",
        "url": "https://github.com/temporalio/sdk-python",
        "license": "MIT",
        "available": _is_temporal_sdk_available(),
        "version": version,
        "import_error": _SDK_IMPORT_ERROR,
        "functions": [
            "connect_temporal_client",
            "temporal_sdk_execute_workflow",
        ],
    }


async def connect_temporal_client(
    target_host: str | None = None,
    namespace: str | None = None,
    **connect_options: Any,
) -> Any:
    """Connect to a Temporal service using SDK-supported async client setup."""
    if _TemporalClient is None:
        raise RuntimeError(
            "Temporal Python SDK is unavailable; install the optional "
            "dependency with `pip install .[temporal]`."
        )

    address = target_host or os.environ.get("TEMPORAL_ADDRESS", "localhost:7233")
    service_namespace = namespace or os.environ.get("TEMPORAL_NAMESPACE", "default")
    return await _TemporalClient.connect(
        address,
        namespace=service_namespace,
        **connect_options,
    )


async def execute_temporal_workflow(
    client: Any,
    workflow_name: str,
    workflow_id: str,
    task_queue: str,
    args: Sequence[Any] = (),
    workflow_options: Mapping[str, Any] | None = None,
) -> Any:
    """Execute a named Temporal workflow and wait for its result."""
    if not workflow_name.strip():
        raise ValueError("workflow_name must not be empty")
    if not workflow_id.strip():
        raise ValueError("workflow_id must not be empty")
    if not task_queue.strip():
        raise ValueError("task_queue must not be empty")

    options = dict(workflow_options or {})
    if "id" in options or "task_queue" in options:
        raise ValueError("workflow_options must not override id or task_queue")

    return await client.execute_workflow(
        workflow_name,
        *args,
        id=workflow_id,
        task_queue=task_queue,
        **options,
    )


async def _execute_approved_workflow(
    target_host: str | None,
    namespace: str | None,
    workflow_name: str,
    workflow_id: str,
    task_queue: str,
    args: Sequence[Any],
    workflow_options: Mapping[str, Any] | None,
) -> Any:
    client = await connect_temporal_client(
        target_host=target_host,
        namespace=namespace,
    )
    return await execute_temporal_workflow(
        client,
        workflow_name,
        workflow_id,
        task_queue,
        args,
        workflow_options,
    )


def temporal_sdk_execute_workflow(
    workflow_name: str,
    workflow_id: str,
    task_queue: str,
    args: Sequence[Any] = (),
    target_host: str | None = None,
    namespace: str | None = None,
    workflow_options: Mapping[str, Any] | None = None,
    approved: bool = False,
) -> Any:
    """Registry entry point; workflow execution is blocked without approval."""
    if approved is not True:
        raise PermissionError(
            "Starting a Temporal workflow requires approved=True after "
            "reviewing the target service, workflow, and arguments."
        )
    coroutine = _execute_approved_workflow(
        target_host,
        namespace,
        workflow_name,
        workflow_id,
        task_queue,
        args,
        workflow_options,
    )
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coroutine)

    coroutine.close()
    raise RuntimeError(
        "Cannot run the synchronous registry entry point inside an active "
        "event loop; await connect_temporal_client and execute_temporal_workflow."
    )


def temporal_sdk_tool(
    op: str = "info",
    workflow_name: str = "",
    workflow_id: str = "",
    task_queue: str = "",
    args: Sequence[Any] = (),
    target_host: str | None = None,
    namespace: str | None = None,
    workflow_options: Mapping[str, Any] | None = None,
    approved: bool = False,
) -> Any:
    """Dispatch SDK discovery or explicitly approved workflow execution."""
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status", "get_info", "check"):
        return temporal_sdk_get_info()
    if operation in ("execute", "execute_workflow", "run"):
        return temporal_sdk_execute_workflow(
            workflow_name=workflow_name,
            workflow_id=workflow_id,
            task_queue=task_queue,
            args=args,
            target_host=target_host,
            namespace=namespace,
            workflow_options=workflow_options,
            approved=approved,
        )
    raise ValueError("op must be info or execute_workflow")


def is_temporal_sdk_python_available() -> bool:
    """Compatibility alias for older integrations."""
    return _is_temporal_sdk_available()


def is_temporal_python_sdk_available() -> bool:
    """Compatibility alias for older integrations."""
    return _is_temporal_sdk_available()


def create_temporal_python_client(
    server_address: str = "localhost:7233",
    **kwargs: Any,
) -> Any:
    """Compatibility wrapper returning a connected client asynchronously."""
    return connect_temporal_client(target_host=server_address, **kwargs)


def temporal_python_sdk_memory_add(
    text: str, namespace: str = "temporal_python_sdk"
) -> str:
    """Store SDK-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_add(text, ns=namespace)


def temporal_python_sdk_memory_search(
    query: str,
    namespace: str = "temporal_python_sdk",
    k: int = 3,
) -> list[dict[str, str]]:
    """Search SDK-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def temporal_python_sdk_record_output(
    agent_label: str, task: str, output: str
) -> None:
    """Record non-empty output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek

    summary = f"[temporal_python_sdk] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def get_temporal_python_sdk_status() -> str:
    """Describe SDK availability without implying server reachability."""
    if is_temporal_sdk_available():
        return "Temporal Python SDK available; server connection not checked"
    return "Temporal Python SDK not installed"


def temporal_python_sdk_get_info() -> dict[str, Any]:
    """Compatibility discovery metadata for the Python SDK integration."""
    info = temporal_sdk_get_info()
    return {
        **info,
        "name": "Temporal Python SDK",
        "status": get_temporal_python_sdk_status(),
        "capabilities": [
            "connect_temporal_client",
            "temporal_sdk_execute_workflow",
            "temporal_python_sdk_memory_add",
            "temporal_python_sdk_memory_search",
            "temporal_python_sdk_record_output",
        ],
    }


def is_temporal_sdk_available() -> bool:
    """Compatibility alias used by existing discovery and tests."""
    return _is_temporal_sdk_available()


def temporal_sdk_get_info() -> dict[str, Any]:
    """Compatibility alias used by existing discovery and tests."""
    return _temporal_sdk_get_info()


__all__ = [
    "connect_temporal_client",
    "create_temporal_python_client",
    "execute_temporal_workflow",
    "get_temporal_python_sdk_status",
    "is_temporal_python_sdk_available",
    "is_temporal_sdk_available",
    "is_temporal_sdk_python_available",
    "temporal_python_sdk_memory_add",
    "temporal_python_sdk_memory_search",
    "temporal_python_sdk_get_info",
    "temporal_python_sdk_record_output",
    "temporal_sdk_execute_workflow",
    "temporal_sdk_get_info",
    "temporal_sdk_tool",
]

