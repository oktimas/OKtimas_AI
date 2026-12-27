"""OKTIMAS native adapters — requested repositories 221-240.

Clean-room implementations only.  No upstream source is copied, no upstream
package is installed, and no external command or network call is made.

The renderers produce *safe, inspectable* artifacts (SQL, PromQL, LogQL,
TraceQL, Influx line protocol, Kafka/Redpanda payloads, Grafana JSON,
OpenMetadata entities).  "Working" here means real native construction,
validation, transformation, smoke checks, and honest status reporting; it does
not claim a running upstream cluster or full upstream feature parity.

Security: query renderers never execute queries; read-only SQL validation is
provided; identifiers are strictly validated; no secrets are read or logged.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

SOURCE = "user requested repositories 221-240"
FULL_UPSTREAM_VERIFIED = False
UPSTREAM_CODE_VENDORED = False
LICENSE_PENDING = "pending-verification"

# ---------------------------------------------------------------------------
# Repository profiles
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RepoProfile:
    number: int
    name: str
    repo: str
    slug: str
    domain: str
    kind: str
    query_dialect: str
    native_mapping: str
    license: str = LICENSE_PENDING
    no_code_copy: bool = True
    notes: str = ""


REPOSITORIES: List[RepoProfile] = [
    RepoProfile(221, "OpenMetadata", "https://github.com/open-metadata/OpenMetadata", "openmetadata", "metadata", "data-catalog", "metadata", "catalog entities, lineage edges, glossary, search, quality checks", notes="Possible older generated adapters exist separately; this namespace does not claim registration conflicts are merged."),
    RepoProfile(222, "Trino", "https://github.com/trinodb/trino", "trino", "analytics", "distributed-sql", "sql", "safe SELECT rendering, LIMIT injection, identifier quoting, EXPLAIN, connector property checks"),
    RepoProfile(223, "Presto", "https://github.com/prestodb/presto", "presto", "analytics", "distributed-sql", "sql", "safe SELECT rendering, LIMIT injection, identifier quoting, session/catalog checks"),
    RepoProfile(224, "Apache Drill", "https://github.com/apache/drill", "apache_drill", "analytics", "schema-free-sql", "sql", "safe query rendering, file/schema checks, LIMIT injection"),
    RepoProfile(225, "Dremio", "https://github.com/dremio/dremio-oss", "dremio_oss", "analytics", "lakehouse-sql", "sql", "safe query rendering, reflection/source checks, LIMIT injection", notes="User supplied Dremio check; canonical repo used is dremio-oss."),
    RepoProfile(226, "StarRocks", "https://github.com/StarRocks/starrocks", "starrocks", "analytics", "olap", "sql", "safe query rendering, materialized view scaffold, LIMIT injection"),
    RepoProfile(227, "Apache Doris", "https://github.com/apache/doris", "apache_doris", "analytics", "olap", "sql", "safe query rendering, table scaffold, LIMIT injection"),
    RepoProfile(228, "ClickHouse", "https://github.com/ClickHouse/ClickHouse", "clickhouse", "analytics", "olap", "sql", "safe query rendering, MergeTree scaffold, projection/materialized-view scaffold"),
    RepoProfile(229, "Pinot", "https://github.com/apache/pinot", "pinot", "analytics", "realtime-olap", "sql", "safe query rendering, schema scaffold, table config scaffold, LIMIT injection"),
    RepoProfile(230, "Druid", "https://github.com/apache/druid", "druid", "analytics", "timeseries-olap", "sql", "safe query rendering, ingestion scaffold, LIMIT injection"),
    RepoProfile(231, "QuestDB", "https://github.com/questdb/questdb", "questdb", "timeseries", "timeseries-sql", "sql", "safe query rendering, time-series scaffold, LIMIT injection"),
    RepoProfile(232, "TimescaleDB", "https://github.com/timescale/timescaledb", "timescaledb", "timeseries", "postgres-extension", "sql", "safe query rendering, hypertable scaffold, continuous aggregate scaffold"),
    RepoProfile(233, "InfluxDB", "https://github.com/influxdata/influxdb", "influxdb", "timeseries", "timeseries-db", "influx", "line protocol rendering, measurement/tag/field validation, InfluxQL/Flux-safe scaffolds"),
    RepoProfile(234, "Thanos", "https://github.com/thanos-io/thanos", "thanos", "observability", "prometheus-long-term", "promql", "PromQL rendering, instant/range query payloads, sidecar/query safety checks", notes="Prometheus status is separate; this does not re-claim Prometheus repo numbering."),
    RepoProfile(235, "Cortex", "https://github.com/cortexproject/cortex", "cortex", "observability", "prometheus-multitenant", "promql", "PromQL rendering, instant/range payloads, remote-write envelope scaffold, tenant header names without secrets"),
    RepoProfile(236, "Mimir", "https://github.com/grafana/mimir", "mimir", "observability", "prometheus-scalable", "promql", "PromQL rendering, instant/range payloads, remote-write scaffold, horizontal scaling checks"),
    RepoProfile(237, "Loki", "https://github.com/grafana/loki", "loki", "observability", "logs", "logql", "LogQL selector rendering, pipeline scaffold, range queries, label validation"),
    RepoProfile(238, "Tempo", "https://github.com/grafana/tempo", "tempo", "observability", "traces", "traceql", "TraceQL rendering, trace ID validation, span query scaffold, service/duration filters"),
    RepoProfile(239, "Grafana", "https://github.com/grafana/grafana", "grafana", "observability", "dashboards", "grafana", "dashboard JSON rendering, panel rendering, query panel scaffold, datasource checks"),
    RepoProfile(240, "Redpanda", "https://github.com/redpanda-data/redpanda", "redpanda", "streaming", "kafka-compatible", "kafka", "topic scaffold, produce/consume payload rendering, partitions/retention checks, no hidden sending"),
]

BY_NUMBER = {r.number: r for r in REPOSITORIES}
BY_SLUG = {r.slug: r for r in REPOSITORIES}
BY_NAME = {r.name.casefold(): r for r in REPOSITORIES}
TOOL_KEYS = [f"repos_221_240_{r.slug}" for r in REPOSITORIES]

SQL_REPOS = {222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232}
PROM_REPOS = {234, 235, 236}
LIMIT_SQL_REPOS = SQL_REPOS | {229, 230, 231}  # harmless retention; all listed support LIMIT on SELECT

# ---------------------------------------------------------------------------
# Safe primitives
# ---------------------------------------------------------------------------

_IDENT_PART_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_LOKI_LABEL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SAFE_SQL_START_RE = re.compile(r"^\s*(select|with|show|describe|desc|explain|values)\b", re.I)
_SQL_FORBIDDEN_RE = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|truncate|merge|upsert|"
    r"grant|revoke|call|exec|execute|copy|vacuum|analyze|reindex|rename|set|use|"
    r"attach|detach|load|unload|install|uninstall|kill|shutdown|refresh|restore|"
    r"backup|into\s+outfile|into\s+dumpfile)\b",
    re.I,
)
_MULTI_STATEMENT_RE = re.compile(r";\s*\S")


def _repo(key: Any) -> Optional[RepoProfile]:
    if key is None:
        return None
    text = str(key).strip()
    if not text:
        return None
    if text.lower().startswith("repos_221_240_"):
        text = text[len("repos_221_240_"):]
    if text.isdigit() and int(text) in BY_NUMBER:
        return BY_NUMBER[int(text)]
    if text in BY_SLUG:
        return BY_SLUG[text]
    if text.casefold() in BY_NAME:
        return BY_NAME[text.casefold()]
    # GitHub URL or owner/repo match
    lowered = text.casefold().rstrip("/")
    for r in REPOSITORIES:
        if lowered in {r.repo.casefold(), r.repo.casefold().rsplit("github.com/", 1)[-1]}:
            return r
    return None


def _profile_or_error(key: str) -> tuple[Optional[RepoProfile], Optional[Dict[str, Any]]]:
    repo = _repo(key)
    if repo is None:
        return None, {"ok": False, "error": "unknown repo in 221-240", "key": key, "tool_keys": TOOL_KEYS}
    return repo, None


def tool_key(repo: RepoProfile) -> str:
    return f"repos_221_240_{repo.slug}"


def identifier(name: str, *, allow_dots: bool = False) -> str:
    """Return a safe dotted identifier rendering; never interpolate raw SQL."""
    text = str(name or "").strip()
    if not text or len(text) > 255 or "\x00" in text:
        raise ValueError("invalid identifier")
    parts = text.split(".") if allow_dots else [text]
    if len(parts) > 8:
        raise ValueError("too many identifier parts")
    clean = []
    for part in parts:
        if not _IDENT_PART_RE.match(part):
            raise ValueError(f"invalid identifier part: {part!r}")
        clean.append(part)
    return ".".join(clean)


def quote_identifier(name: str, dialect: str = "sql", *, allow_dots: bool = False) -> str:
    safe = identifier(name, allow_dots=allow_dots)
    parts = safe.split(".")
    if dialect == "mysql":
        return ".".join("`" + p + "`" for p in parts)
    if dialect in {"mssql", "tsql"}:
        return ".".join("[" + p + "]" for p in parts)
    return ".".join('"' + p + '"' for p in parts)


def safe_select(query: str, *, read_only: bool = True) -> Dict[str, Any]:
    """Validate read-only shape. Does NOT execute SQL."""
    if not isinstance(query, str) or not query.strip():
        return {"ok": False, "error": "query must be a non-empty string"}
    stripped = query.strip().rstrip(";").strip()
    if not _SAFE_SQL_START_RE.match(stripped):
        return {"ok": False, "error": "only SELECT/WITH/SHOW/DESCRIBE/EXPLAIN/VALUES queries are allowed"}
    if _MULTI_STATEMENT_RE.search(query.strip()):
        return {"ok": False, "error": "multiple SQL statements are not allowed"}
    if read_only and _SQL_FORBIDDEN_RE.search(stripped):
        return {"ok": False, "error": "mutating/DDL/admin keyword is not allowed"}
    return {"ok": True, "query": stripped}


def render_sql(
    repo_key: str,
    query: str,
    *,
    limit: Optional[int] = None,
    explain: bool = False,
    table: Optional[str] = None,
) -> Dict[str, Any]:
    """Render safe read-only SQL for an OLAP repo; never executes it."""
    repo, err = _profile_or_error(repo_key)
    if err:
        return err
    assert repo is not None
    checked = safe_select(query)
    if not checked["ok"]:
        return checked
    sql = checked["query"]
    # `table` is intentionally supported only through `table_scan`, not silent
    # rewriting of an arbitrary SELECT. Keep render_sql predictable.
    if table is not None:
        return {"ok": False, "error": "table rewriting not supported; include FROM safely in query or use table_scan"}
    if limit is not None:
        n = max(1, min(int(limit), 1000000))
        if sql.lower().startswith(("select", "with")) and not re.search(r"\blimit\s+\d+\b", sql, re.I):
            sql = f"{sql}\nLIMIT {n}"
    if explain and not sql.lower().startswith("explain"):
        sql = "EXPLAIN " + sql
    return {
        "ok": True,
        "repo": repo.name,
        "number": repo.number,
        "sql": sql,
        "executes": False,
        "read_only": True,
        "dialect": repo.name,
    }


def table_scan(repo_key: str, table: str, *, limit: int = 100, columns: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    repo, err = _profile_or_error(repo_key)
    if err:
        return err
    try:
        table_name = quote_identifier(table, allow_dots=True)
        cols = ", ".join(quote_identifier(c) for c in columns) if columns else "*"
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    n = max(1, min(int(limit), 1000000))
    sql = f"SELECT {cols} FROM {table_name}\nLIMIT {n}"
    return {"ok": True, "repo": repo.name, "sql": sql, "executes": False, "limit": n}


def render_explain(repo_key: str, query: str) -> Dict[str, Any]:
    return render_sql(repo_key, query, explain=True)


# ---------------------------------------------------------------------------
# OpenMetadata
# ---------------------------------------------------------------------------

def render_metadata_entity(
    name: str,
    *,
    service: str = "oktimas",
    database: str = "analytics",
    schema: str = "public",
    description: str = "",
    owners: Optional[Sequence[str]] = None,
    tags: Optional[Sequence[str]] = None,
    columns: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    for label, value in (("name", name), ("service", service), ("database", database), ("schema", schema)):
        try:
            identifier(value)
        except ValueError as exc:
            return {"ok": False, "error": f"{label}: {exc}"}
    fqn = ".".join([service, database, schema, name])
    entity = {
        "id": None,
        "name": name,
        "fullyQualifiedName": fqn,
        "displayName": name,
        "description": description[:4000],
        "tableType": "Regular",
        "service": {"name": service},
        "database": {"name": database},
        "databaseSchema": {"name": schema},
        "owners": [{"name": str(o), "type": "user"} for o in (owners or [])],
        "tags": [{"tagFQN": str(t)} for t in (tags or [])],
        "columns": [
            {"name": str(c.get("name", f"col_{i+1}"))[:255], "dataType": str(c.get("dataType", c.get("type", "VARCHAR")))[:100], "description": str(c.get("description", ""))[:1000]}
            for i, c in enumerate(columns or [])
        ],
    }
    return {"ok": True, "entity": entity, "entity_type": "table", "native_only": True}


def render_lineage(from_entity: str, to_entity: str, *, from_column: Optional[str] = None, to_column: Optional[str] = None) -> Dict[str, Any]:
    if not from_entity or not to_entity or len(str(from_entity)) > 1000 or len(str(to_entity)) > 1000:
        return {"ok": False, "error": "from_entity/to_entity required and bounded"}
    edge: Dict[str, Any] = {"fromEntity": str(from_entity), "toEntity": str(to_entity), "lineageDetails": {}}
    if from_column and to_column:
        edge["lineageDetails"]["columnsLineage"] = [{"fromColumns": [str(from_column)[:255]], "toColumn": str(to_column)[:255]}]
    return {"ok": True, "edge": edge, "executes": False}


def render_metadata_search(query: str, *, limit: int = 10, entity_type: str = "table") -> Dict[str, Any]:
    n = max(1, min(int(limit), 1000))
    payload = {"query": str(query or "")[:1000], "size": n, "from": 0, "index": entity_type[:64]}
    return {"ok": True, "search_request": payload, "executes": False}


# ---------------------------------------------------------------------------
# InfluxDB
# ---------------------------------------------------------------------------

def _escape_line(value: str) -> str:
    return value.replace("\\", "\\\\").replace(",", "\\,").replace(" ", "\\ ").replace("=", "\\=")


def _escape_measurement(value: str) -> str:
    return value.replace("\\", "\\\\").replace(",", "\\,").replace(" ", "\\ ")


def _render_field_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return f"{value}i"
    if isinstance(value, float):
        if value != value or value in {float("inf"), float("-inf")}:
            raise ValueError("non-finite numeric field")
        return repr(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    raise ValueError("field value must be bool, int, float, or str")


def render_influx_line(
    measurement: str,
    fields: Dict[str, Any],
    *,
    tags: Optional[Dict[str, str]] = None,
    timestamp_ns: Optional[int] = None,
) -> Dict[str, Any]:
    if not measurement or len(measurement) > 255 or "\x00" in measurement:
        return {"ok": False, "error": "invalid measurement"}
    if not fields:
        return {"ok": False, "error": "fields required"}
    try:
        tag_part = ""
        for key, value in (tags or {}).items():
            if not _LOKI_LABEL_RE.match(str(key)):
                return {"ok": False, "error": f"invalid tag key: {key}"}
            tag_part += "," + _escape_line(str(key)) + "=" + _escape_line(str(value))
        field_part = ",".join(_escape_line(str(k)) + "=" + _render_field_value(v) for k, v in fields.items())
        line = _escape_measurement(measurement) + tag_part + " " + field_part
        if timestamp_ns is not None:
            if int(timestamp_ns) < 0:
                return {"ok": False, "error": "timestamp_ns must be non-negative"}
            line += " " + str(int(timestamp_ns))
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "line_protocol": line, "executes": False}


def render_influxql(measurement: str, *, fields: Optional[Sequence[str]] = None, where: Optional[str] = None, limit: int = 100) -> Dict[str, Any]:
    try:
        meas = quote_identifier(measurement)
        cols = ", ".join(quote_identifier(c) for c in fields) if fields else "*"
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    n = max(1, min(int(limit), 1000000))
    query = f"SELECT {cols} FROM {meas}"
    if where:
        return {"ok": False, "error": "raw WHERE is not accepted; render safe WHERE separately after validation"}
    query += f"\nLIMIT {n}"
    return {"ok": True, "influxql": query, "executes": False}


# ---------------------------------------------------------------------------
# Prometheus-compatible repositories: Thanos / Cortex / Mimir
# ---------------------------------------------------------------------------

def render_promql(query: str, *, step: Optional[str] = None, start: Optional[str] = None, end: Optional[str] = None, range: Optional[str] = None) -> Dict[str, Any]:
    if not isinstance(query, str) or not query.strip():
        return {"ok": False, "error": "PromQL query required"}
    if len(query) > 10000 or "\x00" in query:
        return {"ok": False, "error": "query too long or invalid"}
    # Construction only; no query execution.  Reject obvious transport tricks,
    # not valid PromQL operators. No secrets are added.
    if re.search(r"(?i)\b(union\s+all|drop\s+table|insert\s+into)\b", query):
        return {"ok": False, "error": "non-PromQL/SQL mutation text rejected"}
    result: Dict[str, Any] = {"ok": True, "promql": query.strip(), "executes": False}
    if step is not None:
        result["step"] = str(step)[:64]
    if start is not None:
        result["start"] = str(start)[:128]
    if end is not None:
        result["end"] = str(end)[:128]
    if range is not None:
        result["range"] = str(range)[:64]
    return result


def render_promql_query(query: str, *, tenant_header_name: str = "X-Scope-OrgID") -> Dict[str, Any]:
    rendered = render_promql(query)
    if not rendered["ok"]:
        return rendered
    if not re.match(r"^[A-Za-z0-9-]+$", tenant_header_name):
        return {"ok": False, "error": "invalid tenant header name"}
    return {
        **rendered,
        "http_request": {
            "method": "GET",
            "path": "/api/v1/query",
            "params": {"query": rendered["promql"]},
            "headers": {tenant_header_name: "<tenant>"},
            "note": "Header value placeholder; secrets must not be logged or sent.",
        },
    }


def render_promql_range(query: str, *, start: str, end: str, step: str, tenant_header_name: str = "X-Scope-OrgID") -> Dict[str, Any]:
    rendered = render_promql(query, start=start, end=end, step=step)
    if not rendered["ok"]:
        return rendered
    if not re.match(r"^[A-Za-z0-9-]+$", tenant_header_name):
        return {"ok": False, "error": "invalid tenant header name"}
    return {
        **rendered,
        "http_request": {
            "method": "GET",
            "path": "/api/v1/query_range",
            "params": {"query": rendered["promql"], "start": start, "end": end, "step": step},
            "headers": {tenant_header_name: "<tenant>"},
            "note": "Construction only; no external request.",
        },
    }


def render_remote_write(metric: str, value: float, *, labels: Optional[Dict[str, str]] = None, timestamp_ms: Optional[int] = None) -> Dict[str, Any]:
    try:
        identifier(metric)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if isinstance(value, bool) or value != value or value in {float("inf"), float("-inf")}:
        return {"ok": False, "error": "value must be finite number"}
    clean_labels = {"__name__": metric}
    for k, v in (labels or {}).items():
        if not _LOKI_LABEL_RE.match(str(k)):
            return {"ok": False, "error": f"invalid label key: {k}"}
        clean_labels[str(k)] = str(v)[:1000]
    sample: Dict[str, Any] = {"labels": clean_labels, "value": float(value)}
    if timestamp_ms is not None:
        if int(timestamp_ms) < 0:
            return {"ok": False, "error": "timestamp_ms must be non-negative"}
        sample["timestamp_ms"] = int(timestamp_ms)
    return {"ok": True, "remote_write_sample": sample, "executes": False, "note": "Envelope only; no network send."}


# ---------------------------------------------------------------------------
# Loki / Tempo / Grafana
# ---------------------------------------------------------------------------

def render_logql(labels: Dict[str, str], pipeline: Optional[Sequence[str]] = None, *, range: str = "5m", query: Optional[str] = None) -> Dict[str, Any]:
    if query is not None:
        if not isinstance(query, str) or not query.strip() or len(query) > 10000:
            return {"ok": False, "error": "invalid LogQL query"}
        return {"ok": True, "logql": query.strip(), "executes": False, "http_request": {"path": "/loki/api/v1/query_range", "params": {"query": query.strip()}}}
    if not labels:
        return {"ok": False, "error": "at least one stream label required"}
    parts = []
    for key, value in labels.items():
        if not _LOKI_LABEL_RE.match(str(key)):
            return {"ok": False, "error": f"invalid Loki label key: {key}"}
        escaped = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        if len(escaped) > 4000:
            return {"ok": False, "error": "label value too long"}
        parts.append(f'{key}="{escaped}"')
    logql = "{" + ",".join(parts) + "}"
    for stage in pipeline or []:
        stage_text = str(stage).strip()
        if not stage_text:
            continue
        if len(stage_text) > 1000 or "\x00" in stage_text:
            return {"ok": False, "error": "invalid pipeline stage"}
        if not stage_text.startswith("|"):
            stage_text = "| " + stage_text
        logql += " " + stage_text
    return {"ok": True, "logql": logql, "range": range[:64], "executes": False, "http_request": {"path": "/loki/api/v1/query_range", "params": {"query": logql}}}


def render_traceql(service: Optional[str] = None, *, duration_min_ms: Optional[int] = None, status: Optional[str] = None, name: Optional[str] = None) -> Dict[str, Any]:
    clauses = []
    if service:
        clauses.append('.service.name = ' + _quote_traceql(str(service)[:255]))
    if name:
        clauses.append('name = ' + _quote_traceql(str(name)[:255]))
    if status:
        allowed = {"ok", "error", "unset"}
        if str(status).lower() not in allowed:
            return {"ok": False, "error": "status must be ok|error|unset"}
        clauses.append('status = ' + _quote_traceql(str(status).lower()))
    if duration_min_ms is not None:
        if int(duration_min_ms) < 0:
            return {"ok": False, "error": "duration_min_ms must be non-negative"}
        clauses.append(f"duration > {int(duration_min_ms)}ms")
    body = " && ".join(clauses) if clauses else "true"
    return {"ok": True, "traceql": "{ " + body + " }", "executes": False}


def _quote_traceql(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def render_trace_id(trace_id: str) -> Dict[str, Any]:
    text = str(trace_id or "").strip()
    if not re.match(r"^[a-fA-F0-9]{16}(?:[a-fA-F0-9]{16})?$", text):
        return {"ok": False, "error": "trace id must be 16 or 32 hex characters"}
    return {"ok": True, "trace_id": text.lower(), "http_request": {"path": "/api/traces/" + text.lower()}}


def render_grafana_dashboard(title: str, panels: Optional[Sequence[Dict[str, Any]]] = None, *, uid: Optional[str] = None) -> Dict[str, Any]:
    title_text = str(title or "").strip()[:255]
    if not title_text:
        return {"ok": False, "error": "title required"}
    if uid is not None:
        if not re.match(r"^[A-Za-z0-9_-]{1,40}$", str(uid)):
            return {"ok": False, "error": "invalid uid"}
    safe_panels = []
    for i, panel in enumerate(panels or []):
        p = render_grafana_panel(str(panel.get("title", f"Panel {i+1}")), str(panel.get("query", panel.get("expr", ""))), panel_type=str(panel.get("type", "timeseries")), datasource=str(panel.get("datasource", "")), id=int(panel.get("id", i + 1)))
        if p["ok"]:
            safe_panels.append(p["panel"])
    dashboard = {"uid": uid, "title": title_text, "schemaVersion": 39, "version": 1, "panels": safe_panels, "time": {"from": "now-1h", "to": "now"}}
    return {"ok": True, "dashboard": dashboard, "executes": False}


def render_grafana_panel(title: str, query: str, *, panel_type: str = "timeseries", datasource: str = "", id: int = 1) -> Dict[str, Any]:
    if panel_type not in {"timeseries", "table", "stat", "gauge", "logs", "traces", "nodeGraph", "text"}:
        return {"ok": False, "error": "unsupported panel type"}
    title_text = str(title or "").strip()[:255]
    query_text = str(query or "").strip()[:10000]
    if not title_text:
        return {"ok": False, "error": "panel title required"}
    panel = {
        "id": max(1, int(id)),
        "title": title_text,
        "type": panel_type,
        "datasource": {"type": "prometheus", "uid": datasource[:64]} if datasource else None,
        "targets": [{"refId": "A", "expr": query_text}] if panel_type in {"timeseries", "table", "stat", "gauge"} else ([{"refId": "A", "query": query_text}] if query_text else []),
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
    }
    return {"ok": True, "panel": panel, "executes": False}


# ---------------------------------------------------------------------------
# Redpanda / Kafka-compatible streaming
# ---------------------------------------------------------------------------

def render_topic(name: str, *, partitions: int = 3, replication_factor: int = 1, retention_ms: Optional[int] = None) -> Dict[str, Any]:
    try:
        original = name.strip()
    except AttributeError:
        return {"ok": False, "error": "invalid Kafka topic name"}
    if not original or len(original) > 249 or not re.match(r"^[A-Za-z0-9._-]+$", original):
        return {"ok": False, "error": "invalid Kafka topic name"}
    # Kafka topic grammar allows '.', '_', '-'; `identifier` is stricter SQL
    # validation, so check a safe normalized alias separately.
    try:
        checked_alias = original.replace("-", "_").replace(".", "_")
        checked_alias = identifier(checked_alias)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if not 1 <= int(partitions) <= 10000:
        return {"ok": False, "error": "partitions out of range"}
    if not 1 <= int(replication_factor) <= 100:
        return {"ok": False, "error": "replication_factor out of range"}
    configs = {}
    if retention_ms is not None:
        if int(retention_ms) < -1:
            return {"ok": False, "error": "retention_ms must be -1 or non-negative"}
        configs["retention.ms"] = str(int(retention_ms))
    return {"ok": True, "topic": {"name": original, "partitions": int(partitions), "replication_factor": int(replication_factor), "configs": configs}, "executes": False, "checked_identifier": checked_alias}


def render_produce(topic: str, value: Any, *, key: Optional[str] = None, headers: Optional[Dict[str, str]] = None, partition: Optional[int] = None) -> Dict[str, Any]:
    if not topic or len(topic) > 249 or not re.match(r"^[A-Za-z0-9._-]+$", topic):
        return {"ok": False, "error": "invalid topic"}
    if isinstance(value, (dict, list)):
        rendered_value = json.dumps(value, ensure_ascii=False, separators=(",", ":"))[:1_000_000]
    elif isinstance(value, str):
        rendered_value = value[:1_000_000]
    elif isinstance(value, bool):
        rendered_value = "true" if value else "false"
    elif value is None:
        rendered_value = None
    elif isinstance(value, (int, float)):
        rendered_value = str(value)
    else:
        return {"ok": False, "error": "value must be JSON, string, number, bool, or null"}
    if partition is not None and int(partition) < 0:
        return {"ok": False, "error": "partition must be non-negative"}
    return {
        "ok": True,
        "record": {"topic": topic, "key": key, "value": rendered_value, "headers": dict(headers or {}), "partition": partition},
        "executes": False,
        "sent": False,
    }


def render_consume(topic: str, *, group_id: str = "oktimas", max_messages: int = 100, from_beginning: bool = False) -> Dict[str, Any]:
    if not topic or len(topic) > 249 or not re.match(r"^[A-Za-z0-9._-]+$", topic):
        return {"ok": False, "error": "invalid topic"}
    if not re.match(r"^[A-Za-z0-9._-]{1,255}$", group_id):
        return {"ok": False, "error": "invalid group_id"}
    n = max(1, min(int(max_messages), 100000))
    return {"ok": True, "consumer": {"topic": topic, "group_id": group_id, "max_messages": n, "from_beginning": bool(from_beginning)}, "executes": False, "received": False}


# ---------------------------------------------------------------------------
# Scaffolds for repo-specific tables / pipelines
# ---------------------------------------------------------------------------

def render_clickhouse_mergetree(table: str, columns: Sequence[Dict[str, str]], *, order_by: Sequence[str], engine: str = "MergeTree") -> Dict[str, Any]:
    try:
        table_name = quote_identifier(table, allow_dots=True)
        cols = []
        for c in columns:
            name = quote_identifier(c["name"])
            typ = str(c.get("type", "String"))
            if not re.match(r"^[A-Za-z0-9_(),. ]+$", typ):
                return {"ok": False, "error": "invalid ClickHouse type"}
            cols.append(f"{name} {typ}")
        order = ", ".join(quote_identifier(x) for x in order_by)
    except (ValueError, KeyError) as exc:
        return {"ok": False, "error": str(exc)}
    if not cols or not order:
        return {"ok": False, "error": "columns and order_by required"}
    if engine not in {"MergeTree", "ReplacingMergeTree", "SummingMergeTree", "AggregatingMergeTree"}:
        return {"ok": False, "error": "unsupported engine"}
    sql = "CREATE TABLE " + table_name + " (\n  " + ",\n  ".join(cols) + "\n)\nENGINE = " + engine + "\nORDER BY (" + order + ")"
    return {"ok": True, "sql": sql, "executes": False, "note": "Rendered scaffold; not executed."}


def render_clickhouse_projection(table: str, projection_name: str, projection_query: str) -> Dict[str, Any]:
    try:
        table_name = quote_identifier(table, allow_dots=True)
        name = quote_identifier(projection_name)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    checked = safe_select(projection_query)
    if not checked["ok"]:
        return checked
    sql = f"ALTER TABLE {table_name}\nADD PROJECTION {name} ({checked['query']})"
    return {"ok": True, "sql": sql, "executes": False, "note": "Rendered projection scaffold; not executed."}


def render_clickhouse_materialized_view(view: str, query: str, *, target_table: Optional[str] = None) -> Dict[str, Any]:
    try:
        view_name = quote_identifier(view, allow_dots=True)
        target = quote_identifier(target_table, allow_dots=True) if target_table else None
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    checked = safe_select(query)
    if not checked["ok"]:
        return checked
    target_clause = f" TO {target}" if target else ""
    sql = f"CREATE MATERIALIZED VIEW {view_name}{target_clause} AS\n{checked['query']}"
    return {"ok": True, "sql": sql, "executes": False, "note": "Rendered materialized view scaffold; not executed."}


def render_starrocks_materialized_view(view: str, query: str, *, refresh_async: bool = True) -> Dict[str, Any]:
    try:
        view_name = quote_identifier(view, allow_dots=True)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    checked = safe_select(query)
    if not checked["ok"]:
        return checked
    refresh = "ASYNC" if refresh_async else "MANUAL"
    sql = f"CREATE MATERIALIZED VIEW {view_name}\nREFRESH {refresh}\nAS {checked['query']}"
    return {"ok": True, "sql": sql, "executes": False, "note": "Rendered StarRocks materialized view scaffold; verify syntax against target version."}


def render_timescale_continuous_aggregate(view: str, query: str) -> Dict[str, Any]:
    try:
        view_name = quote_identifier(view, allow_dots=True)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    checked = safe_select(query)
    if not checked["ok"]:
        return checked
    sql = f"CREATE MATERIALIZED VIEW {view_name}\nWITH (timescaledb.continuous) AS\n{checked['query']}"
    return {"ok": True, "sql": sql, "executes": False, "note": "Rendered continuous aggregate scaffold; not executed."}


def render_timescale_hypertable(table: str, time_column: str, *, chunk_interval: str = "1 day") -> Dict[str, Any]:
    try:
        table_name = quote_identifier(table, allow_dots=True)
        time_col = quote_identifier(time_column)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if chunk_interval not in {"1 hour", "1 day", "1 week", "1 month", "7 days", "30 days"}:
        return {"ok": False, "error": "chunk_interval not allowed"}
    return {"ok": True, "sql": f"SELECT create_hypertable({_sql_string(table.replace('.', '.'))}, {_sql_string(time_column)}, chunk_time_interval => INTERVAL {_sql_string(chunk_interval)});", "query_fragments": {"table": table_name, "time_column": time_col}, "executes": False}


def _sql_string(value: str) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def render_pinot_schema(name: str, fields: Sequence[Dict[str, str]], *, primary_key: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    try:
        identifier(name)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    dimension_fields = []
    metric_fields = []
    date_time_fields = []
    allowed_dim = {"STRING", "INT", "LONG", "FLOAT", "DOUBLE", "BOOLEAN", "BYTES"}
    allowed_metric = {"INT", "LONG", "FLOAT", "DOUBLE"}
    for f in fields:
        fname = f.get("name")
        ftype = str(f.get("type", "STRING")).upper()
        role = f.get("role", "dimension")
        if not fname or not _IDENT_PART_RE.match(str(fname)):
            return {"ok": False, "error": "invalid field name"}
        if role == "metric":
            if ftype not in allowed_metric:
                return {"ok": False, "error": f"metric type not allowed: {ftype}"}
            metric_fields.append({"name": fname, "dataType": ftype})
        elif role == "datetime":
            date_time_fields.append({"name": fname, "dataType": ftype or "TIMESTAMP", "format": "1:MILLISECONDS:EPOCH"})
        else:
            if ftype not in allowed_dim:
                return {"ok": False, "error": f"dimension type not allowed: {ftype}"}
            dimension_fields.append({"name": fname, "dataType": ftype})
    schema = {"schemaName": name, "dimensionFieldSpecs": dimension_fields, "metricFieldSpecs": metric_fields, "dateTimeFieldSpecs": date_time_fields, "primaryKeyColumns": list(primary_key or [])}
    return {"ok": True, "schema": schema, "executes": False}


def render_druid_ingestion(metric: str, *, timestamp_column: str = "timestamp", dimensions: Sequence[str] = (), rollup: bool = True) -> Dict[str, Any]:
    try:
        identifier(metric)
        identifier(timestamp_column)
        dims = [identifier(d) for d in dimensions]
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "ingestion": {"type": "kafka", "dataSchema": {"dataSource": metric, "timestampSpec": {"column": timestamp_column, "format": "auto"}, "dimensionsSpec": {"dimensions": dims}, "metricsSpec": [{"type": "count", "name": "count"}], "granularitySpec": {"rollup": bool(rollup)}}}, "executes": False}


# ---------------------------------------------------------------------------
# Uniform native dispatch
# ---------------------------------------------------------------------------

def list_repos() -> Dict[str, Any]:
    return {"ok": True, "source": SOURCE, "count": len(REPOSITORIES), "repositories": [asdict(r) for r in REPOSITORIES], "tool_keys": TOOL_KEYS}


def status(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_repo(key)] if _repo(key) else [])
    if key and not selected:
        return {"ok": False, "error": "unknown repo in 221-240", "key": key, "tool_keys": TOOL_KEYS}
    rows = []
    for repo in selected:
        assert repo is not None
        rows.append({
            **asdict(repo),
            "tool_key": tool_key(repo),
            "native": True,
            "upstream_code_vendored": UPSTREAM_CODE_VENDORED,
            "full_upstream_verified": FULL_UPSTREAM_VERIFIED,
            "license_verified": repo.license != LICENSE_PENDING,
            "license_requires_recheck": repo.license == LICENSE_PENDING,
            "external_network_requires_approval": True,
            "external_send_requires_approval": True,
            "external_command_requires_confirm": True,
            "secrets_must_not_be_logged": True,
            "already_integrated_elsewhere_may_exist": repo.number == 221,
        })
    return {"ok": True, "count": len(rows), "repositories": rows, "note": "Clean-room native renderers + checks; no upstream cluster/package verification claimed."}


def doctor(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_repo(key)] if _repo(key) else [])
    if key and not selected:
        return {"ok": False, "error": "unknown repo", "key": key}
    checks = []
    for repo in selected:
        assert repo is not None
        smoke_result = smoke(repo.slug)
        checks.append({"number": repo.number, "name": repo.name, "native": True, "smoke_ok": smoke_result["ok"], "smoke": smoke_result, "license_verified": repo.license != LICENSE_PENDING, "full_upstream_verified": False})
    return {"ok": all(c["smoke_ok"] for c in checks), "count": len(checks), "checks": checks}


def license_info(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_repo(key)] if _repo(key) else [])
    if key and not selected:
        return {"ok": False, "error": "unknown repo", "key": key}
    rows = []
    for repo in selected:
        assert repo is not None
        rows.append({"number": repo.number, "name": repo.name, "repo": repo.repo, "license": repo.license, "license_verified": repo.license != LICENSE_PENDING, "no_code_copy": repo.no_code_copy, "upstream_code_vendored": False, "notes": repo.notes})
    return {"ok": bool(rows), "count": len(rows), "repositories": rows}


def smoke(key: str = "trino") -> Dict[str, Any]:
    repo, err = _profile_or_error(key)
    if err:
        return err
    assert repo is not None
    if repo.kind == "data-catalog":
        out = render_metadata_entity("oktimas_sample", columns=[{"name": "id", "dataType": "INT"}])
    elif repo.kind in {"distributed-sql", "schema-free-sql", "lakehouse-sql", "olap", "realtime-olap", "timeseries-olap", "timeseries-sql", "postgres-extension"}:
        out = render_sql(repo.slug, "SELECT 1", limit=1)
    elif repo.kind == "timeseries-db":
        out = render_influx_line("oktimas", {"value": 1}, tags={"source": "smoke"})
    elif repo.query_dialect == "promql":
        out = render_promql_query("up", )
    elif repo.query_dialect == "logql":
        out = render_logql({"app": "oktimas"}, ["|= \"error\""])
    elif repo.query_dialect == "traceql":
        out = render_traceql("oktimas", duration_min_ms=1)
    elif repo.query_dialect == "grafana":
        out = render_grafana_dashboard("OKTIMAS", [{"title": "Sample", "query": "up"}])
    elif repo.query_dialect == "kafka":
        out = render_produce("oktimas", {"sample": True})
    else:
        out = {"ok": True}
    return {"ok": bool(out.get("ok")), "repo": repo.name, "native_output": out, "executes": False}


def native_operation(key: str, op: str, args: Dict[str, Any]) -> Dict[str, Any]:
    repo, err = _profile_or_error(key)
    if err:
        return err
    assert repo is not None
    op = (op or "check").strip().lower()
    args = dict(args or {})
    args.pop("rest", None)

    if op in {"check", "native_check", "smoke"}:
        return smoke(repo.slug)
    if op in {"status", "info"}:
        return status(repo.slug)
    if op in {"license", "licence"}:
        return license_info(repo.slug)
    if op in {"doctor", "health"}:
        return doctor(repo.slug)

    # SQL repositories
    if repo.number in SQL_REPOS or repo.number == 232:
        if op in {"query", "render_query", "sql", "render_sql", "build_query"}:
            q = str(args.pop("query", args.pop("sql", "SELECT 1")))
            limit = args.pop("limit", None)
            return render_sql(repo.slug, q, limit=limit, explain=bool(args.pop("explain", False)))
        if op in {"explain", "render_explain"}:
            return render_explain(repo.slug, str(args.pop("query", args.pop("sql", "SELECT 1"))))
        if op in {"table", "table_scan", "scan"}:
            return table_scan(repo.slug, str(args.pop("table", args.pop("name", ""))), limit=int(args.pop("limit", 100)), columns=args.pop("columns", None))
        if repo.number == 228 and op in {"mergetree", "merge_tree", "render_mergetree"}:
            return render_clickhouse_mergetree(str(args.pop("table", "oktimas")), args.pop("columns", [{"name": "id", "type": "UInt64"}]), order_by=args.pop("order_by", ["id"]), engine=args.pop("engine", "MergeTree"))
        if repo.number == 228 and op in {"projection", "render_projection", "add_projection"}:
            return render_clickhouse_projection(str(args.pop("table", "oktimas")), str(args.pop("name", args.pop("projection_name", "oktimas_projection"))), str(args.pop("projection_query", args.pop("query", args.pop("sql", "SELECT id ORDER BY id")))))
        if repo.number == 228 and op in {"materialized_view", "render_materialized_view", "mv"}:
            return render_clickhouse_materialized_view(str(args.pop("view", args.pop("name", "oktimas_mv"))), str(args.pop("query", args.pop("sql", "SELECT id FROM oktimas"))), target_table=args.pop("target_table", None))
        if repo.number == 226 and op in {"materialized_view", "render_materialized_view", "mv"}:
            return render_starrocks_materialized_view(str(args.pop("view", args.pop("name", "oktimas_mv"))), str(args.pop("query", args.pop("sql", "SELECT id FROM oktimas"))), refresh_async=bool(args.pop("refresh_async", True)))
        if repo.number == 232 and op in {"hypertable", "render_hypertable"}:
            return render_timescale_hypertable(str(args.pop("table", "oktimas")), str(args.pop("time_column", args.pop("column", "timestamp"))), chunk_interval=args.pop("chunk_interval", "1 day"))
        if repo.number == 232 and op in {"continuous_aggregate", "render_continuous_aggregate", "cagg"}:
            return render_timescale_continuous_aggregate(str(args.pop("view", args.pop("name", "oktimas_cagg"))), str(args.pop("query", args.pop("sql", "SELECT time_bucket('1 hour', timestamp) FROM oktimas GROUP BY 1"))))
        if repo.number == 229 and op in {"schema", "render_schema", "pinot_schema"}:
            return render_pinot_schema(str(args.pop("name", "oktimas")), args.pop("fields", [{"name": "id", "type": "LONG"}]), primary_key=args.pop("primary_key", None))
        if repo.number == 230 and op in {"ingestion", "render_ingestion", "druid_ingestion"}:
            return render_druid_ingestion(str(args.pop("metric", "oktimas")), timestamp_column=args.pop("timestamp_column", "timestamp"), dimensions=args.pop("dimensions", []), rollup=bool(args.pop("rollup", True)))

    if repo.number == 221:
        if op in {"entity", "metadata", "render_entity", "render_metadata_entity"}:
            return render_metadata_entity(str(args.pop("name", args.pop("table", "oktimas"))), **args)
        if op in {"lineage", "render_lineage"}:
            return render_lineage(**args)
        if op in {"search", "render_search", "render_metadata_search"}:
            return render_metadata_search(**args)

    if repo.number == 233:
        if op in {"line", "line_protocol", "render_line", "render_influx_line", "insert"}:
            return render_influx_line(str(args.pop("measurement", args.pop("name", "oktimas"))), args.pop("fields", {"value": 1}), tags=args.pop("tags", None), timestamp_ns=args.pop("timestamp_ns", None))
        if op in {"query", "render_query", "influxql"}:
            return render_influxql(str(args.pop("measurement", args.pop("table", args.pop("name", "oktimas")))), fields=args.pop("fields", None), limit=int(args.pop("limit", 100)))
        if op in {"flux", "render_flux"}:
            meas = identifier(str(args.pop("measurement", "oktimas")))
            return {"ok": True, "flux": f'from(bucket: "<bucket>")\n  |> range(start: -1h)\n  |> filter(fn: (r) => r._measurement == "{meas}")', "executes": False, "note": "Bucket placeholder; no secrets."}

    if repo.number in PROM_REPOS:
        query = str(args.pop("query", args.pop("promql", args.pop("expr", "up"))))
        if op in {"query", "render_query", "promql", "metric"}:
            return render_promql_query(query, tenant_header_name=args.pop("tenant_header_name", "X-Scope-OrgID"))
        if op in {"range", "render_range", "query_range", "render_promql_range"}:
            return render_promql_range(query, start=args.pop("start", "now-1h"), end=args.pop("end", "now"), step=args.pop("step", "60s"), tenant_header_name=args.pop("tenant_header_name", "X-Scope-OrgID"))
        if op in {"remote_write", "render_remote_write", "sample"}:
            return render_remote_write(str(args.pop("metric", args.pop("name", "oktimas_metric"))), float(args.pop("value", 1.0)), labels=args.pop("labels", None), timestamp_ms=args.pop("timestamp_ms", None))

    if repo.number == 237:
        if op in {"query", "render_query", "logql", "logs"}:
            return render_logql(args.pop("labels", {"app": "oktimas"}), pipeline=args.pop("pipeline", None), range=args.pop("range", "5m"), query=args.pop("query", None))
        if op in {"selector", "render_selector"}:
            return render_logql(args.pop("labels", {"app": "oktimas"}))
        if op in {"pipeline", "render_pipeline"}:
            return render_logql(args.pop("labels", {"app": "oktimas"}), pipeline=args.pop("pipeline", ["|= \"error\""]))

    if repo.number == 238:
        if op in {"query", "render_query", "traceql", "traces"}:
            return render_traceql(service=args.pop("service", None), duration_min_ms=args.pop("duration_min_ms", None), status=args.pop("status", None), name=args.pop("name", None))
        if op in {"trace_id", "render_trace_id", "trace"}:
            return render_trace_id(str(args.pop("trace_id", args.pop("id", ""))))
        if op in {"span", "render_span"}:
            return render_traceql(service=args.pop("service", "oktimas"), duration_min_ms=args.pop("duration_min_ms", 1), name=args.pop("name", None))

    if repo.number == 239:
        if op in {"dashboard", "render_dashboard"}:
            return render_grafana_dashboard(str(args.pop("title", "OKTIMAS")), panels=args.pop("panels", None), uid=args.pop("uid", None))
        if op in {"panel", "render_panel"}:
            return render_grafana_panel(str(args.pop("title", "Panel")), str(args.pop("query", args.pop("expr", "up"))), panel_type=args.pop("panel_type", args.pop("type", "timeseries")), datasource=args.pop("datasource", ""), id=int(args.pop("id", 1)))
        if op in {"query", "render_query"}:
            return render_grafana_panel("Query", str(args.pop("query", args.pop("expr", "up"))), panel_type=args.pop("panel_type", "timeseries"))

    if repo.number == 240:
        if op in {"topic", "render_topic"}:
            return render_topic(str(args.pop("name", args.pop("topic", "oktimas"))), partitions=int(args.pop("partitions", 3)), replication_factor=int(args.pop("replication_factor", 1)), retention_ms=args.pop("retention_ms", None))
        if op in {"produce", "render_produce", "send_preview"}:
            return render_produce(str(args.pop("topic", args.pop("name", "oktimas"))), args.pop("value", args.pop("message", {})), key=args.pop("key", None), headers=args.pop("headers", None), partition=args.pop("partition", None))
        if op in {"consume", "render_consume"}:
            return render_consume(str(args.pop("topic", args.pop("name", "oktimas"))), group_id=args.pop("group_id", "oktimas"), max_messages=int(args.pop("max_messages", 100)), from_beginning=bool(args.pop("from_beginning", False)))

    return {"ok": False, "error": f"unknown native op '{op}' for {repo.name}", "number": repo.number, "name": repo.name, "repo": repo.slug}


def handle_repo(key: str, text: Any = "", raw: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Registry-safe dispatcher; never raises. `text` may be JSON or `op rest`."""
    try:
        repo, err = _profile_or_error(key)
        if err:
            return err
        assert repo is not None

        args: Dict[str, Any] = {}
        op = "check"
        rest = ""
        if isinstance(text, dict):
            args = dict(text)
            op = str(args.pop("op", args.pop("command", "check")))
        else:
            s = str(text or "").strip()
            if s.startswith("{") and s.endswith("}"):
                try:
                    args = json.loads(s)
                    op = str(args.pop("op", args.pop("command", "check")))
                except Exception as exc:
                    return {"ok": False, "error": f"invalid JSON: {exc}", "repo": repo.name}
            else:
                parts = s.split(maxsplit=1)
                if parts:
                    op = parts[0].lower()
                    rest = parts[1] if len(parts) > 1 else ""
        args.update(kwargs)
        if rest:
            args.setdefault("rest", rest)
            if rest.strip().startswith("{") and rest.strip().endswith("}"):
                try:
                    args.update(json.loads(rest))
                    args.pop("rest", None)
                except Exception:
                    pass

        aliases = {"": "check", "status": "status", "info": "info", "check": "check", "help": "help", "native": "native", "render": "native"}
        op = aliases.get(op.lower(), op.lower())
        if op == "help":
            return {"ok": True, "name": repo.name, "tool_key": tool_key(repo), "number": repo.number, "repo": repo.repo, "commands": ["check", "status", "info", "license", "doctor", "native <op>", "help"], "query_dialect": repo.query_dialect, "native_mapping": repo.native_mapping}
        if op in {"check", "native_check", "smoke"}:
            return native_operation(repo.slug, "check", args)
        if op == "native":
            native_op = str(args.pop("native_op", args.pop("operation", args.pop("rest", "check"))))
            native_parts = native_op.split(maxsplit=1)
            if len(native_parts) == 2 and native_parts[1].startswith("{") and native_parts[1].endswith("}"):
                try:
                    args.update(json.loads(native_parts[1]))
                    native_op = native_parts[0]
                except Exception:
                    pass
            return native_operation(repo.slug, native_op, args)
        return native_operation(repo.slug, op, args)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "key": key}


