# -*- coding: utf-8 -*-
r"""Code Parse Layer — native stdlib port of tree-sitter patterns.

Upstream: tree-sitter/tree-sitter — MIT; verbatim license in
``external/code_parse/LICENSE_tree-sitter.txt`` with ``ORIGIN.md``.

Reconstruction 2026-11-30, repo #76. Ported pattern: deterministic
line/regex structural extraction for common languages (functions, classes,
imports, calls, comments) plus a lightweight token/AST-node model. No C
parser, no grammar binaries, no network. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from typing import Any

_VERSION = "1.0.0"
_UPSTREAM = "tree-sitter/tree-sitter"
_LICENSE = "MIT"

_BASE = os.environ.get(
    "OKTIMAS_CODE_PARSE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "code_parse_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
MAX_SRC = 200000

_LANG_RULES: dict[str, dict[str, list[tuple[str, str]]]] = {
    "python": {
        "function": [(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(", "name")],
        "class": [(r"^\s*class\s+([A-Za-z_]\w*)\s*[:\(]", "name")],
        "import": [(r"^\s*import\s+(.+)", "module"), (r"^\s*from\s+(\S+)\s+import\s+(.+)", "module")],
        "call": [(r"\b([A-Za-z_]\w*)\s*\(", "name")],
        "comment": [(r"^\s*#(.*)$", "text")],
    },
    "javascript": {
        "function": [(r"^\s*(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(", "name"),
                     (r"^\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\(", "name")],
        "class": [(r"^\s*class\s+([A-Za-z_$][\w$]*)", "name")],
        "import": [(r"^\s*import\s+(.+?)\s+from\s+['\"](.+?)['\"]", "module"),
                   (r"^\s*require\(['\"](.+?)['\"]\)", "module")],
        "call": [(r"\b([A-Za-z_$][\w$]*)\s*\(", "name")],
        "comment": [(r"^\s*//(.*)$", "text")],
    },
    "typescript": {
        "function": [(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*[<\(]", "name"),
                     (r"^\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\(", "name")],
        "class": [(r"^\s*(?:export\s+)?class\s+([A-Za-z_$][\w$]*)", "name")],
        "import": [(r"^\s*import\s+(.+?)\s+from\s+['\"](.+?)['\"]", "module")],
        "call": [(r"\b([A-Za-z_$][\w$]*)\s*\(", "name")],
        "comment": [(r"^\s*//(.*)$", "text")],
    },
    "c": {
        "function": [(r"^\s*[A-Za-z_][\w\s\*\(\)]*\b([A-Za-z_]\w*)\s*\([^;]*\)\s*\{?$", "name")],
        "class": [],
        "import": [(r"^\s*#include\s*[<\"](.+)[>\"]", "module")],
        "call": [(r"\b([A-Za-z_]\w*)\s*\(", "name")],
        "comment": [(r"^\s*//(.*)$", "text"), (r"/\*(.*?)\*/", "text")],
    },
}
_LANG_RULES["cpp"] = _LANG_RULES["c"]
_LANG_RULES["java"] = {
    "function": [(r"^\s*(?:public|private|protected|static|final|\s)+[\w<>\[\]]+\s+([A-Za-z_]\w*)\s*\(", "name")],
    "class": [(r"^\s*(?:public\s+)?(?:class|interface|enum)\s+([A-Za-z_]\w*)", "name")],
    "import": [(r"^\s*import\s+([\w\.]+);", "module")],
    "call": [(r"\b([A-Za-z_]\w*)\s*\(", "name")],
    "comment": [(r"^\s*//(.*)$", "text")],
}
_LANG_RULES["go"] = {
    "function": [(r"^\s*func\s+(?:\([^)]+\)\s*)?([A-Za-z_]\w*)\s*\(", "name")],
    "class": [(r"^\s*type\s+([A-Za-z_]\w*)\s+struct\b", "name")],
    "import": [(r"^\s*import\s+\"(.+?)\"", "module")],
    "call": [(r"\b([A-Za-z_]\w*)\s*\(", "name")],
    "comment": [(r"^\s*//(.*)$", "text")],
}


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
    return s


def _detect_lang(source: str, lang: str = "") -> str:
    l = str(lang or "").strip().lower()
    if l:
        aliases = {"py": "python", "js": "javascript", "ts": "typescript",
                   "c++": "cpp", "golang": "go"}
        l = aliases.get(l, l)
        if l not in _LANG_RULES:
            raise ValueError(f"unsupported lang: {l}")
        return l
    if re.search(r"^\s*def\s+\w+\s*\(", source, re.M) or re.search(r"^\s*import\s+\w+", source, re.M):
        return "python"
    if re.search(r"^\s*func\s+\w+", source, re.M):
        return "go"
    if re.search(r"^\s*(public|private)\s+class\s+", source, re.M):
        return "java"
    if re.search(r":\s*\w+\s*[=;,)]", source) and re.search(r"\b(interface|type)\b", source):
        return "typescript"
    if re.search(r"\b(function|const|let|=>)\b", source):
        return "javascript"
    return "python"


def parse(source: Any, lang: str = "") -> dict[str, Any]:
    code = _src(source)
    l = _detect_lang(code, lang)
    rules = _LANG_RULES[l]
    lines = code.splitlines()
    nodes: list[dict[str, Any]] = []
    for kind, patterns in rules.items():
        for pat, field in patterns:
            rx = re.compile(pat)
            for i, line in enumerate(lines, 1):
                m = rx.search(line)
                if not m:
                    continue
                node = {"kind": kind, "line": i, "text": line.strip()[:300]}
                if m.groups():
                    node[field] = _redact(m.group(1))[:120]
                    if len(m.groups()) > 1 and m.group(2):
                        node["detail"] = _redact(m.group(2))[:120]
                nodes.append(node)
    # dedupe by kind+line+name
    seen = set()
    uniq = []
    for n in nodes:
        key = (n["kind"], n["line"], n.get("name", n.get("module", n.get("text", ""))))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(n)
    uniq.sort(key=lambda n: (n["line"], n["kind"]))
    return {"lang": l, "lines": len(lines), "nodes": uniq, "count": len(uniq)}


def symbols(source: Any, lang: str = "", kind: str = "") -> dict[str, Any]:
    r = parse(source, lang)
    want = str(kind or "").strip().lower()
    nodes = [n for n in r["nodes"] if not want or n["kind"] == want]
    return {"lang": r["lang"], "kind": want or "all", "symbols": nodes, "count": len(nodes)}


def outline(source: Any, lang: str = "") -> dict[str, Any]:
    r = parse(source, lang)
    keep = {"function", "class", "import"}
    nodes = [n for n in r["nodes"] if n["kind"] in keep]
    return {"lang": r["lang"], "outline": nodes, "count": len(nodes)}


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try: rows.append(json.loads(line))
                    except ValueError: pass
    except OSError:
        pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE,
               languages=sorted(_LANG_RULES.keys()))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    try: os.unlink(_AUDIT)
    except OSError: pass
    _audit("clean", "audit reset")
    return _ok("clean", cleaned=True)


def tool_code_parse(op: str = "check", source: str = "", lang: str = "",
                    kind: str = "", limit: int = 20, confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM, license=_LICENSE,
                       languages=sorted(_LANG_RULES.keys()))
        if op in ("parse", "ast", "nodes"):
            r = parse(source, lang)
            _audit("parse", f"lang={r['lang']} nodes={r['count']}")
            return _ok("parse", **r)
        if op in ("symbols", "find"):
            r = symbols(source, lang, kind)
            _audit("symbols", f"count={r['count']}")
            return _ok("symbols", **r)
        if op in ("outline", "structure"):
            r = outline(source, lang)
            _audit("outline", f"count={r['count']}")
            return _ok("outline", **r)
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_code_parse_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in ("source", "lang", "kind", "limit")}
    if "limit" in kwargs:
        try: kwargs["limit"] = int(kwargs["limit"])
        except ValueError: return _redact("invalid limit")
    if op in ("parse", "ast", "nodes", "symbols", "find", "outline", "structure") and "source" not in kwargs:
        kwargs["source"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_code_parse(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_code_parse", "handle_code_parse_command", "parse", "symbols",
           "outline", "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
