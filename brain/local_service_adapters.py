"""Loopback-only API adapters for self-hosted orchestration and dashboard services."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


_MAX_RESPONSE_BYTES = 1_048_576
_MAX_TIMEOUT = 15.0
_MAX_SGLANG_PROMPT_CHARS = 16_384
_MAX_SGLANG_MESSAGES = 32
_MAX_SGLANG_COMPLETION_TOKENS = 2048
_MAX_RASA_TEXT_CHARS = 16_384
_SERVICES = {
    "airflow": {
        "repo": "https://github.com/apache/airflow",
        "license": "Apache-2.0",
        "env": "OKTIMAS_AIRFLOW_URL",
        "default": "http://127.0.0.1:8080",
        "operations": [
            "info", "health", "list_dags", "get_dag", "list_dag_runs",
            "list_task_instances", "get_task_instance", "trigger_dag",
        ],
    },
    "debezium": {
        "repo": "https://github.com/debezium/debezium",
        "license": "Apache-2.0",
        "env": "OKTIMAS_DEBEZIUM_URL",
        "default": "http://127.0.0.1:8083",
        "operations": ["info", "list_connectors", "connector_status", "create_connector", "delete_connector"],
    },
    "clickhouse": {
        "repo": "https://github.com/ClickHouse/ClickHouse",
        "license": "Apache-2.0",
        "env": "OKTIMAS_CLICKHOUSE_URL",
        "default": "http://127.0.0.1:8123",
        "operations": ["info", "query"],
    },
    "rasa": {
        "repo": "https://github.com/RasaHQ/rasa",
        "license": "Apache-2.0",
        "env": "OKTIMAS_RASA_URL",
        "default": "http://127.0.0.1:5005",
        "operations": ["info", "health", "parse"],
    },
    "superset": {
        "repo": "https://github.com/apache/superset",
        "license": "Apache-2.0",
        "env": "OKTIMAS_SUPERSET_URL",
        "default": "http://127.0.0.1:8088",
        "operations": ["info", "health"],
    },
    "metabase": {
        "repo": "https://github.com/metabase/metabase",
        "license": "AGPL-3.0",
        "env": "OKTIMAS_METABASE_URL",
        "default": "http://127.0.0.1:3000",
        "operations": ["info", "health"],
    },
    "otel_collector": {
        "repo": "https://github.com/open-telemetry/opentelemetry-collector",
        "license": "Apache-2.0",
        "env": "OKTIMAS_OTEL_HEALTH_URL",
        "default": "http://127.0.0.1:13133",
        "operations": ["info", "health"],
    },
    "streamlit": {
        "repo": "https://github.com/streamlit/streamlit",
        "license": "Apache-2.0",
        "env": "OKTIMAS_STREAMLIT_URL",
        "default": "http://127.0.0.1:8501",
        "operations": ["info", "health"],
    },
    "gradio": {
        "repo": "https://github.com/gradio-app/gradio",
        "license": "Apache-2.0",
        "env": "OKTIMAS_GRADIO_URL",
        "default": "http://127.0.0.1:7860",
        "operations": ["info", "health"],
    },
    "sglang": {
        "repo": "https://github.com/sgl-project/sglang",
        "license": "Apache-2.0",
        "env": "OKTIMAS_SGLANG_URL",
        "default": "http://127.0.0.1:30000",
        "operations": ["info", "health", "models", "chat", "generate"],
    },
    "prometheus": {
        "repo": "https://github.com/prometheus/prometheus",
        "license": "Apache-2.0",
        "env": "OKTIMAS_PROMETHEUS_URL",
        "default": "http://127.0.0.1:9090",
        "operations": ["info", "health", "query"],
    },
    "grafana": {
        "repo": "https://github.com/grafana/grafana",
        "license": "AGPL-3.0",
        "env": "OKTIMAS_GRAFANA_URL",
        "default": "http://127.0.0.1:3000",
        "operations": ["info", "health"],
    },
    "opa": {
        "repo": "https://github.com/open-policy-agent/opa",
        "license": "Apache-2.0",
        "env": "OKTIMAS_OPA_URL",
        "default": "http://127.0.0.1:8181",
        "operations": ["info", "health", "evaluate"],
    },
    "openfga": {
        "repo": "https://github.com/openfga/openfga",
        "license": "Apache-2.0",
        "env": "OKTIMAS_OPENFGA_URL",
        "default": "http://127.0.0.1:8080",
        "operations": ["info", "health"],
    },
    "keycloak": {
        "repo": "https://github.com/keycloak/keycloak",
        "license": "Apache-2.0",
        "env": "OKTIMAS_KEYCLOAK_URL",
        "default": "http://127.0.0.1:8080",
        "operations": ["info", "health"],
    },
    "hashicorp_vault": {
        "repo": "https://github.com/hashicorp/vault",
        "license": "BUSL-1.1 for Vault 1.15+; verify release-specific terms",
        "env": "OKTIMAS_VAULT_URL",
        "default": "http://127.0.0.1:8200",
        "operations": ["info", "health"],
    },
}

_HEALTH_PATHS = {
    "airflow": "/api/v1/health",
    "rasa": "/status",
    "superset": "/health",
    "metabase": "/api/health",
    "otel_collector": "/",
    "streamlit": "/_stcore/health",
    "gradio": "/config",
    "sglang": "/health",
    "prometheus": "/-/healthy",
    "grafana": "/api/health",
    "opa": "/health",
    "openfga": "/healthz",
    "keycloak": "/health/ready",
    "hashicorp_vault": (
        "/v1/sys/health?standbyok=true&perfstandbyok=true&activecode=200&"
        "standbycode=200&perfstandbycode=200&sealedcode=200&uninitcode=200&"
        "drsecondarycode=200"
    ),
}


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "redirects are disabled", headers, fp)


def _service_info(service: str) -> dict[str, Any]:
    try:
        spec = _SERVICES[service]
    except KeyError as exc:
        raise ValueError(f"Unknown service: {service}") from exc
    return {
        "name": service,
        "repo": spec["repo"],
        "license": spec["license"],
        "source_vendored": False,
        "base_url": _base_url(service, None),
        "network_scope": "loopback only; redirects and credentials are disabled",
        "operations": list(spec["operations"]),
    }


def _base_url(service: str, supplied: str | None) -> str:
    if service not in _SERVICES:
        raise ValueError(f"Unknown service: {service}")
    spec = _SERVICES[service]
    raw = supplied or os.environ.get(spec["env"], spec["default"])
    parsed = urlsplit(raw)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in {"localhost", "127.0.0.1", "::1"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise PermissionError("Service adapters permit only credential-free HTTP loopback URLs")
    if parsed.path not in ("", "/"):
        raise ValueError("base_url must not contain a path")
    return raw.rstrip("/")


def _request_json(
    url: str,
    *,
    method: str = "GET",
    payload: Any = None,
    timeout: float = 5.0,
) -> Any:
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= _MAX_TIMEOUT:
        raise ValueError(f"timeout must be greater than 0 and at most {_MAX_TIMEOUT:g} seconds")
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        url,
        data=body,
        method=method,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
    )
    opener = build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=float(timeout)) as response:
            data = response.read(_MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise RuntimeError(f"Local service returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise ConnectionError(f"Could not connect to local service: {exc.reason}") from exc
    if len(data) > _MAX_RESPONSE_BYTES:
        raise ValueError("Local service response exceeds the 1 MiB limit")
    text = data.decode("utf-8")
    if not text.strip():
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def _require_approval(approved: bool, action: str) -> None:
    if approved is not True:
        raise PermissionError(f"{action} requires approved=True")


def service_tool(
    service: str,
    op: str = "info",
    *,
    base_url: str | None = None,
    name: str = "",
    dag_id: str = "",
    connector_id: str = "",
    payload: Mapping[str, Any] | None = None,
    sql: str = "",
    policy_path: str = "",
    input_data: Mapping[str, Any] | None = None,
    run_id: str = "",
    conf: Mapping[str, Any] | None = None,
    dag_run_id: str = "",
    task_id: str = "",
    limit: int = 100,
    model: str = "",
    prompt: str = "",
    messages: list[Mapping[str, Any]] | None = None,
    max_tokens: int = 512,
    text: str = "",
    approved: bool = False,
    timeout: float = 5.0,
) -> Any:
    """Call a small operation allowlist against a loopback service only."""
    spec = _SERVICES.get(service)
    if spec is None:
        raise ValueError(f"Unknown service: {service}")
    if op not in spec["operations"]:
        raise ValueError(f"Unsupported {service} operation: {op}")
    if op == "info":
        return _service_info(service)

    root = _base_url(service, base_url)
    if service == "airflow":
        if op == "health":
            path, method, data = "/api/v1/health", "GET", None
        elif op == "list_dags":
            if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
                raise ValueError("limit must be an integer from 1 to 100")
            path, method, data = f"/api/v1/dags?limit={limit}", "GET", None
        elif op == "get_dag":
            if not dag_id:
                raise ValueError("dag_id is required")
            path, method, data = f"/api/v1/dags/{quote(dag_id, safe='')}", "GET", None
        elif op == "list_dag_runs":
            if not dag_id:
                raise ValueError("dag_id is required")
            if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
                raise ValueError("limit must be an integer from 1 to 100")
            path = f"/api/v1/dags/{quote(dag_id, safe='')}/dagRuns?limit={limit}"
            method, data = "GET", None
        elif op == "list_task_instances":
            if not dag_id or not dag_run_id:
                raise ValueError("dag_id and dag_run_id are required")
            if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
                raise ValueError("limit must be an integer from 1 to 100")
            path = (
                f"/api/v1/dags/{quote(dag_id, safe='')}/dagRuns/"
                f"{quote(dag_run_id, safe='')}/taskInstances?limit={limit}"
            )
            method, data = "GET", None
        elif op == "get_task_instance":
            if not dag_id or not dag_run_id or not task_id:
                raise ValueError("dag_id, dag_run_id, and task_id are required")
            path = (
                f"/api/v1/dags/{quote(dag_id, safe='')}/dagRuns/"
                f"{quote(dag_run_id, safe='')}/taskInstances/{quote(task_id, safe='')}"
            )
            method, data = "GET", None
        else:
            _require_approval(approved, "Airflow DAG trigger")
            if not dag_id:
                raise ValueError("dag_id is required")
            run_payload = {"conf": dict(conf or {})}
            if run_id:
                run_payload["dag_run_id"] = run_id
            path, method, data = f"/api/v1/dags/{quote(dag_id, safe='')}/dagRuns", "POST", run_payload
    elif service == "debezium":
        if op == "list_connectors":
            path, method, data = "/connectors", "GET", None
        elif op == "connector_status":
            if not connector_id:
                raise ValueError("connector_id is required")
            path, method, data = f"/connectors/{quote(connector_id, safe='')}/status", "GET", None
        elif op == "create_connector":
            _require_approval(approved, "Debezium connector creation")
            if not isinstance(payload, Mapping):
                raise ValueError("payload must be the connector configuration object")
            path, method, data = "/connectors", "POST", dict(payload)
        else:
            _require_approval(approved, "Debezium connector deletion")
            if not connector_id:
                raise ValueError("connector_id is required")
            path, method, data = f"/connectors/{quote(connector_id, safe='')}", "DELETE", None
    elif service == "clickhouse":
        statement = sql.strip()
        _require_approval(approved, "ClickHouse query")
        if (
            not statement
            or ";" in statement
            or "--" in statement
            or "/*" in statement
            or re.search(r"\bINTO\s+(OUTFILE|DUMPFILE)\b", statement, re.IGNORECASE)
            or re.search(
                r"\b(url|urlcluster|s3|s3cluster|hdfs|hdfscluster|file|filecluster|"
                r"remote|remotesecure|cluster|clusterallreplicas|mysql|postgresql|"
                r"jdbc|odbc|mongodb|redis|azureblobstorage|iceberg|hudi|deltalake|"
                r"hive|executable|input|generaterandom|generateserial)\s*\(",
                statement,
                re.IGNORECASE,
            )
            or not re.match(r"^(SELECT|SHOW|DESCRIBE|DESC|EXPLAIN)\b", statement, re.IGNORECASE)
        ):
            raise PermissionError("ClickHouse adapter permits one read-only SELECT/SHOW/DESCRIBE/EXPLAIN statement")
        path, method = "/?readonly=1&max_execution_time=5", "POST"
        data = statement.encode("utf-8")
        request = Request(
            root + path,
            data=data,
            method=method,
            headers={"Accept": "application/json", "Content-Type": "text/plain; charset=utf-8"},
        )
        return _open_raw(request, timeout)
    elif service == "prometheus":
        if op == "health":
            path, method, data = "/-/healthy", "GET", None
        else:
            query = sql.strip()
            if not query or len(query) > 2000:
                raise ValueError("PromQL query must contain 1-2000 characters")
            _require_approval(approved, "Prometheus metrics query")
            path = "/api/v1/query?query=" + quote(query, safe="")
            method, data = "GET", None
    elif service == "sglang":
        if op == "models":
            path, method, data = "/v1/models", "GET", None
        elif op == "chat":
            if not isinstance(model, str) or not model.strip():
                raise ValueError("model is required")
            if not isinstance(messages, list) or not 1 <= len(messages) <= _MAX_SGLANG_MESSAGES:
                raise ValueError(f"messages must contain 1 to {_MAX_SGLANG_MESSAGES} items")
            normalized_messages = []
            total_chars = 0
            for index, message in enumerate(messages):
                if not isinstance(message, Mapping) or set(message) != {"role", "content"}:
                    raise ValueError(f"message {index} must contain only role and content")
                role, content = message["role"], message["content"]
                if not isinstance(role, str) or role not in {"system", "user", "assistant"}:
                    raise ValueError(f"message {index} has an unsupported role")
                if not isinstance(content, str) or not content:
                    raise ValueError(f"message {index} content must be non-empty text")
                total_chars += len(content)
                normalized_messages.append({"role": role, "content": content})
            if total_chars > _MAX_SGLANG_PROMPT_CHARS:
                raise ValueError(f"combined message content exceeds {_MAX_SGLANG_PROMPT_CHARS} characters")
            if not any(message["role"] == "user" for message in normalized_messages):
                raise ValueError("at least one user message is required")
            if len(model.strip()) > 256:
                raise ValueError("model must not exceed 256 characters")
            if (
                isinstance(max_tokens, bool)
                or not isinstance(max_tokens, int)
                or not 1 <= max_tokens <= _MAX_SGLANG_COMPLETION_TOKENS
            ):
                raise ValueError(
                    f"max_tokens must be an integer from 1 to {_MAX_SGLANG_COMPLETION_TOKENS}"
                )
            path, method = "/v1/chat/completions", "POST"
            data = {
                "model": model.strip(),
                "messages": normalized_messages,
                "max_tokens": max_tokens,
                "stream": False,
            }
        else:
            if not isinstance(model, str) or not model.strip():
                raise ValueError("model is required")
            if len(model.strip()) > 256:
                raise ValueError("model must not exceed 256 characters")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("prompt is required")
            if len(prompt) > _MAX_SGLANG_PROMPT_CHARS:
                raise ValueError(
                    f"prompt exceeds {_MAX_SGLANG_PROMPT_CHARS} characters"
                )
            if (
                isinstance(max_tokens, bool)
                or not isinstance(max_tokens, int)
                or not 1 <= max_tokens <= _MAX_SGLANG_COMPLETION_TOKENS
            ):
                raise ValueError(
                    f"max_tokens must be an integer from 1 to {_MAX_SGLANG_COMPLETION_TOKENS}"
                )
            path, method = "/v1/completions", "POST"
            data = {
                "model": model.strip(),
                "prompt": prompt,
                "max_tokens": max_tokens,
                "stream": False,
            }
    elif service == "rasa":
        if op == "health":
            path, method, data = "/status", "GET", None
        else:
            if not isinstance(text, str) or not text.strip():
                raise ValueError("text is required")
            if len(text) > _MAX_RASA_TEXT_CHARS:
                raise ValueError(f"text exceeds {_MAX_RASA_TEXT_CHARS} characters")
            path, method = "/model/parse", "POST"
            data = {"text": text.strip()}
    elif service == "opa":
        if op == "health":
            path, method, data = "/health", "GET", None
        else:
            normalized = policy_path.strip().strip("/")
            if not re.fullmatch(r"v1/data(?:/[A-Za-z0-9_-]+)+", normalized):
                raise ValueError("policy_path must be a /v1/data/<package>/<rule> path")
            _require_approval(approved, "OPA policy evaluation")
            path, method, data = "/" + normalized, "POST", {"input": dict(input_data or {})}
    else:
        path, method, data = _HEALTH_PATHS[service], "GET", None

    return _request_json(root + path, method=method, payload=data, timeout=timeout)


def _open_raw(request: Request, timeout: float) -> str:
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= _MAX_TIMEOUT:
        raise ValueError(f"timeout must be greater than 0 and at most {_MAX_TIMEOUT:g} seconds")
    opener = build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=float(timeout)) as response:
            data = response.read(_MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise RuntimeError(f"Local service returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise ConnectionError(f"Could not connect to local service: {exc.reason}") from exc
    if len(data) > _MAX_RESPONSE_BYTES:
        raise ValueError("Local service response exceeds the 1 MiB limit")
    return data.decode("utf-8")


def airflow_tool(**kwargs):
    return service_tool("airflow", **kwargs)


def debezium_tool(**kwargs):
    return service_tool("debezium", **kwargs)


def clickhouse_tool(**kwargs):
    return service_tool("clickhouse", **kwargs)


def rasa_tool(**kwargs):
    return service_tool("rasa", **kwargs)


def superset_tool(**kwargs):
    return service_tool("superset", **kwargs)


def metabase_tool(**kwargs):
    return service_tool("metabase", **kwargs)


def otel_collector_tool(**kwargs):
    return service_tool("otel_collector", **kwargs)


def streamlit_tool(**kwargs):
    return service_tool("streamlit", **kwargs)


def gradio_tool(**kwargs):
    return service_tool("gradio", **kwargs)


def sglang_tool(**kwargs):
    return service_tool("sglang", **kwargs)


def prometheus_tool(**kwargs):
    return service_tool("prometheus", **kwargs)


def grafana_tool(**kwargs):
    return service_tool("grafana", **kwargs)


def opa_service_tool(**kwargs):
    return service_tool("opa", **kwargs)


def openfga_service_tool(**kwargs):
    return service_tool("openfga", **kwargs)


def keycloak_service_tool(**kwargs):
    return service_tool("keycloak", **kwargs)


def hashicorp_vault_service_tool(**kwargs):
    return service_tool("hashicorp_vault", **kwargs)


__all__ = [
    "airflow_tool",
    "clickhouse_tool",
    "debezium_tool",
    "grafana_tool",
    "gradio_tool",
    "hashicorp_vault_service_tool",
    "keycloak_service_tool",
    "metabase_tool",
    "opa_service_tool",
    "openfga_service_tool",
    "otel_collector_tool",
    "prometheus_tool",
    "rasa_tool",
    "service_tool",
    "sglang_tool",
    "streamlit_tool",
    "superset_tool",
]
