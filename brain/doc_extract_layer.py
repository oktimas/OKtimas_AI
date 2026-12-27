# -*- coding: utf-8 -*-
r"""Document Extract Layer — native stdlib port of 4 document repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/doc_extract/``):
  * microsoft/markitdown      — MIT
  * pymupdf/PyMuPDF           — AGPL-3.0 (COPYING verbatim)
  * jsvine/pdfplumber         — MIT
  * python-openxml/python-docx — MIT

Reconstruction 2026-11-30, repos #63/#65/#67/#68 of Hassan's 87-repo list.
Ported patterns (pure text/structure, no binary parsers, no network):
  * markitdown — HTML → Markdown (headings, links, lists, bold/italic, tables).
  * PyMuPDF    — page/text-block model: page count, per-page extract, search.
  * pdfplumber — table extraction from pipe/CSV-like text rows.
  * python-docx — paragraph/table/heading model from a JSON document spec.

Caller supplies text or JSON, never a file path or URL. Never raises.
"""
from __future__ import annotations

import hashlib
import html as _html
import json
import os
import re
import tempfile
import time
from typing import Any

_VERSION = "1.0.0"
_UPSTREAMS = (
    "microsoft/markitdown", "pymupdf/PyMuPDF", "jsvine/pdfplumber",
    "python-openxml/python-docx",
)
_LICENSE = "mixed (MIT + AGPL-3.0)"

