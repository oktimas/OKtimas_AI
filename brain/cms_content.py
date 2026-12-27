# -*- coding: utf-8 -*-
"""Git-based CMS content reader — shared by Decap CMS (#86) and Netlify CMS (#114).

Kyun
    Decap CMS (formerly Netlify CMS) koi server nahi chalata: uska "database"
    aap ke Git repo ki Markdown/YAML files hoti hain, aur `admin/config.yml`
    batata hai ke kaunsi collection kis folder me hai. Ye module wahi local
    surface padhta hai — koi network nahi, koi upstream code copy nahi.

Kya deta hai
    * `find_config(root)` — admin/config.yml ke common paths
    * `parse_config(text)` — yaml.safe_load (PyYAML); fallback: simple parser
    * `front_matter(text)` — YAML front matter + body (manual, chhota parser)
    * `scan(root)` — collections, unke entries, drafts, dates

Public format hai (docs.decapcms.org / netlifycms.org docs), implementation hamari.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Tuple

CONFIG_PATHS = [
    "admin/config.yml", "admin/config.yaml",
    "public/admin/config.yml", "public/admin/config.yaml",
    "static/admin/config.yml", "static/admin/config.yaml",
    "_admin/config.yml", "src/admin/config.yml",
    "config.yml", "config.yaml",
]
MAX_FILES = 300


def _yaml_load(text: str) -> Any:
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except Exception:  # noqa: BLE001
        return _mini_yaml(text)


def _mini_yaml(text: str) -> Any:
    """Bohat chhota YAML subset parser (sirf dicts/lists/scalars) — fallback."""
    lines = []
    for raw in (text or "").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((indent, raw.strip()))
    if not lines:
        return {}
    root: Dict[str, Any] = {}
    stack: List[Tuple[int, Any]] = [(-1, root)]
    last_key = None
    for indent, content in lines:
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if content.startswith("- "):
            if not isinstance(parent, list):
                # convert: parent ko list bana do (caller ke through)
                continue
            item = content[2:].strip()
            if item.endswith(":"):
                d: Dict[str, Any] = {}
                parent.append(d)
                stack.append((indent, d))
                last_key = item[:-1].strip()
            elif ":" in item:
                k, _, v = item.partition(":")
                d = {k.strip(): v.strip()}
                parent.append(d)
                stack.append((indent, d))
            else:
                parent.append(item)
        elif ":" in content and isinstance(parent, dict):
            k, _, v = content.partition(":")
            k, v = k.strip(), v.strip()
            if v == "":
                # look ahead: list ya dict? yahin guess na karo — list default
                parent[k] = []
                stack.append((indent, parent[k]))
            else:
                parent[k] = v.strip("'\"")
            last_key = k
    return root


def find_config(root: str) -> str:
    if not root or not os.path.isdir(root):
        return ""
    for rel in CONFIG_PATHS:
        path = os.path.join(root, rel)
        if os.path.isfile(path):
            return path
    return ""


def parse_config(text: str) -> Dict[str, Any]:
    data = _yaml_load(text)
    return data if isinstance(data, dict) else {}


def split_front_matter(text: str) -> Tuple[Dict[str, Any], str]:
    """'---\\nkey: value\\n---\\nbody' -> (meta, body). Front matter na ho to ({}, text)."""
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    meta = _yaml_load(m.group(1))
    return (meta if isinstance(meta, dict) else {}), m.group(2)


def _clean(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip().strip("'\"")
    return value


def collections_from(config: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    for col in config.get("collections") or []:
        if not isinstance(col, dict):
            continue
        out.append({
            "name": col.get("name") or "",
            "label": col.get("label") or col.get("name") or "",
            "folder": col.get("folder") or "",
            "files": [f for f in (col.get("files") or []) if isinstance(f, dict)],
            "format": col.get("format") or "frontmatter",
        })
    return out


def scan_content(root: str, limit: int = 50) -> Dict[str, Any]:
    """Config + collections scan karo; per-collection counts + newest entries."""
    cfg_path = find_config(root)
    if not cfg_path:
        return {"ok": False, "reason": "config_not_found",
                "looked:": CONFIG_PATHS}
    try:
        with open(cfg_path, encoding="utf-8", errors="replace") as fh:
            config = parse_config(fh.read(200_000))
    except OSError as exc:
        return {"ok": False, "error": str(exc), "config": cfg_path}

    base = os.path.dirname(os.path.dirname(cfg_path))
    cols = collections_from(config)
    collections = []
    for col in cols:
        entries: List[Dict[str, Any]] = []
        folder = col["folder"]
        if folder:
            target = folder if os.path.isabs(folder) else os.path.join(base, folder)
            if os.path.isdir(target):
                names = sorted(os.listdir(target))
                for name in names[:MAX_FILES]:
                    if not name.lower().endswith((".md", ".markdown", ".yml", ".yaml")):
                        continue
                    path = os.path.join(target, name)
                    if not os.path.isfile(path):
                        continue
                    try:
                        with open(path, encoding="utf-8", errors="replace") as fh:
                            text = fh.read(60_000)
                    except OSError:
                        continue
                    meta, _body = split_front_matter(text)
                    entries.append({
                        "file": os.path.relpath(path, base),
                        "title": _clean(meta.get("title")) or name,
                        "date": _clean(meta.get("date")) or "",
                        "draft": bool(meta.get("draft")) if "draft" in meta else False,
                    })
        for fspec in col["files"]:
            rel = fspec.get("file") or ""
            if not rel:
                continue
            path = rel if os.path.isabs(rel) else os.path.join(base, rel)
            if os.path.isfile(path):
                try:
                    with open(path, encoding="utf-8", errors="replace") as fh:
                        meta, _ = split_front_matter(fh.read(60_000))
                except OSError:
                    meta = {}
                entries.append({"file": rel, "title": _clean(meta.get("title"))
                                or fspec.get("name") or rel,
                                "date": _clean(meta.get("date")) or "",
                                "draft": bool(meta.get("draft")) if "draft" in meta else False})
        drafts = sum(1 for e in entries if e["draft"])
        collections.append({
            "name": col["name"], "folder": col["folder"],
            "entries": len(entries), "drafts": drafts,
            "items": entries[:limit],
        })

    return {"ok": True, "config": cfg_path, "repo_root": base,
            "backend": config.get("backend") or {},
            "media_folder": config.get("media_folder") or "",
            "public_folder": config.get("public_folder") or "",
            "local_backend": config.get("local_backend"),
            "collection_count": len(collections), "collections": collections}


def summarize(result: Dict[str, Any]) -> Dict[str, Any]:
    """Chhota summary (agent ke liye) — sirf counts."""
    if not result.get("ok"):
        return result
    return {"ok": True, "config": result["config"],
            "collections": [{"name": c["name"], "entries": c["entries"],
                             "drafts": c["drafts"]}
                            for c in result["collections"]],
            "total_entries": sum(c["entries"] for c in result["collections"]),
            "total_drafts": sum(c["drafts"] for c in result["collections"])}


def parse_content_file(path: str) -> Dict[str, Any]:
    """Ek Markdown/YAML content file ka front matter + body preview."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read(200_000)
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    meta, body = split_front_matter(text)
    return {"ok": True, "path": path, "meta": meta,
            "body_preview": body.strip()[:500], "length": len(text)}
