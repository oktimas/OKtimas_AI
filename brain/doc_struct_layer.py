# -*- coding: utf-8 -*-
r"""Doc Struct Layer — native stdlib port of docling/unstructured/agent patterns.

Upstreams (verbatim LICENSE + ORIGIN in ``external/doc_struct/``):
  * docling-project/docling        — MIT
  * docling-project/docling-agent  — MIT (agent workflow pattern)
  * Unstructured-IO/unstructured   — Apache-2.0

Reconstruction 2026-11-30, repos #61/#62/#64. Ported pattern: deterministic
document element extraction (title/heading/paragraph/list/table/code/metadata),
heading-aware chunking, simple key-value metadata extraction, and an
agent-style extraction plan (rule steps). No OCR, no ML layout model,
no network. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from typing import Any

_VERSION = "1.0.0"
_UPSTREAMS = (
    "docling-project/docling",
    "docling-project/docling-agent",
    "Unstructured-IO/unstructured",
)
_LICENSE = "mixed (MIT + Apache-2.0)"

_BASE = os.environ.get(
    "OKTIMAS_DOC_STRUCT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "doc_struct_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
MAX_SRC = 200000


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


def _src(value: Any) -> str:
    s = str(value or "")
    if len(s) > MAX_SRC:
        raise ValueError(f"source too long (max {MAX_SRC})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s and len(s) < 512:
        raise ValueError("path-like input rejected")
    return s


def _strip_html(text: str) -> str:
    t = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    t = re.sub(r"<style[\s\S]*?</style>", " ", t, flags=re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    for n in range(1, 7):
        t = re.sub(rf"<h{n}[^>]*>(.*?)</h{n}>", rf"\n{'#'*n} \1\n", t, flags=re.I|re.S)
    t = re.sub(r"<li[^>]*>(.*?)</li>", r"\n- \1\n", t, flags=re.I|re.S)
    t = re.sub(r"<tr[^>]*>(.*?)</tr>", r"\n\1\n", t, flags=re.I|re.S)
    t = re.sub(r"<t[hd][^>]*>(.*?)</t[hd]>", r" \1 |", t, flags=re.I|re.S)
    t = re.sub(r"</(p|div|table|section|article|ul|ol|blockquote)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def extract_elements(source: Any, fmt: str = "auto") -> dict[str, Any]:
    text = _src(source)
    fmt = str(fmt or "auto").lower()
    if fmt == "auto":
        fmt = "html" if re.search(r"<[a-zA-Z!/]", text) else "text"
    raw = _strip_html(text) if fmt == "html" else text
    lines = raw.splitlines()
    elements: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        # markdown heading
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            elements.append({"type": "heading", "level": len(m.group(1)), "text": m.group(2).strip()[:1000]})
            i += 1
            continue
        # code fence
        if s.startswith("```"):
            lang = s[3:].strip()[:40]
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i].rstrip("\n")[:1000])
                i += 1
            i += 1 if i < len(lines) else 0
            elements.append({"type": "code", "lang": lang, "text": "\n".join(code)[:10000]})
            continue
        # list item
        if re.match(r"^([-*+]|\d+[.)])\s+", s):
            items = []
            while i < len(lines) and re.match(r"^([-*+]|\d+[.)])\s+", lines[i].strip()):
                items.append(re.sub(r"^([-*+]|\d+[.)])\s+", "", lines[i].strip())[:500])
                i += 1
            elements.append({"type": "list", "items": items[:200], "count": len(items)})
            continue
        # table-like pipe row
        if "|" in s and s.count("|") >= 2:
            rows = []
            while i < len(lines) and "|" in lines[i]:
                row = [c.strip()[:200] for c in lines[i].strip().strip("|").split("|")]
                if row and not all(re.fullmatch(r":?-{2,}:?", c) for c in row):
                    rows.append(row)
                i += 1
            if rows:
                elements.append({"type": "table", "rows": rows[:200], "count": len(rows)})
            continue
        # key: value metadata
        if re.match(r"^[A-Za-z0-9 _-]{2,40}:\s+\S", s) and len(s) < 300:
            k, v = s.split(":", 1)
            elements.append({"type": "metadata", "key": k.strip()[:40], "value": _redact(v.strip())[:300]})
            i += 1
            continue
        # paragraph
        para = [s]
        i += 1
        while i < len(lines):
            ns = lines[i].strip()
            if not ns or ns.startswith("#") or ns.startswith("```") or re.match(r"^([-*+]|\d+[.)])\s+", ns) or ("|" in ns and ns.count("|") >= 2):
                break
            if re.match(r"^[A-Za-z0-9 _-]{2,40}:\s+\S", ns) and len(ns) < 300:
                break
            para.append(ns)
            i += 1
        elements.append({"type": "paragraph", "text": " ".join(para)[:5000]})
    return {"format": fmt, "elements": elements[:2000], "count": len(elements[:2000])}


def chunk(source: Any, max_chars: int = 1000, overlap: int = 100) -> dict[str, Any]:
    r = extract_elements(source)
    max_chars = max(100, min(int(max_chars), 10000))
    overlap = max(0, min(int(overlap), max_chars - 1))
    chunks: list[dict[str, Any]] = []
    buf = ""
    heading = ""
    for el in r["elements"]:
        if el["type"] == "heading":
            heading = el["text"]
            piece = f"# {heading}\n"
        elif el["type"] == "list":
            piece = "\n".join("- " + it for it in el.get("items", [])) + "\n"
        elif el["type"] == "table":
            piece = "\n".join(" | ".join(row) for row in el.get("rows", [])) + "\n"
        elif el["type"] == "metadata":
            piece = f"{el['key']}: {el['value']}\n"
        else:
            piece = str(el.get("text", "")) + "\n"
        if len(buf) + len(piece) > max_chars and buf:
            chunks.append({"text": buf.strip()[:max_chars], "heading": heading, "chars": len(buf.strip())})
            buf = buf[-overlap:] if overlap else ""
        buf += piece
    if buf.strip():
        chunks.append({"text": buf.strip()[:max_chars], "heading": heading, "chars": len(buf.strip())})
    return {"chunks": chunks[:1000], "count": len(chunks[:1000]), "max_chars": max_chars, "overlap": overlap}


def extract_metadata(source: Any) -> dict[str, Any]:
    r = extract_elements(source)
    meta = {}
    for el in r["elements"]:
        if el["type"] == "metadata":
            meta[el["key"]] = el["value"]
    return {"metadata": meta, "count": len(meta)}


def agent_plan(source: Any) -> dict[str, Any]:
    """docling-agent style deterministic extraction plan."""
    text = _src(source)
    steps = [
        {"step": 1, "action": "detect_format", "reason": "choose text/html parser"},
        {"step": 2, "action": "extract_elements", "reason": "build structural element list"},
        {"step": 3, "action": "extract_metadata", "reason": "capture key-value fields"},
        {"step": 4, "action": "chunk", "reason": "heading-aware retrieval chunks"},
        {"step": 5, "action": "redact_audit", "reason": "mask secrets before persistence"},
    ]
    fmt = "html" if re.search(r"<[a-zA-Z!/]", text) else "text"
    has_table = "|" in text or "<table" in text.lower()
    has_code = "```" in text or "<code" in text.lower()
    return {"format": fmt, "steps": steps, "hints": {"has_table": has_table, "has_code": has_code, "chars": len(text)}}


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
    return _ok("stats", version=_VERSION, upstreams=list(_UPSTREAMS), license=_LICENSE)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL": return _err("clean", "confirm must be 'CLEAN ALL'")
    try: os.unlink(_AUDIT)
    except OSError: pass
    _audit("clean", "reset")
    return _ok("clean", cleaned=True)


def tool_doc_struct(op: str = "check", source: str = "", fmt: str = "auto",
                    max_chars: int = 1000, overlap: int = 100,
                    limit: int = 20, confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS), license=_LICENSE)
        if op in ("extract", "elements", "parse"):
            r = extract_elements(source, fmt); _audit("extract", f"count={r['count']}"); return _ok("extract", **r)
        if op in ("chunk", "chunks"):
            r = chunk(source, max_chars, overlap); _audit("chunk", f"count={r['count']}"); return _ok("chunk", **r)
        if op in ("metadata", "meta"):
            r = extract_metadata(source); _audit("metadata", f"count={r['count']}"); return _ok("metadata", **r)
        if op in ("agent_plan", "plan"):
            r = agent_plan(source); _audit("plan", r["format"]); return _ok("agent_plan", **r)
        if op in ("events", "audit"): return events(limit)
        if op == "stats": return stats()
        if op == "clean": return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_doc_struct_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in ("source","fmt","max_chars","overlap","limit","confirm")}
    for k in ("max_chars","overlap","limit"):
        if k in kwargs:
            try: kwargs[k] = int(kwargs[k])
            except ValueError: return _redact(f"invalid {k}")
    if op in ("extract","elements","parse","chunk","chunks","metadata","meta","agent_plan","plan") and "source" not in kwargs:
        kwargs["source"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_doc_struct(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_doc_struct", "handle_doc_struct_command", "extract_elements",
           "chunk", "extract_metadata", "agent_plan", "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
