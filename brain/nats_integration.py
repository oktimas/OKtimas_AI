"""NATS Core and JetStream integration through the optional nats-py client."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import urlsplit

_LOGGER = logging.getLogger("oktimas.nats")
_NATS_IMPORT_ERROR = None
try:
    import nats as _nats
    from nats.errors import TimeoutError as _NatsTimeoutError

    _nats_connect = _nats.connect
except Exception as exc:
    _nats = None
    _nats_connect = None
    _NatsTimeoutError = asyncio.TimeoutError
    _NATS_IMPORT_ERROR = type(exc).__name__
    _LOGGER.warning("NATS Python client unavailable (%s)", _NATS_IMPORT_ERROR)

_CREDENTIAL_OPTION_KEYS = {
    "user",
    "password",
    "token",
    "user_credentials",
    "nkeys_seed",
    "nkeys_seed_str",
    "credentials",
    "jwt",
    "auth_cb",
    "user_jwt_cb",
    "jwt_cb",
    "signature_cb",
    "tls",
}


def is_nats_available() -> bool:
    """Return whether the optional NATS Python client can be imported."""
    return _nats_connect is not None


def nats_get_info() -> dict[str, Any]:
    """Return NATS server/client metadata without connecting to a server."""
    client_version = None
    if is_nats_available():
        try:
            from importlib.metadata import version as distribution_version

            client_version = distribution_version("nats-py")
        except Exception:
            client_version = None
    return {
        "name": "NATS",
        "repo": "https://github.com/nats-io/nats-server",
        "license": "Apache-2.0",
        "client": "nats-py",
        "client_repo": "https://github.com/nats-io/nats.py",
        "client_license": "Apache-2.0",
        "client_version": client_version,
        "available": is_nats_available(),
        "server_reachable": None,
        "import_error": _NATS_IMPORT_ERROR,
        "capabilities": [
            "nats_core_publish",
            "nats_request",
            "nats_subscribe",
            "nats_jetstream_publish",
            "nats_jetstream_fetch",
        ],
    }


def _connection_options(
    servers: str | Sequence[str] | None,
    client_options: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if _nats_connect is None:
        raise RuntimeError(
            "NATS client is unavailable; install the optional dependency "
            "with `pip install .[nats]`."
        )
    address = servers or os.environ.get(
        "OKTIMAS_NATS_SERVERS", "nats://127.0.0.1:4222"
    )
    addresses = [address] if isinstance(address, str) else list(address)
    if not addresses:
        raise ValueError("at least one NATS server address is required")
    for server in addresses:
        parsed = urlsplit(server)
        if parsed.username is not None or parsed.password is not None:
            raise PermissionError(
                "Credentials in NATS server URLs are blocked; configure an "
                "approved OS-vault credential provider."
            )

    options = dict(client_options or {})
    if "servers" in options:
        raise ValueError("Set NATS servers using the dedicated argument")
    if _CREDENTIAL_OPTION_KEYS.intersection(options):
        raise PermissionError(
            "NATS credentials cannot be passed as tool arguments; configure "
            "an approved OS-vault credential provider first."
        )
    options["servers"] = addresses
    return options


async def connect_nats(
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
) -> Any:
    """Connect to a NATS server using nats-py's async client."""
    options = _connection_options(servers, client_options)
    return await _nats_connect(**options)


def _encode_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


def _decode_payload(payload: bytes) -> Any:
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        return {
            "encoding": "base64",
            "data": base64.b64encode(payload).decode("ascii"),
        }
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


async def nats_core_publish(
    subject: str,
    value: Any,
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    approved: bool = False,
    timeout: float = 5.0,
) -> dict[str, Any]:
    """Publish a Core NATS JSON message; explicit approval is required."""
    if approved is not True:
        raise PermissionError("NATS publish requires approved=True")
    if not subject or not subject.strip():
        raise ValueError("subject must not be empty")
    if timeout <= 0 or timeout > 60:
        raise ValueError("timeout must be between 0 and 60 seconds")
    client = await connect_nats(servers, client_options)
    try:
        payload = _encode_json(value)
        await client.publish(subject, payload)
        await client.flush(timeout=timeout)
        return {"published": True, "subject": subject, "bytes": len(payload)}
    finally:
        await client.close()


async def nats_request(
    subject: str,
    value: Any,
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    approved: bool = False,
    timeout: float = 5.0,
) -> dict[str, Any]:
    """Send an approved request and return the decoded reply."""
    if approved is not True:
        raise PermissionError("NATS request requires approved=True")
    if not subject or not subject.strip():
        raise ValueError("subject must not be empty")
    if timeout <= 0 or timeout > 60:
        raise ValueError("timeout must be between 0 and 60 seconds")
    client = await connect_nats(servers, client_options)
    try:
        reply = await client.request(subject, _encode_json(value), timeout=timeout)
        return {
            "subject": reply.subject,
            "reply": reply.reply,
            "value": _decode_payload(reply.data),
        }
    finally:
        await client.close()


