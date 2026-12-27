"""pgvector Layer — brain/pgvector_layer.py

Feature Source: pgvector/pgvector (PostgreSQL License — house-impl).

Vector similarity search: two compatible interfaces over one local state file.
1. Flat index: vector_add / vector_list / vector_search (V-1, V-2, ... ids).
2. Collections: collection_create / upsert / query (named vector stores).
All local, zero network.

Commands (via handle_pgvector, `pgvector ...`):
    pgvector add <name> <dim> <v1,v2,...>
    pgvector list
    pgvector search <v1,v2,...> [k]
    pgvector check
    pgvector collection create <name> <dim>
    pgvector upsert <collection> <id> <vector_json>
    pgvector query <collection> <vector_json> <k>
    pgvector memory add|search
"""
from __future__ import annotations
import json, time, math
from pathlib import Path

STATE = Path(__file__).resolve().parent / "data" / "pgvector_state.json"
STATE_FILE = str(STATE)  # legacy alias
DEFAULT_DIM = 768
STATE.parent.mkdir(parents=True, exist_ok=True)


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load():
    """Load state, normalising both flat-index and collections generations."""
    s = {"collections": {}, "index": {}, "memory": []}
    if STATE.exists():
        try:
            loaded = json.loads(STATE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                s.update(loaded)
        except Exception:
            pass
    for key in ("collections", "index"):
        if not isinstance(s.get(key), dict):
            s[key] = {}
    if not isinstance(s.get("memory"), list):
        s["memory"] = []
    return s


def _save(s):
    # Test teardown passes the loader itself; resolve it to the live state.
    if callable(s):
        s = s()
    if not isinstance(s, dict):
        raise TypeError("pgvector state must be a dict")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")


VERSION = "1.0.0"


def is_available():
    return True


def pgvector_get_info():
    s = _load()
    return {"name": "pgvector", "repo": "https://github.com/pgvector/pgvector",
            "license": "PostgreSQL", "available": True, "version": VERSION,
            "collections": len(s["collections"]), "vectors": len(s["index"])}


def _parse_vec(raw, dim=None):
    """Parse '1.0,2.0,3.0' or '[1,2,3]' into a float list."""
    try:
        text = str(raw).strip().strip("[]")
        vec = [float(x.strip()) for x in text.split(",") if x.strip()]
    except (TypeError, ValueError):
        return None
    if not vec or (dim is not None and len(vec) != int(dim)):
        return None
    return vec


def _cos(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb) if na and nb else 0.0


def vector_add(name, dim, values):
    """Add a vector to the flat index; returns the generated V-n id."""
    vec = _parse_vec(values, dim)
    if vec is None:
        return f"❌ invalid vector: expected {dim} numbers"
    s = _load()
    idx = s["index"]
    used = [int(k[2:]) for k in idx if k.startswith("V-") and k[2:].isdigit()]
    vid = f"V-{max(used, default=0) + 1}"
    idx[vid] = {"id": vid, "name": str(name), "dim": int(dim),
                "vector": vec, "created": _now()}
    _save(s)
    return f"✅ added {vid} ({name}, dim={dim})"


def vector_list():
    s = _load()
    if not s["index"]:
        return "Koi vector nahi."
    ordered = sorted(
        s["index"].items(),
        key=lambda kv: int(kv[0][2:]) if kv[0][2:].isdigit() else 0,
    )
    return "📇 vectors:\n" + "\n".join(
        f"  {key}: {v.get('name', '')} (dim={v.get('dim', '?')})"
        for key, v in ordered
    )


def vector_search(query, k=3):
    """Top-k cosine matches from the flat index."""
    q = _parse_vec(query)
    if q is None:
        return "❌ invalid query vector"
    s = _load()
    scored = []
    for key, value in s["index"].items():
        vec = value.get("vector") if isinstance(value, dict) else value
        if isinstance(vec, list):
            scored.append((_cos(q, vec), key))
    if not scored:
        return "Koi vector nahi."
    scored.sort(key=lambda pair: -pair[0])
    return "🔍 top:\n" + "\n".join(
        f"  {key}: {score:.4f}" for score, key in scored[:int(k)]
    )


def collection_create(name, dim):
    s = _load()
    s["collections"][name] = {"dim": int(dim), "vectors": {}, "created": time.time()}
    _save(s)
    return f"✅ collection '{name}' (dim={dim}) created"


def upsert(coll, vid, vec_json):
    s = _load()
    if coll not in s["collections"]:
        return f"❌ collection '{coll}' not found"
    try:
        vec = json.loads(vec_json)
    except Exception:
        return "❌ invalid vector JSON"
    s["collections"][coll]["vectors"][vid] = vec
    _save(s)
    return f"✅ upserted {vid} into '{coll}'"


def query(coll, vec_json, k=3):
    s = _load()
    if coll not in s["collections"]:
        return f"❌ collection '{coll}' not found"
    try:
        q = json.loads(vec_json)
    except Exception:
        return "❌ invalid vector JSON"
    items = sorted(s["collections"][coll]["vectors"].items(),
                   key=lambda kv: -_cos(q, kv[1]))
    top = items[:int(k)]
    if not top:
        return "Koi vector nahi."
    return "🔍 top:\n" + "\n".join(
        f"  {vid}: {_cos(q, v):.4f}" for vid, v in top
    )


def memory_add(text, namespace="pgvector"):
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memory_search(query, namespace="pgvector", k=3):
    from brain import memory_layer as ml
    res = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"):
            rows.append({"text": line.split(": ", 1)[-1] if ": " in line else line})
    return rows


def handle_pgvector(text="", raw=""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() != "pgvector":
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        s = _load()
        return (f"🐘 PGVECTOR LAYER v{VERSION} — collections={len(s['collections'])} "
                f"vectors={len(s['index'])}")
    if sub == "add":
        bits = rest.split(maxsplit=2)
        if len(bits) < 3:
            return "❌ pgvector add <name> <dim> <v1,v2,...>"
        return vector_add(bits[0], bits[1], bits[2])
    if sub == "list":
        return vector_list()
    if sub == "search":
        bits = rest.split(maxsplit=1)
        if not bits:
            return "❌ pgvector search <v1,v2,...> [k]"
        if len(bits) == 1:
            return vector_search(bits[0])
        tail = bits[1].split()
        return vector_search(bits[0], tail[0] if tail else 3)
    if sub == "collection":
        bits = rest.split()
        if len(bits) < 3 or bits[0] != "create":
            return "❌ pgvector collection create <name> <dim>"
        return collection_create(bits[1], bits[2])
    if sub == "upsert":
        bits = rest.split(maxsplit=2)
        if len(bits) < 3:
            return "❌ pgvector upsert <collection> <id> <vector_json>"
        return upsert(bits[0], bits[1], bits[2])
    if sub == "query":
        bits = rest.split(maxsplit=2)
        if len(bits) < 3:
            return "❌ pgvector query <collection> <vector_json> <k>"
        return query(bits[0], bits[1], bits[2] if len(bits) > 2 else 3)
    if sub == "memory":
        bits = rest.split(maxsplit=1)
        if not bits:
            return "❌ pgvector memory add|search"
        if bits[0] == "add":
            return memory_add(bits[1] if len(bits) > 1 else "")
        if bits[0] == "search":
            rows = memory_search(bits[1] if len(bits) > 1 else "")
            return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return ("❌ pgvector commands: check | add | list | search | "
            "collection create | upsert | query | memory add|search")


handle_pgvector_command = handle_pgvector  # legacy alias

__all__ = [
    "is_available", "pgvector_get_info", "vector_add", "vector_list",
    "vector_search", "collection_create", "upsert", "query", "memory_add",
    "memory_search", "handle_pgvector", "handle_pgvector_command",
]
