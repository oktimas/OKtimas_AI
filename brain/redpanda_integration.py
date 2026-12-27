"""Redpanda profile reusing the Apache Kafka protocol integration.

No Redpanda server source is copied or vendored; operations use the existing
Kafka client adapter against Redpanda's Kafka-compatible API.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from brain.apache_kafka_integration import (
    apache_kafka_get_info,
    apache_kafka_tool,
    is_apache_kafka_available,
)


def is_redpanda_available() -> bool:
    """Return whether the shared Kafka protocol client is available."""
    return is_apache_kafka_available()


def redpanda_get_info() -> dict[str, Any]:
    """Report Redpanda compatibility without probing or implying server access."""
    return {
        **apache_kafka_get_info(),
        "name": "Redpanda (Kafka protocol adapter)",
        "repo": "https://github.com/redpanda-data/redpanda",
        "repo_license": "Redpanda Community Edition License (custom)",
        "compatible_for_vendoring": False,
        "source_code_copied": False,
        "repository_archived": True,
        "integration_mode": "Kafka-compatible protocol; shared kafka-python client",
    }


def redpanda_tool(
    op: str = "info",
    topic: str = "",
    value: Any = None,
    key: str | bytes | None = None,
    bootstrap_servers: str | list[str] | tuple[str, ...] | None = None,
    client_options: Mapping[str, Any] | None = None,
    max_records: int = 10,
    timeout_ms: int = 1000,
    group_id: str | None = None,
    approved: bool = False,
) -> Any:
    """Call Redpanda through the shared Kafka-protocol operations."""
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status", "get_info", "check"):
        return redpanda_get_info()

    servers = bootstrap_servers or os.environ.get(
        "OKTIMAS_REDPANDA_BOOTSTRAP_SERVERS"
    )
    return apache_kafka_tool(
        op=operation,
        topic=topic,
        value=value,
        key=key,
        bootstrap_servers=servers,
        client_options=client_options,
        max_records=max_records,
        timeout_ms=timeout_ms,
        group_id=group_id,
        approved=approved,
    )


__all__ = [
    "is_redpanda_available",
    "redpanda_get_info",
    "redpanda_tool",
]
