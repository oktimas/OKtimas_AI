"""Apache Kafka integration using the optional kafka-python client."""

from __future__ import annotations

import json
import logging
import os
from collections.abc import Mapping
from typing import Any

_LOGGER = logging.getLogger("oktimas.apache_kafka")
_KAFKA_IMPORT_ERROR = None
_CREDENTIAL_OPTION_KEYS = {
    "sasl_plain_username",
    "sasl_plain_password",
    "sasl_oauth_token_provider",
    "ssl_password",
    "ssl_key_password",
}
try:
    from kafka import KafkaConsumer as _KafkaConsumer
    from kafka import KafkaProducer as _KafkaProducer
    from kafka.admin import KafkaAdminClient as _KafkaAdminClient
except Exception as exc:
    _KafkaConsumer = None
    _KafkaProducer = None
    _KafkaAdminClient = None
    _KAFKA_IMPORT_ERROR = type(exc).__name__
    _LOGGER.warning("Kafka Python client unavailable (%s)", _KAFKA_IMPORT_ERROR)


def is_apache_kafka_available() -> bool:
    """Return whether the optional kafka-python client is importable."""
    return _KafkaProducer is not None


def get_apache_kafka_status() -> str:
    """Describe client availability; a broker connection is not tested."""
    if is_apache_kafka_available():
        return "Kafka client available; broker connection not checked"
    return "Kafka client not installed"


def apache_kafka_get_info() -> dict[str, Any]:
    """Return Apache Kafka and client metadata without contacting a broker."""
    version = None
    if is_apache_kafka_available():
        try:
            from importlib.metadata import version as distribution_version

            version = distribution_version("kafka-python")
        except Exception:
            version = None
    return {
        "name": "Apache Kafka",
        "repo": "https://github.com/apache/kafka",
        "license": "Apache-2.0",
        "client": "kafka-python",
        "client_repo": "https://github.com/dpkp/kafka-python",
        "client_license": "Apache-2.0",
        "client_version": version,
        "available": is_apache_kafka_available(),
        "broker_reachable": None,
        "import_error": _KAFKA_IMPORT_ERROR,
        "status": get_apache_kafka_status(),
        "capabilities": [
            "apache_kafka_list_topics",
            "apache_kafka_produce",
            "apache_kafka_consume",
            "apache_kafka_memory_add",
            "apache_kafka_memory_search",
        ],
    }