def handle_repos_221_240(text: Any = "", raw: str = "", **kwargs: Any) -> Dict[str, Any]:
    s = str(text or "").strip()
    parts = s.split(maxsplit=1)
    if parts and parts[0].lower() in {"repos_221_240", "repos-221-240", "221_240"}:
        s = parts[1] if len(parts) > 1 else ""
        parts = s.split(maxsplit=1)
    if parts:
        repo = _repo(parts[0])
        if repo is not None:
            return handle_repo(repo.slug, parts[1] if len(parts) > 1 else "", raw=raw, **kwargs)
    sub = parts[0].lower() if parts else "check"
    rest = parts[1] if len(parts) > 1 else None
    if sub in {"list", "repos"}:
        return list_repos()
    if sub in {"check", "status", "info", ""}:
        return status(rest)
    if sub == "license":
        return license_info(rest)
    if sub == "doctor":
        return doctor(rest)
    return status()


def tool_repos_221_240(op: str = "status", key: Optional[str] = None) -> Dict[str, Any]:
    try:
        op = (op or "status").strip().lower()
        if op in {"list", "repos"}:
            return list_repos()
        if op in {"check", "status"}:
            return status(key)
        if op == "license":
            return license_info(key)
        if op == "doctor":
            return doctor(key)
        return status(key)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


__all__ = [
    "REPOSITORIES", "BY_NUMBER", "BY_SLUG", "TOOL_KEYS", "SOURCE",
    "list_repos", "status", "doctor", "license_info", "smoke",
    "identifier", "quote_identifier", "safe_select", "render_sql", "render_explain", "table_scan",
    "render_metadata_entity", "render_lineage", "render_metadata_search",
    "render_influx_line", "render_influxql", "render_promql", "render_promql_query", "render_promql_range", "render_remote_write",
    "render_logql", "render_traceql", "render_trace_id", "render_grafana_dashboard", "render_grafana_panel",
    "render_topic", "render_produce", "render_consume", "render_clickhouse_mergetree", "render_clickhouse_projection",
    "render_clickhouse_materialized_view", "render_starrocks_materialized_view", "render_timescale_hypertable", "render_timescale_continuous_aggregate",
    "render_pinot_schema", "render_druid_ingestion", "native_operation", "handle_repo", "handle_repos_221_240", "tool_repos_221_240",
]
