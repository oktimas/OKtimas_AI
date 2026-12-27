"""Approval-gated RabbitMQ operations through the optional Pika client."""

from __future__ import annotations

import base64
import importlib.metadata
import json
import os
import time
from collections.abc import Mapping
from typing import Any

try:
    import pika
except Exception as exc:
    pika = None
    _PIKA_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
else:
    _PIKA_IMPORT_ERROR = None


_MAX_MESSAGES = 100
_MAX_MESSAGE_BYTES = 1_048_576
_MAX_TIMEOUT_SECONDS = 60.0
_CONNECTION_OPTION_DENYLIST = {
    "blocked_connection_timeout",
    "credentials",
    "host",
    "port",
    "socket_timeout",
    "ssl_options",
    "virtual_host",
}


def _validate_connection_args(
    host: str | None,
    port: int | None,
    virtual_host: str,
    timeout: float,
    client_options: Mapping[str, Any] | None,
) -> tuple[str, int, str, float, dict[str, Any]]:
    if host is not None and not isinstance(host, str):
        raise ValueError("RabbitMQ host must be a string")
    resolved_host = (host or os.getenv("OKTIMAS_RABBITMQ_HOST") or "localhost").strip()
    if not resolved_host:
        raise ValueError("RabbitMQ host must not be empty")

    resolved_port = port
    if resolved_port is None:
        resolved_port = int(os.getenv("OKTIMAS_RABBITMQ_PORT", "5672"))
    if isinstance(resolved_port, bool) or not isinstance(resolved_port, int) or not 1 <= resolved_port <= 65535:
        raise ValueError("RabbitMQ port must be between 1 and 65535")

    if not isinstance(virtual_host, str) or not virtual_host:
        raise ValueError("RabbitMQ virtual_host must be a non-empty string")
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not 0 < timeout <= _MAX_TIMEOUT_SECONDS
    ):
        raise ValueError(f"timeout must be greater than 0 and at most {_MAX_TIMEOUT_SECONDS:g} seconds")

    if client_options is not None and not isinstance(client_options, Mapping):
        raise ValueError("client_options must be a mapping")
    options = dict(client_options or {})
    forbidden = _CONNECTION_OPTION_DENYLIST.intersection(options)
    if forbidden:
        raise ValueError(f"client_options cannot override connection fields: {', '.join(sorted(forbidden))}")

    if resolved_host.lower() not in {"localhost", "127.0.0.1", "::1"}:
        raise PermissionError(
            "Remote RabbitMQ connections are disabled until an approved OS-vault credential provider is configured"
        )
    return resolved_host, resolved_port, virtual_host, float(timeout), options


def _open_connection(
    host: str | None = None,
    port: int | None = None,
    virtual_host: str = "/",
    timeout: float = 5.0,
    client_options: Mapping[str, Any] | None = None,
):
    if pika is None:
        raise RuntimeError("RabbitMQ support requires the optional 'pika' dependency")

    resolved_host, resolved_port, resolved_vhost, resolved_timeout, options = _validate_connection_args(
        host, port, virtual_host, timeout, client_options
    )
    credentials = pika.PlainCredentials("guest", "guest")
    parameters = pika.ConnectionParameters(
        host=resolved_host,
        port=resolved_port,
        virtual_host=resolved_vhost,
        credentials=credentials,
        blocked_connection_timeout=resolved_timeout,
        socket_timeout=resolved_timeout,
        **options,
    )
    return pika.BlockingConnection(parameters)


def _close_connection(connection: Any) -> None:
    if connection is not None and getattr(connection, "is_open", False):
        connection.close()


def _validate_approval(approved: bool, operation: str) -> None:
    if approved is not True:
        raise PermissionError(f"RabbitMQ {operation} requires approved=True")


def _serialize_message(message: Any) -> bytes:
    try:
        payload = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError("message must be JSON serializable") from exc
    if len(payload) > _MAX_MESSAGE_BYTES:
        raise ValueError(f"message exceeds the {_MAX_MESSAGE_BYTES}-byte limit")
    return payload


def _decode_message(body: bytes) -> Any:
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return {"encoding": "base64", "body": base64.b64encode(body).decode("ascii")}
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def rabbitmq_get_info() -> dict[str, Any]:
    """Return local adapter and dependency metadata without connecting to a broker."""
    try:
        version = importlib.metadata.version("pika")
    except importlib.metadata.PackageNotFoundError:
        version = None
    return {
        "name": "RabbitMQ",
        "repo": "https://github.com/rabbitmq/rabbitmq-server",
        "available": pika is not None,
        "load_error": _PIKA_IMPORT_ERROR,
        "client": "pika",
        "client_repo": "https://github.com/pika/pika",
        "client_version": version,
        "server_license": "MPL-2.0",
        "client_license": "BSD-3-Clause",
        "broker_reachable": None,
        "capabilities": [
            "check_connection",
            "publish",
            "consume",
            "rabbitmq_memory_add",
            "rabbitmq_memory_search",
        ],
        "remote_connections": "disabled until OS-vault credentials are integrated",
    }


def get_rabbitmq_status() -> str:
    """Describe client availability without implying broker reachability."""
    if is_rabbitmq_available():
        return "RabbitMQ Pika client available; broker connection not checked"
    return "RabbitMQ Pika client not installed"


def is_rabbitmq_available() -> bool:
    """Report whether the optional Pika client can be imported."""
    return pika is not None


