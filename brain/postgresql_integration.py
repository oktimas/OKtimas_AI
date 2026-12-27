"""PostgreSQL integration for OKtimas — Database support.

Provides OKtimas-native access to PostgreSQL database.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any
import warnings

_POSTGRESQL_AVAILABLE = False
try:
    import psycopg2
    _POSTGRESQL_AVAILABLE = True
except Exception:
    psycopg2 = None
    _POSTGRESQL_AVAILABLE = False
    warnings.warn(
        "psycopg2 not installed. "
        "Install with: pip install psycopg2-binary"
    )

from brain import memory_layer as ml

_MAX_QUERY_CHARS = 16_384
_MAX_PARAMETER_BYTES = 65_536
_MAX_PARAMETERS = 1_000


def is_postgresql_available() -> bool:
    """Check if postgres is available."""
    return _POSTGRESQL_AVAILABLE


def get_postgresql_status() -> str:
    """Get status of postgres integration."""
    if _POSTGRESQL_AVAILABLE:
        return "🟡 PostgreSQL available"
    return "⚪ PostgreSQL not installed"


def postgresql_get_info() -> dict:
    """Return Postgresql integration info for discovery/registry."""
    return {
        "name": "Postgresql",
        "repo": "https://github.com/postgres/postgres",
        "license": "PostgreSQL License",
        "available": _POSTGRESQL_AVAILABLE,
        "status": get_postgresql_status(),
        "server_reachable": None,
        "capabilities": [
            "is_postgresql_available",
            "postgresql_memory_add",
            "postgresql_memory_search",
            "postgresql_record_output",
            "read_only_query",
            "timescaledb_extension_info",
        ],
    }


def postgresql_memory_add(text: str, namespace: str = "postgresql") -> str:
    """Add memory using PostgreSQL format."""
    full_text = f"[postgresql] {text}"
    return ml.mem_add(full_text, ns=namespace)


def postgresql_memory_search(query: str, namespace: str = "postgresql", k: int = 3) -> list:
    """Search memory using PostgreSQL query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def postgresql_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[postgresql] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def _validate_local_connection(host: str, port: int, dbname: str, user: str, timeout: float):
    if host not in {"localhost", "127.0.0.1", "::1"}:
        raise PermissionError("PostgreSQL adapter permits loopback connections only")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("port must be between 1 and 65535")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,63}", dbname):
        raise ValueError("dbname contains invalid characters")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,63}", user):
        raise ValueError("user contains invalid characters")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= 10:
        raise ValueError("timeout must be greater than 0 and at most 10 seconds")
    if os.environ.get("PGPASSWORD"):
        raise PermissionError("PGPASSWORD is blocked; configure an approved OS-vault provider")


