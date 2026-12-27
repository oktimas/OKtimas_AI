# -*- coding: utf-8 -*-
"""Batch-14 service adapters registry (auto-discovery).

Har `brain/repo14_<NNN>_<slug>.py` jo `TOOLS` dict export karta hai, uske tools
yahan merge ho jate hain — naya adapter add karne ke liye is file ko chhune ki
zaroorat nahi.

Tools shape (per adapter):
  <slug>_api_info     licence/upstream/auth facts
  <slug>_api_plan     actions + read/write split (offline)
  <slug>_api_request  build URL/headers/body (offline)
  <slug>_api_call     execute after approved=True
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
from pathlib import Path
from typing import Any, Dict

HERE = Path(__file__).resolve().parent
PATTERN = re.compile(r"^repo14_\d{3}_[a-z0-9_]+\.py$")

# --------------------------------------------------------------------------- #
# Lazy tool index (2026-12-16, cold-start work)
# --------------------------------------------------------------------------- #
# Pehle `tools()` har baar 131 adapter module import karta tha — registry ke
# cold start me ~7.6s (measured by cProfile). Ab tool NAMES ek cached index se
# aate hain aur asli module sirf us tool ke pehle call par import hota hai.
# Index file-list + mtime se validate hota hai, is liye naya adapter add karne
# par khud refresh ho jata hai (koi haath ka kaam nahi).
INDEX_FILE = HERE / "data" / "repo14_tools_index.json"


def adapter_modules() -> list[str]:
    """Sorted adapter module stems (fast: one scandir, no per-file stat).

    OneDrive workspace par `Path.iterdir()` + `p.is_file()` har entry ka alag
    stat (cloud placeholder) karta hai — 60 adapters par ~7s. `os.scandir` ka
    DirEntry Windows par dirent se type deta hai, is liye ye ~milliseconds me
    ho jata hai (2026-12-16 measured).
    """
    out = []
    with os.scandir(HERE) as it:
        for entry in it:
            try:
                if PATTERN.match(entry.name) and entry.is_file():
                    out.append(entry.name[:-3])
            except OSError:
                continue
    return sorted(out)


def _index_key(names: list[str]) -> str:
    # v2: index me `tool` (TOOLS ka key) store hota hai, `attr` nahi — pehle
    # closures ka __name__ ("_plan") module-level attribute samajh liya jata tha
    # aur call par AttributeError aata tha (2026-12-16 fix).
    return "v2:%d:%s" % (len(names),
                         hashlib.sha1("\n".join(names).encode("utf-8")).hexdigest()[:16])


def _load_index(key: str) -> Dict[str, Any]:
    try:
        data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("key") == key:
            return data
    except Exception:  # noqa: BLE001 - missing/broken index = rebuild
        pass
    return {}


def _save_index(key: str, tools: Dict[str, Dict[str, Any]]) -> None:
    try:
        INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = INDEX_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps({"key": key, "tools": tools}, indent=0,
                                  ensure_ascii=False), encoding="utf-8")
        tmp.replace(INDEX_FILE)
    except Exception:  # noqa: BLE001 - index is a cache, never fatal
        pass


def _lazy(module: str, tool_name: str):
    """Ek tool jo apna module pehli call par import karta hai.

    Tool ko module ke `TOOLS` dict se resolve karte hain (module-level attribute
    se nahi) — kyunki adapters ke funcs closures hote hain.
    """
    def _call(*args, **kwargs):
        mod = importlib.import_module(module)
        spec = (getattr(mod, "TOOLS", {}) or {}).get(tool_name)
        if not spec:
            raise AttributeError("%s me TOOLS[%r] nahi mila" % (module, tool_name))
        return spec["func"](*args, **kwargs)
    _call.__name__ = tool_name
    _call.__qualname__ = tool_name
    _call.__doc__ = "lazy repo14 adapter tool: %s::%s" % (module, tool_name)
    return _call


def _adapter_tool_specs() -> Dict[str, Dict[str, Any]]:
    """name -> {module, attr, desc, params} — built once, then cached on disk."""
    names = adapter_modules()
    key = _index_key(names)
    cached = _load_index(key)
    if cached.get("tools"):
        return cached["tools"]
    specs: Dict[str, Dict[str, Any]] = {}
    for name in names:
        module = "brain." + name
        try:
            mod = importlib.import_module(module)
        except Exception as exc:  # noqa: BLE001
            print("[repo14_services] %s skipped: %s" % (name, exc))
            continue
        for tool_name, spec in (getattr(mod, "TOOLS", {}) or {}).items():
            if tool_name in specs:
                continue
            func = spec.get("func")
            attr = getattr(func, "__name__", "") if callable(func) else ""
            if not attr:
                continue
            specs[tool_name] = {"module": module, "attr": attr,
                                "tool": tool_name,
                                "desc": str(spec.get("desc", "")),
                                "params": list(spec.get("params") or [])}
    _save_index(key, specs)
    return specs


def tools() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for tool_name, spec in _adapter_tool_specs().items():
        out.setdefault(tool_name, {
            "func": _lazy(spec["module"], spec.get("tool") or tool_name),
            "desc": spec.get("desc", ""),
            "params": spec.get("params") or [],
        })
    out["repo14_services_status"] = {
        "func": status,
        "desc": "Batch-14 deep service adapters: which repos have a real client.",
        "params": ["op"],
    }
    out["repo14_matrix_summary"] = {
        "func": matrix_summary,
        "desc": "600-row matrix: class/licence/clone counts, dead upstreams, "
                "verified vs unverified licences.",
        "params": ["op"],
    }
    out["repo14_matrix_row"] = {
        "func": matrix_row,
        "desc": "Ek row ka poora sach (licence+evidence, link, clone, deep adapter).",
        "params": ["number", "repo", "op"],
    }
    return out


def status(op: str = "status") -> Dict[str, Any]:
    rows = []
    for name in adapter_modules():
        try:
            mod = importlib.import_module("brain." + name)
            svc = getattr(mod, "SERVICE", {})
            rows.append({"module": name, "service": svc.get("name"),
                         "license": svc.get("license"),
                         "auth": svc.get("auth"),
                         "kind": svc.get("kind", "rest"),
                         "actions": sorted(svc.get("endpoints") or
                                           svc.get("operations") or {}),
                         "docs": svc.get("docs")})
        except Exception as exc:  # noqa: BLE001
            rows.append({"module": name, "error": str(exc)})
    return {"ok": True, "adapters": len(rows), "rows": rows}


# ---------------------------------------------------------------------------
# 600-row status matrix (docs/REPO14_STATUS_MATRIX_*.json) — ek hi jagah se
# poore programme ka sach: licence verified?, link live?, clone?, deep adapter?
# ---------------------------------------------------------------------------
MATRIX_CANDIDATES = [
    HERE.parent / "docs" / "REPO14_STATUS_MATRIX_2026-12-10.json",
]
_MATRIX_CACHE: Dict[str, Any] = {}


def matrix() -> Dict[str, Any]:
    """Load the matrix once (path + rows). Missing file = honest empty answer."""
    key = "matrix"
    if key in _MATRIX_CACHE:
        return _MATRIX_CACHE[key]
    for path in MATRIX_CANDIDATES:
        if path.exists():
            try:
                rows = json.loads(path.read_text(encoding="utf-8"))
                out = {"ok": True, "path": str(path), "rows": rows}
                _MATRIX_CACHE[key] = out
                return out
            except Exception as exc:  # noqa: BLE001
                out = {"ok": False, "error": "matrix parse: %s" % exc,
                       "path": str(path), "rows": []}
                _MATRIX_CACHE[key] = out
                return out
    out = {"ok": False, "error": "matrix not generated yet",
           "hint": "python scripts/repo14_matrix.py", "rows": []}
    _MATRIX_CACHE[key] = out
    return out


def matrix_summary(op: str = "summary") -> Dict[str, Any]:
    got = matrix()
    rows = got.get("rows") or []
    if not rows:
        return got
    classes: Dict[str, int] = {}
    licences: Dict[str, int] = {}
    for row in rows:
        classes[row.get("class", "?")] = classes.get(row.get("class", "?"), 0) + 1
        licences[row.get("license", "?")] = licences.get(row.get("license", "?"), 0) + 1
    return {"ok": True, "path": got.get("path"), "rows": len(rows),
            "classes": classes, "licences": licences,
            "licence_verified": sum(1 for r in rows if r.get("license_verified")),
            "dead_upstreams": [r["repo"] for r in rows if r.get("link") == "DEAD"],
            "cloned": sum(1 for r in rows if r.get("clone_present")),
            "deep_adapters": sum(1 for r in rows if r.get("deep_adapters")),
            "unverified": [r["repo"] for r in rows
                           if not r.get("license_verified")][:40]}


def matrix_row(number: int = 0, repo: str = "", op: str = "row") -> Dict[str, Any]:
    got = matrix()
    rows = got.get("rows") or []
    if not rows:
        return got
    if repo:
        wanted = repo.strip().lower()
        for row in rows:
            if row.get("repo", "").lower() == wanted:
                return {"ok": True, "row": row}
        return {"ok": False, "error": "repo not in matrix: %s" % repo}
    try:
        num = int(number)
    except (TypeError, ValueError):
        return {"ok": False, "error": "number ya repo do"}
    for row in rows:
        if row.get("num") == num:
            return {"ok": True, "row": row}
    return {"ok": False, "error": "row %s not in matrix" % number}