def rabbitmq_check_connection(
    host: str | None = None,
    port: int | None = None,
    virtual_host: str = "/",
    timeout: float = 5.0,
    client_options: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Test a local broker connection; propagate connection failures to the caller."""
    connection = _open_connection(host, port, virtual_host, timeout, client_options)
    try:
        resolved_host, resolved_port, _, _, _ = _validate_connection_args(
            host, port, virtual_host, timeout, client_options
        )
        return {"connected": True, "host": resolved_host, "port": resolved_port}
    finally:
        _close_connection(connection)


def rabbitmq_publish(
    exchange: str,
    routing_key: str,
    message: Any,
    *,
    approved: bool = False,
    host: str | None = None,
    port: int | None = None,
    virtual_host: str = "/",
    timeout: float = 5.0,
    client_options: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Publish persistent JSON with publisher confirms to an existing exchange."""
    _validate_approval(approved, "publish")
    if not isinstance(exchange, str):
        raise ValueError("exchange must be a string")
    if not isinstance(routing_key, str) or not routing_key:
        raise ValueError("routing_key must be a non-empty string")
    body = _serialize_message(message)
    connection = _open_connection(host, port, virtual_host, timeout, client_options)
    try:
        channel = connection.channel()
        channel.confirm_delivery()
        confirmed = channel.basic_publish(
            exchange=exchange,
            routing_key=routing_key,
            body=body,
            properties=pika.BasicProperties(delivery_mode=2, content_type="application/json"),
            mandatory=True,
        )
        if confirmed is not True:
            raise RuntimeError("RabbitMQ did not confirm the published message")
        return {
            "published": True,
            "exchange": exchange,
            "routing_key": routing_key,
            "message_bytes": len(body),
        }
    finally:
        _close_connection(connection)


def rabbitmq_consume(
    queue_name: str,
    *,
    max_messages: int = 10,
    timeout: float = 2.0,
    acknowledge: bool = False,
    approved: bool = False,
    host: str | None = None,
    port: int | None = None,
    virtual_host: str = "/",
    client_options: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Fetch a bounded batch; messages are requeued on close unless acknowledged."""
    if not isinstance(queue_name, str) or not queue_name:
        raise ValueError("queue_name must be a non-empty string")
    if (
        isinstance(max_messages, bool)
        or not isinstance(max_messages, int)
        or not 1 <= max_messages <= _MAX_MESSAGES
    ):
        raise ValueError(f"max_messages must be between 1 and {_MAX_MESSAGES}")
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not 0 < timeout <= _MAX_TIMEOUT_SECONDS
    ):
        raise ValueError(f"timeout must be greater than 0 and at most {_MAX_TIMEOUT_SECONDS:g} seconds")
    if acknowledge:
        _validate_approval(approved, "message acknowledgement")

    connection = _open_connection(host, port, virtual_host, timeout, client_options)
    messages = []
    try:
        channel = connection.channel()
        deadline = time.monotonic() + timeout
        while len(messages) < max_messages:
            method, _, body = channel.basic_get(queue=queue_name, auto_ack=False)
            if method is None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                time.sleep(min(0.05, remaining))
                continue
            if len(body) > _MAX_MESSAGE_BYTES:
                raise ValueError(
                    f"RabbitMQ message exceeds the {_MAX_MESSAGE_BYTES}-byte limit"
                )
            messages.append(
                {
                    "delivery_tag": method.delivery_tag,
                    "redelivered": bool(method.redelivered),
                    "body": _decode_message(body),
                }
            )
            if acknowledge:
                channel.basic_ack(delivery_tag=method.delivery_tag)
        return {"queue": queue_name, "messages": messages, "acknowledged": acknowledge}
    finally:
        _close_connection(connection)


def rabbitmq_memory_add(text: str, namespace: str = "rabbitmq") -> str:
    """Store RabbitMQ-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_add(f"[rabbitmq] {text}", ns=namespace)


def rabbitmq_memory_search(
    query: str, namespace: str = "rabbitmq", k: int = 3
) -> list[dict[str, str]]:
    """Search RabbitMQ-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rabbitmq_record_output(agent_label: str, task: str, output: str) -> None:
    """Record non-empty output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek

    summary = f"[rabbitmq] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def rabbitmq_tool(
    op: str = "info",
    *,
    exchange: str = "",
    routing_key: str = "",
    queue_name: str = "",
    message: Any = None,
    max_messages: int = 10,
    timeout: float = 5.0,
    acknowledge: bool = False,
    approved: bool = False,
    host: str | None = None,
    port: int | None = None,
    virtual_host: str = "/",
    client_options: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Tool-registry entry point for RabbitMQ operations."""
    if op == "info":
        return rabbitmq_get_info()
    if op == "check_connection":
        return rabbitmq_check_connection(host, port, virtual_host, timeout, client_options)
    if op == "publish":
        return rabbitmq_publish(
            exchange,
            routing_key,
            message,
            approved=approved,
            host=host,
            port=port,
            virtual_host=virtual_host,
            timeout=timeout,
            client_options=client_options,
        )
    if op == "consume":
        return rabbitmq_consume(
            queue_name,
            max_messages=max_messages,
            timeout=timeout,
            acknowledge=acknowledge,
            approved=approved,
            host=host,
            port=port,
            virtual_host=virtual_host,
            client_options=client_options,
        )
    raise ValueError("op must be one of: info, check_connection, publish, consume")


__all__ = [
    "get_rabbitmq_status",
    "is_rabbitmq_available",
    "rabbitmq_check_connection",
    "rabbitmq_consume",
    "rabbitmq_get_info",
    "rabbitmq_memory_add",
    "rabbitmq_memory_search",
    "rabbitmq_publish",
    "rabbitmq_record_output",
    "rabbitmq_tool",
]