_BASE = os.environ.get(
    "OKTIMAS_DOC_EXTRACT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "doc_extract_audit.jsonl")
_EXPORT = os.path.join(_BASE, "doc_extract_export.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Za-z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_TAG_RE = re.compile(r"<[^>]+>")
_HREF_RE = re.compile(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
_HEAD_RE = re.compile(r"<h([1-6])[^>]*>(.*?)</h\1>", re.I | re.S)
_LI_RE = re.compile(r"<li[^>]*>(.*?)</li>", re.I | re.S)
_TABLE_RE = re.compile(r"<table[^>]*>(.*?)</table>", re.I | re.S)
_TR_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.I | re.S)
_CELL_RE = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.I | re.S)


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 200000) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s and len(s) < 512:
        raise ValueError("path-like input rejected")
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _append(path: str, row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    _append(_AUDIT, dict(body, hash=hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _clean_inline(fragment: str) -> str:
    s = fragment
    for tag, opening, closing in (
        ("strong", "**", "**"), ("b", "**", "**"),
        ("em", "*", "*"), ("i", "*", "*"), ("code", "`", "`"),
    ):
        s = re.sub(rf"<{tag}[^>]*>(.*?)</{tag}>",
                   lambda m, o=opening, c=closing: o + m.group(1) + c,
                   s, flags=re.I | re.S)
    s = _TAG_RE.sub("", s)
    s = _html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def html_to_markdown(source: str, max_chars: int = 100000) -> str:
    """markitdown-style HTML → Markdown for the supported inline subset."""
    s = _text(source, 200000)
    out: list[str] = []
    # Tables first (their cells must not be stripped by the generic pass).
    table_spans = []
    for m in _TABLE_RE.finditer(s):
        rows = []
        for tr in _TR_RE.findall(m.group(1)):
            cells = [_clean_inline(c) for c in _CELL_RE.findall(tr)]
            if cells:
                rows.append(cells)
        if rows:
            width = max(len(r) for r in rows)
            lines = ["| " + " | ".join(cells + [""] * (width - len(cells))) + " |"
                     for cells in rows]
            lines.insert(1, "|" + "|".join(["---"] * width) + "|")
            out.append("\n".join(lines))
        table_spans.append(m.span())
    s = _mask_spans(s, table_spans)
    # Headings.
    head_spans = []
    for m in _HEAD_RE.finditer(s):
        level = int(m.group(1))
        out.append("#" * min(6, level) + " " + _clean_inline(m.group(2)))
        head_spans.append(m.span())
    s = _mask_spans(s, head_spans)
    # Links.
    def _link(m: re.Match) -> str:
        label = _clean_inline(m.group(2))
        target = m.group(1)
        return f"[{label}]({target})" if label else f"({target})"
    s = _HREF_RE.sub(_link, s)
    # Lists.
    list_spans = []
    for m in _LI_RE.finditer(s):
        out.append("- " + _clean_inline(m.group(1)))
        list_spans.append(m.span())
    s = _mask_spans(s, list_spans)
    # Remaining block tags → paragraph breaks.
    s = re.sub(r"</(p|div|section|article|br)[^>]*>", "\n\n", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    tail = _clean_inline(s)
    if tail:
        out.append(tail)
    result = "\n\n".join(x for x in out if x.strip())
    if len(result) > max_chars:
        raise ValueError(f"markdown too long (max {max_chars})")
    return result


def _mask_spans(s: str, spans: list[tuple[int, int]]) -> str:
    if not spans:
        return s
    chars = list(s)
    for start, end in spans:
        for i in range(start, end):
            if i < len(chars) and chars[i] != "\n":
                chars[i] = " "
    return "".join(chars)


def pdf_info(model: Any) -> dict[str, Any]:
    """PyMuPDF-style document info from a JSON page model."""
    pages = _pages(model)
    chars = sum(len(p.get("text", "")) for p in pages)
    return {"pages": len(pages), "chars": chars,
            "metadata": _metadata(model)}


def _pages(model: Any) -> list[dict[str, Any]]:
    if isinstance(model, str):
        model = json.loads(_text(model, 200000))
    if isinstance(model, dict):
        pages = model.get("pages", [])
    elif isinstance(model, list):
        pages = model
    else:
        raise ValueError("model must be JSON string, dict or list")
    if not isinstance(pages, list) or len(pages) > 5000:
        raise ValueError("pages must be a list of at most 5000 entries")
    out = []
    for i, page in enumerate(pages):
        if not isinstance(page, dict):
            raise ValueError("page must be a dict")
        text = _text(page.get("text", ""), 100000)
        blocks = page.get("blocks", [])
        if not isinstance(blocks, list) or len(blocks) > 1000:
            raise ValueError("blocks must be a list of at most 1000 entries")
        clean_blocks = []
        for block in blocks:
            if not isinstance(block, dict):
                raise ValueError("block must be a dict")
            clean_blocks.append({
                "text": _text(block.get("text", ""), 20000),
                "x": round(float(block.get("x", 0)), 2),
                "y": round(float(block.get("y", 0)), 2),
                "w": round(float(block.get("w", 0)), 2),
                "h": round(float(block.get("h", 0)), 2),
            })
        out.append({"index": i, "text": text, "blocks": clean_blocks})
    return out


def _metadata(model: Any) -> dict[str, str]:
    if isinstance(model, str):
        model = json.loads(model)
    raw = model.get("metadata", {}) if isinstance(model, dict) else {}
    if not isinstance(raw, dict):
        return {}
    return {str(k): _redact(v)[:120] for k, v in list(raw.items())[:20]}


def pdf_extract(model: Any, page: int = -1, blocks: bool = False) -> dict[str, Any]:
    pages = _pages(model)
    if not pages:
        raise ValueError("no pages")
    if page < 0:
        text = "\n\n".join(p["text"] for p in pages)
        return {"pages": len(pages), "text": text}
    if page >= len(pages):
        raise ValueError("page out of range")
    p = pages[page]
    return {"page": page, "text": p["text"], "blocks": p["blocks"] if blocks else []}


def pdf_search(model: Any, query: str, case_sensitive: bool = False,
               limit: int = 50) -> dict[str, Any]:
    pages = _pages(model)
    q = _text(query, 200)
    if not q.strip():
        raise ValueError("query must not be empty")
    needle = q if case_sensitive else q.lower()
    hits = []
    for p in pages:
        text = p["text"] if case_sensitive else p["text"].lower()
        start = 0
        while len(hits) < limit:
            pos = text.find(needle, start)
            if pos < 0:
                break
            hits.append({"page": p["index"], "offset": pos,
                         "snippet": _redact(p["text"][max(0, pos - 40):pos + len(q) + 40])})
            start = pos + max(1, len(needle))
    return {"query": q, "count": len(hits), "hits": hits}


def table_extract(source: str, delimiter: str = "|",
                  header: bool = True) -> dict[str, Any]:
    """pdfplumber-style table extraction from pipe/CSV-like text rows."""
    s = _text(source, 200000)
    delim = _text(delimiter, 4)
    rows = []
    for line in s.splitlines():
        line = line.strip()
        if not line or set(line) <= set("-|: "):
            continue
        cells = [c.strip() for c in line.split(delim)]
        cells = [c for c in cells if c != ""]
        if len(cells) >= 2:
            rows.append(cells)
    if not rows:
        raise ValueError("no table rows found")
    width = max(len(r) for r in rows)
    head = rows[0] if header and len(rows) > 1 else [f"c{i}" for i in range(width)]
    body = rows[1:] if header and len(rows) > 1 else rows
    records = []
    for row in body:
        records.append({head[i] if i < len(head) else f"c{i}": row[i]
                        for i in range(len(row))})
    return {"columns": head, "rows": records, "count": len(records)}


def docx_parse(spec: Any) -> dict[str, Any]:
    """python-docx-style parse of a JSON document spec (paragraphs/tables)."""
    if isinstance(spec, str):
        spec = json.loads(_text(spec, 200000))
    if not isinstance(spec, dict):
        raise ValueError("spec must be a JSON object")
    blocks = spec.get("blocks", [])
    if not isinstance(blocks, list) or len(blocks) > 5000:
        raise ValueError("blocks must be a list of at most 5000 entries")
    paragraphs = []
    tables = []
    for i, block in enumerate(blocks):
        if not isinstance(block, dict):
            raise ValueError("block must be a dict")
        kind = str(block.get("type", "paragraph")).lower()
        if kind == "paragraph":
            paragraphs.append({
                "index": i,
                "style": _text(block.get("style", "Normal"), 64),
                "text": _text(block.get("text", ""), 20000),
            })
        elif kind == "table":
            rows = block.get("rows", [])
            if not isinstance(rows, list) or len(rows) > 1000:
                raise ValueError("table rows out of range")
            clean_rows = []
            for row in rows:
                if not isinstance(row, list):
                    raise ValueError("table row must be a list")
                clean_rows.append([_text(c, 2000) for c in row[:64]])
            tables.append({"index": i, "rows": clean_rows})
        else:
            raise ValueError("unknown block type: " + kind)
    return {"paragraphs": paragraphs, "tables": tables,
            "text": "\n\n".join(p["text"] for p in paragraphs)}


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return {"ok": True, "op": "events", "events": rows[-limit:],
            "count": min(len(rows), limit)}


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstreams=list(_UPSTREAMS),
               license=_LICENSE, export_file=_EXPORT)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    for path in (_AUDIT, _EXPORT):
        try:
            os.unlink(path)
        except OSError:
            pass
    _audit("clean", "logs reset")
    return _ok("clean", cleaned=True)


def tool_doc_extract(op: str = "check", source: str = "", model: Any = None,
                     spec: Any = None, query: str = "", page: int = -1,
                     blocks: bool = False, delimiter: str = "|",
                     header: bool = True, case_sensitive: bool = False,
                     name: str = "", limit: int = 50,
                     confirm: str = "") -> dict[str, Any]:
    """Document Extract dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE)
        if op in ("html_to_md", "html_to_markdown", "to_markdown"):
            out = html_to_markdown(source)
            _audit("html_to_md", f"chars={len(source)} out={len(out)}")
            return _ok("html_to_md", markdown=out, chars=len(out))
        if op in ("pdf_info", "doc_info"):
            return _ok("pdf_info", **pdf_info(model if model is not None else source))
        if op in ("pdf_extract", "extract_page"):
            return _ok("pdf_extract", **pdf_extract(
                model if model is not None else source, page, blocks))
        if op == "pdf_search":
            return _ok("pdf_search", **pdf_search(
                model if model is not None else source, query,
                case_sensitive, limit))
        if op in ("table_extract", "table"):
            return _ok("table_extract", **table_extract(source, delimiter, header))
        if op in ("docx_parse", "doc_parse"):
            return _ok("docx_parse", **docx_parse(
                spec if spec is not None else (model if model is not None else source)))
        if op == "export":
            result = html_to_markdown(source)
            token = hashlib.sha256(result.encode("utf-8")).hexdigest()[:16]
            _append(_EXPORT, {"ts": _stamp(), "name": _text(name, 64),
                              "token": token, "chars": len(result)})
            _audit("export", token)
            return _ok("export", token=token, chars=len(result))
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_doc_extract_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "source", "query", "page", "delimiter", "name", "limit")}
    for key in ("page", "limit"):
        if key in kwargs:
            try:
                kwargs[key] = int(kwargs[key])
            except ValueError:
                return _redact(f"invalid integer for {key}")
    for key in ("blocks", "header", "case_sensitive"):
        if key in kv:
            kwargs[key] = kv[key].lower() in ("1", "true", "yes", "on")
    if op in ("html_to_md", "html_to_markdown", "to_markdown", "export",
              "table_extract", "table") and "source" not in kwargs:
        kwargs["source"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_doc_extract(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_doc_extract", "handle_doc_extract_command", "html_to_markdown",
    "pdf_info", "pdf_extract", "pdf_search", "table_extract", "docx_parse",
    "events", "stats", "clean", "VERSION",
]

VERSION = _VERSION