def _read_only_query(
    sql: str,
    params: list[Any] | None = None,
    limit: int = 500,
    host: str = "127.0.0.1",
    port: int = 5432,
    dbname: str = "postgres",
    user: str = "postgres",
    timeout: float = 5.0,
):
    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("sql must be a non-empty SELECT query")
    statement = sql.strip()
    if (
        ";" in statement
        or "--" in statement
        or "/*" in statement
        or re.search(
            r"\b(pg_read_file|pg_read_binary_file|pg_ls_dir|pg_stat_file|"
            r"pg_write_file|pg_write_binary_file|pg_terminate_backend|"
            r"pg_cancel_backend|pg_advisory_[a-z_]+|pg_sleep|"
            r"pg_notify|set_config|nextval|setval|lo_import|lo_export|"
            r"dblink[a-z_]*|http_[a-z_]+)\s*\(",
            statement,
            re.IGNORECASE,
        )
        or not re.match(r"^(SELECT|SHOW|EXPLAIN)\b", statement, re.IGNORECASE)
    ):
        raise PermissionError("Only one read-only SELECT/SHOW/EXPLAIN query is allowed")
    if len(statement) > _MAX_QUERY_CHARS:
        raise ValueError(f"sql must not exceed {_MAX_QUERY_CHARS} characters")
    if params is not None and not isinstance(params, list):
        raise ValueError("params must be a positional parameter list")
    if params is not None and len(params) > _MAX_PARAMETERS:
        raise ValueError(f"params must contain at most {_MAX_PARAMETERS} items")
    if params is not None:
        try:
            parameter_bytes = len(
                json.dumps(params, allow_nan=False).encode("utf-8")
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("params must contain only finite JSON values") from exc
        if parameter_bytes > _MAX_PARAMETER_BYTES:
            raise ValueError(f"serialized params must not exceed {_MAX_PARAMETER_BYTES} bytes")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    if not _POSTGRESQL_AVAILABLE:
        raise RuntimeError("PostgreSQL driver is unavailable; install the optional `postgres` extra")
    _validate_local_connection(host, port, dbname, user, timeout)
    conn = psycopg2.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        connect_timeout=max(1, int(timeout)),
    )
    try:
        conn.set_session(readonly=True, autocommit=False)
        with conn.cursor() as cursor:
            statement_timeout_ms = max(1, min(10_000, int(timeout * 1000)))
            cursor.execute(
                "SELECT set_config('statement_timeout', %s, true)",
                (f"{statement_timeout_ms}ms",),
            )
            cursor.execute(statement, params or [])
            columns = [
                column.name if hasattr(column, "name") else column[0]
                for column in (cursor.description or [])
            ]
            rows = cursor.fetchmany(limit + 1)
            truncated = len(rows) > limit
            return {
                "columns": columns,
                "rows": [dict(zip(columns, row)) for row in rows[:limit]],
                "truncated": truncated,
            }
    finally:
        conn.rollback()
        conn.close()


def postgresql_tool(
    op: str = "info",
    sql: str = "",
    params: list[Any] | None = None,
    limit: int = 500,
    approved: bool = False,
    host: str = "127.0.0.1",
    port: int = 5432,
    dbname: str = "postgres",
    user: str = "postgres",
    timeout: float = 5.0,
) -> dict[str, Any]:
    if op == "info":
        return postgresql_get_info()
    if op not in {"query", "timescaledb_info"}:
        raise ValueError("op must be one of: info, query, timescaledb_info")
    if approved is not True:
        raise PermissionError(f"PostgreSQL {op} requires approved=True")
    query = sql
    query_params = params
    if op == "timescaledb_info":
        query = (
            "SELECT extversion FROM pg_extension "
            "WHERE extname = %s"
        )
        query_params = ["timescaledb"]
    return _read_only_query(
        query,
        query_params,
        limit=limit,
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        timeout=timeout,
    )


def timescaledb_tool(
    op: str = "info",
    approved: bool = False,
    host: str = "127.0.0.1",
    port: int = 5432,
    dbname: str = "postgres",
    user: str = "postgres",
    timeout: float = 5.0,
) -> dict[str, Any]:
    if op == "info":
        return {
            "name": "TimescaleDB",
            "repo": "https://github.com/timescale/timescaledb",
            "license": "API-only adapter; TimescaleDB source is not vendored",
            "available": _POSTGRESQL_AVAILABLE,
            "capabilities": ["extension_info", "list_hypertables"],
        }
    if op == "extension_info":
        return postgresql_tool(
            op="timescaledb_info",
            approved=approved,
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            timeout=timeout,
        )
    if op == "list_hypertables":
        if approved is not True:
            raise PermissionError("TimescaleDB hypertable inspection requires approved=True")
        return _read_only_query(
            "SELECT hypertable_schema, hypertable_name "
            "FROM timescaledb_information.hypertables "
            "ORDER BY hypertable_schema, hypertable_name",
            limit=100,
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            timeout=timeout,
        )
    raise ValueError("op must be one of: info, extension_info, list_hypertables")