def _client_options(
    bootstrap_servers: str | list[str] | tuple[str, ...] | None,
    client_options: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if not is_apache_kafka_available():
        raise RuntimeError(
            "Kafka client is unavailable; install the optional dependency "
            "with `pip install .[kafka]`."
        )
    servers = bootstrap_servers or os.environ.get(
        "OKTIMAS_KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"
    )
    options = dict(client_options or {})
    if "bootstrap_servers" in options:
        raise ValueError("Set bootstrap_servers using its dedicated argument")
    if _CREDENTIAL_OPTION_KEYS.intersection(options):
        raise PermissionError(
            "Kafka credentials cannot be passed as tool arguments; configure "
            "an approved OS-vault credential provider first."
        )
    options["bootstrap_servers"] = servers
    return options


def apache_kafka_list_topics(
    bootstrap_servers: str | list[str] | tuple[str, ...] | None = None,
    client_options: Mapping[str, Any] | None = None,
) -> list[str]:
    """List broker topics; requires a reachable Kafka service."""
    options = _client_options(bootstrap_servers, client_options)
    if _KafkaAdminClient is None:
        raise RuntimeError("Kafka admin client is unavailable")
    admin = _KafkaAdminClient(**options)
    try:
        return sorted(admin.list_topics())
    finally:
        admin.close()


def apache_kafka_produce(
    topic: str,
    value: Any,
    key: str | bytes | None = None,
    bootstrap_servers: str | list[str] | tuple[str, ...] | None = None,
    client_options: Mapping[str, Any] | None = None,
    approved: bool = False,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Publish one JSON message; explicit approval is required."""
    if approved is not True:
        raise PermissionError(
            "Publishing Kafka messages requires approved=True after reviewing "
            "the broker, topic, key, and payload."
        )
    if not topic.strip():
        raise ValueError("topic must not be empty")
    if timeout <= 0:
        raise ValueError("timeout must be positive")

    options = _client_options(bootstrap_servers, client_options)
    if _KafkaProducer is None:
        raise RuntimeError("Kafka producer is unavailable")
    if {"key_serializer", "value_serializer"}.intersection(options):
        raise ValueError("client_options cannot override JSON serialization")
    payload = json.dumps(value, ensure_ascii=False).encode("utf-8")
    encoded_key = key.encode("utf-8") if isinstance(key, str) else key
    producer = _KafkaProducer(**options)
    try:
        metadata = producer.send(topic, key=encoded_key, value=payload).get(
            timeout=timeout
        )
        producer.flush(timeout=timeout)
        return {
            "topic": metadata.topic,
            "partition": metadata.partition,
            "offset": metadata.offset,
            "timestamp": metadata.timestamp,
        }
    finally:
        producer.close(timeout=timeout)


def apache_kafka_consume(
    topic: str,
    bootstrap_servers: str | list[str] | tuple[str, ...] | None = None,
    client_options: Mapping[str, Any] | None = None,
    max_records: int = 10,
    timeout_ms: int = 1000,
    group_id: str | None = None,
) -> list[dict[str, Any]]:
    """Read a bounded batch of JSON messages without committing offsets."""
    if not topic.strip():
        raise ValueError("topic must not be empty")
    if max_records < 1 or max_records > 1000:
        raise ValueError("max_records must be between 1 and 1000")
    if timeout_ms < 0 or timeout_ms > 60000:
        raise ValueError("timeout_ms must be between 0 and 60000")

    options = _client_options(bootstrap_servers, client_options)
    if _KafkaConsumer is None:
        raise RuntimeError("Kafka consumer is unavailable")
    reserved = {
        "group_id",
        "enable_auto_commit",
        "auto_offset_reset",
        "key_deserializer",
        "value_deserializer",
    }
    if reserved.intersection(options):
        raise ValueError("client_options cannot override consumer safety options")
    consumer = _KafkaConsumer(
        topic,
        group_id=group_id,
        enable_auto_commit=False,
        auto_offset_reset="latest",
        **options,
    )
    records = []
    try:
        batches = consumer.poll(timeout_ms=timeout_ms, max_records=max_records)
        for partition_records in batches.values():
            for record in partition_records:
                value = json.loads(record.value.decode("utf-8"))
                key = record.key.decode("utf-8") if record.key is not None else None
                records.append({
                    "topic": record.topic,
                    "partition": record.partition,
                    "offset": record.offset,
                    "key": key,
                    "value": value,
                })
        return records[:max_records]
    finally:
        consumer.close(autocommit=False)


def apache_kafka_memory_add(text: str, namespace: str = "apache_kafka") -> str:
    """Store Kafka-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_add(f"[apache_kafka] {text}", ns=namespace)


def apache_kafka_memory_search(
    query: str, namespace: str = "apache_kafka", k: int = 3
) -> list[dict[str, str]]:
    """Search Kafka-related memory in the OKTIMAS memory layer."""
    from brain import memory_layer as ml

    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apache_kafka_record_output(agent_label: str, task: str, output: str) -> None:
    """Record non-empty output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek

    summary = f"[apache_kafka] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def apache_kafka_tool(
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
    """Discover Kafka or perform explicitly selected broker operations."""
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status", "get_info", "check"):
        return apache_kafka_get_info()
    if operation in ("list_topics", "topics"):
        return apache_kafka_list_topics(bootstrap_servers, client_options)
    if operation in ("produce", "publish"):
        return apache_kafka_produce(
            topic,
            value,
            key=key,
            bootstrap_servers=bootstrap_servers,
            client_options=client_options,
            approved=approved,
        )
    if operation in ("consume", "read"):
        return apache_kafka_consume(
            topic,
            bootstrap_servers=bootstrap_servers,
            client_options=client_options,
            max_records=max_records,
            timeout_ms=timeout_ms,
            group_id=group_id,
        )
    raise ValueError("op must be info, list_topics, produce, or consume")


__all__ = [
    "apache_kafka_consume",
    "apache_kafka_get_info",
    "apache_kafka_list_topics",
    "apache_kafka_memory_add",
    "apache_kafka_memory_search",
    "apache_kafka_produce",
    "apache_kafka_record_output",
    "apache_kafka_tool",
    "get_apache_kafka_status",
    "is_apache_kafka_available",
]
