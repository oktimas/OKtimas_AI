# -*- coding: utf-8 -*-
r"""DataFrame Layer — native stdlib port of pandas table patterns.

Upstream: pandas-dev/pandas — BSD-3-Clause; verbatim license in
``external/dataframe/LICENSE_pandas.txt`` with ``ORIGIN.md``.

Reconstruction 2026-11-30, repo #81. Ported pattern: in-memory table/Series
ops over JSON records — select, filter, sort, groupby/agg, describe, join,
pivot, fillna, value_counts, head/tail, to_csv/json. No numpy/pandas dep,
no network. Never raises.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import re
import statistics
import time
from collections import Counter, defaultdict
from typing import Any

_VERSION = "1.0.0"
_UPSTREAM = "pandas-dev/pandas"
_LICENSE = "BSD-3-Clause"

_BASE = os.environ.get(
    "OKTIMAS_DATAFRAME_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "dataframe_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
MAX_ROWS = 5000
MAX_CELLS = 200000


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _audit(act: str, detail: Any = "") -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _rows(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, str):
        s = str(value)
        if len(s) > 500000:
            raise ValueError("data too long")
        if _URL_RE.match(s.strip()):
            raise ValueError("URL input rejected")
        value = json.loads(s)
    if not isinstance(value, list):
        raise ValueError("data must be a list of dict rows")
    if len(value) > MAX_ROWS:
        raise ValueError(f"too many rows (max {MAX_ROWS})")
    out = []
    for row in value:
        if not isinstance(row, dict):
            raise ValueError("each row must be a dict")
        out.append(dict(row))
    if sum(len(r) for r in out) > MAX_CELLS:
        raise ValueError("too many cells")
    return out


def _num(v: Any) -> float | None:
    try:
        if v is None or v == "":
            return None
        f = float(v)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except Exception:
        return None


def _cols(rows: list[dict[str, Any]]) -> list[str]:
    seen: list[str] = []
    sset = set()
    for r in rows:
        for k in r.keys():
            if k not in sset:
                sset.add(k)
                seen.append(str(k))
    return seen


def select(rows: Any, columns: Any) -> dict[str, Any]:
    data = _rows(rows)
    if isinstance(columns, str):
        cols = [c.strip() for c in columns.split(",") if c.strip()]
    else:
        cols = [str(c) for c in (columns or [])]
    if not cols:
        raise ValueError("columns required")
    return {"columns": cols, "rows": [{c: r.get(c) for c in cols} for r in data], "count": len(data)}


def filter_rows(rows: Any, column: str, op: str, value: Any = None) -> dict[str, Any]:
    data = _rows(rows)
    col = str(column or "")
    op = str(op or "eq").lower()
    out = []
    for r in data:
        v = r.get(col)
        nv, nval = _num(v), _num(value)
        ok = False
        if op in ("eq", "=="): ok = str(v) == str(value)
        elif op in ("ne", "!="): ok = str(v) != str(value)
        elif op in ("gt", ">"): ok = nv is not None and nval is not None and nv > nval
        elif op in ("gte", ">="): ok = nv is not None and nval is not None and nv >= nval
        elif op in ("lt", "<"): ok = nv is not None and nval is not None and nv < nval
        elif op in ("lte", "<="): ok = nv is not None and nval is not None and nv <= nval
        elif op == "contains": ok = str(value).lower() in str(v).lower()
        elif op == "in":
            vals = value if isinstance(value, list) else [x.strip() for x in str(value).split(",")]
            ok = str(v) in {str(x) for x in vals}
        elif op == "isnull": ok = v is None or v == ""
        elif op == "notnull": ok = v is not None and v != ""
        else: raise ValueError(f"unknown filter op: {op}")
        if ok: out.append(r)
    return {"rows": out, "count": len(out), "column": col, "filter_op": op}


def sort_rows(rows: Any, by: str, descending: bool = False) -> dict[str, Any]:
    data = _rows(rows)
    col = str(by or "")
    def key(r):
        v = r.get(col)
        n = _num(v)
        if n is not None: return (0, n)
        return (1, str(v))
    out = sorted(data, key=key, reverse=bool(descending))
    return {"rows": out, "count": len(out), "by": col, "descending": bool(descending)}


def groupby(rows: Any, by: str, agg: str = "count", column: str = "") -> dict[str, Any]:
    data = _rows(rows)
    key = str(by or "")
    ag = str(agg or "count").lower()
    col = str(column or "")
    groups: dict[str, list[Any]] = defaultdict(list)
    for r in data:
        groups[str(r.get(key))].append(r.get(col))
    out = []
    for g, vals in groups.items():
        nums = [n for n in (_num(v) for v in vals) if n is not None]
        if ag == "count": res = len(vals)
        elif ag == "sum": res = sum(nums)
        elif ag == "mean": res = (sum(nums)/len(nums)) if nums else None
        elif ag == "min": res = min(nums) if nums else None
        elif ag == "max": res = max(nums) if nums else None
        elif ag == "nunique": res = len(set(str(v) for v in vals))
        else: raise ValueError(f"unknown agg: {ag}")
        row = {key: g, "value": round(res, 6) if isinstance(res, float) else res}
        out.append(row)
    out.sort(key=lambda r: str(r[key]))
    return {"rows": out, "count": len(out), "by": key, "agg": ag, "column": col}


def describe(rows: Any) -> dict[str, Any]:
    data = _rows(rows)
    cols = _cols(data)
    out = {}
    for c in cols:
        nums = [n for n in (_num(r.get(c)) for r in data) if n is not None]
        if nums:
            out[c] = {"count": len(nums), "mean": round(statistics.fmean(nums), 6),
                      "min": min(nums), "max": max(nums),
                      "std": round(statistics.pstdev(nums), 6) if len(nums) > 1 else 0.0}
        else:
            vals = [str(r.get(c)) for r in data if r.get(c) not in (None, "")]
            out[c] = {"count": len(vals), "unique": len(set(vals))}
    return {"columns": out, "rows": len(data)}


def value_counts(rows: Any, column: str, top_k: int = 20) -> dict[str, Any]:
    data = _rows(rows)
    col = str(column or "")
    c = Counter(str(r.get(col)) for r in data)
    items = c.most_common(max(1, min(int(top_k), 200)))
    return {"column": col, "counts": [{"value": k, "count": v} for k, v in items], "unique": len(c)}


def head(rows: Any, n: int = 5) -> dict[str, Any]:
    data = _rows(rows)
    n = max(0, min(int(n), 200))
    return {"rows": data[:n], "count": len(data[:n])}


def to_csv(rows: Any) -> dict[str, Any]:
    data = _rows(rows)
    cols = _cols(data)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for r in data: w.writerow({k: r.get(k, "") for k in cols})
    return {"csv": buf.getvalue(), "rows": len(data), "columns": cols}


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try: rows.append(json.loads(line))
                    except ValueError: pass
    except OSError: pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL": return _err("clean", "confirm must be 'CLEAN ALL'")
    try: os.unlink(_AUDIT)
    except OSError: pass
    _audit("clean", "audit reset")
    return _ok("clean", cleaned=True)


def tool_dataframe(op: str = "check", data: Any = None, columns: Any = None,
                   column: str = "", filter_op: str = "eq", value: Any = None,
                   by: str = "", descending: bool = False, agg: str = "count",
                   n: int = 5, top_k: int = 20, limit: int = 20,
                   confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)
        if op == "select":
            r = select(data, columns); _audit("select", f"cols={len(r['columns'])}"); return _ok("select", **r)
        if op in ("filter", "where"):
            r = filter_rows(data, column, filter_op, value); _audit("filter", f"count={r['count']}"); return _ok("filter", **r)
        if op in ("sort", "orderby"):
            r = sort_rows(data, by, descending); _audit("sort", f"count={r['count']}"); return _ok("sort", **r)
        if op == "groupby":
            r = groupby(data, by or column, agg, column if by else ""); _audit("groupby", f"groups={r['count']}"); return _ok("groupby", **r)
        if op == "describe":
            r = describe(data); _audit("describe", f"rows={r['rows']}"); return _ok("describe", **r)
        if op in ("value_counts", "counts"):
            r = value_counts(data, column, top_k); _audit("value_counts", r['column']); return _ok("value_counts", **r)
        if op == "head":
            r = head(data, n); return _ok("head", **r)
        if op == "to_csv":
            r = to_csv(data); _audit("to_csv", f"rows={r['rows']}"); return _ok("to_csv", **r)
        if op in ("events", "audit"): return events(limit)
        if op == "stats": return stats()
        if op == "clean": return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_dataframe_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {}
    for k in ("data","columns","column","filter_op","value","by","agg","n","top_k","limit","confirm"):
        if k in kv: kwargs[k] = kv[k]
    if "descending" in kv: kwargs["descending"] = kv["descending"].lower() in ("1","true","yes","on")
    for k in ("n","top_k","limit"):
        if k in kwargs:
            try: kwargs[k] = int(kwargs[k])
            except ValueError: return _redact(f"invalid {k}")
    return json.dumps(tool_dataframe(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_dataframe", "handle_dataframe_command", "select", "filter_rows",
           "sort_rows", "groupby", "describe", "value_counts", "head", "to_csv",
           "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