async def nats_subscribe(
    subject: str,
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    max_messages: int = 10,
    timeout: float = 1.0,
) -> list[dict[str, Any]]:
    """Read a bounded batch from an ephemeral Core NATS subscription."""
    if not subject or not subject.strip():
        raise ValueError("subject must not be empty")
    if max_messages < 1 or max_messages > 100:
        raise ValueError("max_messages must be between 1 and 100")
    if timeout <= 0 or timeout > 60:
        raise ValueError("timeout must be between 0 and 60 seconds")
    client = await connect_nats(servers, client_options)
    subscription = None
    messages = []
    try:
        subscription = await client.subscribe(subject, max_msgs=max_messages)
        for _ in range(max_messages):
            try:
                message = await subscription.next_msg(timeout=timeout)
            except _NatsTimeoutError:
                break
            messages.append({
                "subject": message.subject,
                "reply": message.reply,
                "value": _decode_payload(message.data),
            })
        return messages
    finally:
        try:
            if subscription is not None:
                await subscription.unsubscribe()
        finally:
            await client.close()


async def nats_jetstream_publish(
    subject: str,
    value: Any,
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    approved: bool = False,
    timeout: float = 5.0,
) -> dict[str, Any]:
    """Publish a persistent JetStream JSON message with explicit approval."""
    if approved is not True:
        raise PermissionError("JetStream publish requires approved=True")
    if not subject or not subject.strip():
        raise ValueError("subject must not be empty")
    if timeout <= 0 or timeout > 60:
        raise ValueError("timeout must be between 0 and 60 seconds")
    client = await connect_nats(servers, client_options)
    try:
        ack = await client.jetstream().publish(
            subject,
            _encode_json(value),
            timeout=timeout,
        )
        return {
            "stream": ack.stream,
            "sequence": ack.seq,
            "duplicate": getattr(ack, "duplicate", False),
        }
    finally:
        await client.close()


async def nats_jetstream_fetch(
    subject: str,
    durable: str,
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    max_messages: int = 10,
    timeout: float = 2.0,
    acknowledge: bool = False,
    approved: bool = False,
) -> dict[str, Any]:
    """Fetch bounded durable messages; durable setup/ack requires approval."""
    if approved is not True:
        raise PermissionError(
            "JetStream durable fetch requires approved=True because it may "
            "create consumer state; review acknowledge before enabling it."
        )
    if not subject or not subject.strip():
        raise ValueError("subject must not be empty")
    if not durable or not durable.strip():
        raise ValueError("durable consumer name must not be empty")
    if max_messages < 1 or max_messages > 100:
        raise ValueError("max_messages must be between 1 and 100")
    if timeout <= 0 or timeout > 60:
        raise ValueError("timeout must be between 0 and 60 seconds")

    client = await connect_nats(servers, client_options)
    try:
        subscription = await client.jetstream().pull_subscribe(
            subject, durable=durable
        )
        try:
            messages = await subscription.fetch(max_messages, timeout=timeout)
        except _NatsTimeoutError:
            messages = []
        output = []
        for message in messages:
            item = {
                "subject": message.subject,
                "value": _decode_payload(message.data),
                "acknowledged": False,
            }
            if acknowledge:
                await message.ack()
                item["acknowledged"] = True
            output.append(item)
        return {"durable": durable, "messages": output}
    finally:
        await client.close()


def _run(coroutine: Any) -> Any:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coroutine)
    coroutine.close()
    raise RuntimeError(
        "NATS registry tool cannot run inside an active event loop; "
        "await the corresponding async nats_* function instead."
    )


def nats_tool(
    op: str = "info",
    subject: str = "",
    value: Any = None,
    durable: str = "",
    servers: str | Sequence[str] | None = None,
    client_options: Mapping[str, Any] | None = None,
    max_messages: int = 10,
    timeout: float = 2.0,
    acknowledge: bool = False,
    approved: bool = False,
) -> Any:
    """Dispatch NATS discovery, Core NATS, or JetStream operations."""
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status", "get_info", "check"):
        return nats_get_info()
    if operation in ("publish", "core_publish"):
        coroutine = nats_core_publish(
            subject, value, servers, client_options, approved, timeout
        )
    elif operation in ("request", "request_reply"):
        coroutine = nats_request(
            subject, value, servers, client_options, approved, timeout
        )
    elif operation in ("subscribe", "read"):
        coroutine = nats_subscribe(
            subject, servers, client_options, max_messages, timeout
        )
    elif operation in ("jetstream_publish", "js_publish"):
        coroutine = nats_jetstream_publish(
            subject, value, servers, client_options, approved, timeout
        )
    elif operation in ("jetstream_fetch", "js_fetch"):
        coroutine = nats_jetstream_fetch(
            subject,
            durable,
            servers,
            client_options,
            max_messages,
            timeout,
            acknowledge,
            approved,
        )
    else:
        raise ValueError(
            "op must be info, publish, request, subscribe, "
            "jetstream_publish, or jetstream_fetch"
        )
    return _run(coroutine)


__all__ = [
    "connect_nats",
    "is_nats_available",
    "nats_core_publish",
    "nats_get_info",
    "nats_jetstream_fetch",
    "nats_jetstream_publish",
    "nats_request",
    "nats_subscribe",
    "nats_tool",
]
