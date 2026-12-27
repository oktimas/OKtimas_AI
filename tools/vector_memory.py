"""
OKTIMAS VECTOR MEMORY v1.0 — CLOUD SEMANTIC LAYER (Qdrant + Gemini)
======================================================================
Offline memory engine (BM25 + fuzzy + graph) ke UPAR cloud semantic
layer — ab yaad-ein meaning se bhi milengi, sirf lafz se nahi:

  - sync(limit) — local memories ko Qdrant cloud me bhejo (embed ke saath)
  - search(query, k) — semantic search (meaning-level)
  - status() — collection info + vector count
  - augment_recall() — memory_engine.recall() ke results me cloud hits jodo

Graceful degradation: cloud down ho to 10 min tak silent skip —
offline memory hamesha chalti rehti hai.
"""
import os
import time
import uuid
import sqlite3
import requests


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

COLLECTION = "oktimas_memory"
DIM = 768
DB_PATH = os.path.join("brain", "oktimas_memory_v2.db")

_DEAD_UNTIL = 0.0  # cloud down hai to is waqt tak try mat karo
_DEAD_EMBED_KEYS = set()  # 401/400 wali dead Gemini keys — dobara try mat karo


def _gem_keys():
    """Saare Gemini keys — key_manager se (rotation-aware), env fallback.
    Ek dead key embedding ko fail na kare: har key try hoti hai."""
    keys = []
    try:
        from brain.key_manager import key_manager
        keys = list(key_manager.keys.get("GEMINI", []))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    if not keys:
        for name in ("GEMINI_API_KEY", "GEMINI_API_KEY_1"):
            k = os.getenv(name, "").strip()
            if len(k) > 10 and k not in keys:
                keys.append(k)
    return keys


def _cfg():
    url = os.getenv("QDRANT_URL", "").strip().rstrip("/")
    key = os.getenv("QDRANT_API_KEY", "").strip()
    gk = _gem_keys()
    return url, key, (gk[0] if gk else "")


def _alive():
    """Cloud try karne layak hai? (down-cache 10 min)"""
    return time.time() >= _DEAD_UNTIL


def _mark_dead():
    global _DEAD_UNTIL
    _DEAD_UNTIL = time.time() + 600


def _headers():
    return {"api-key": os.getenv("QDRANT_API_KEY", "").strip(),
            "Content-Type": "application/json"}


# ============================================================
# EMBEDDINGS — Gemini (batch)
# ============================================================
def _embed(texts):
    keys = _gem_keys()
    if not keys:
        return None
    # Dead (401/invalid) keys skip — warna har embed par 2 zaya requests
    live = [k for k in keys if k not in _DEAD_EMBED_KEYS]
    if not live:
        return None
    keys = live
    reqs = [{"model": "models/gemini-embedding-001",
             "content": {"parts": [{"text": t[:4000]}]},
             "outputDimensionality": DIM}
            for t in texts]
    for gem in keys:
        try:
            res = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/"
                f"models/gemini-embedding-001:batchEmbedContents?key={gem}",
                json={"requests": reqs},
                timeout=30)
            if res.status_code == 200:
                return [e["values"] for e in res.json().get("embeddings", [])]
            # 400/401 = key invalid/dead — poore session ke liye blacklist
            if res.status_code in (400, 401, 403):
                _DEAD_EMBED_KEYS.add(gem)
                print(f"[Vector] 🔑 key ...{gem[-4:]} dead ({res.status_code}) — blacklist")
                continue
            print(f"[Vector] embed HTTP {res.status_code} "
                  f"(key ...{gem[-4:]}): {res.text[:120]}")
        except Exception as e:
            print(f"[Vector] embed error: {e}")
    return None


# ============================================================
# COLLECTION
# ============================================================
def ensure_collection():
    url, key, _ = _cfg()
    if not url or not key:
        return False, "❌ QDRANT_URL / QDRANT_API_KEY .env me nahi"
    try:
        res = requests.get(f"{url}/collections/{COLLECTION}",
                           headers=_headers(), timeout=15)
        if res.status_code == 200:
            return True, "exists"
        res = requests.put(
            f"{url}/collections/{COLLECTION}", headers=_headers(),
            json={"vectors": {"size": DIM, "distance": "Cosine"}}, timeout=30)
        if res.status_code in (200, 201):
            return True, "created"
        return False, f"HTTP {res.status_code}: {res.text[:200]}"
    except Exception as e:
        return False, str(e)[:200]


# ============================================================
# SYNC — local DB → cloud
# ============================================================
def sync(limit=200):
    """Sab se naye memories cloud me bhejo (idempotent — same id overwrite hota hai)."""
    if not _alive():
        return "⏸️ Vector cloud down hai (10 min cache) — baad me try karo"
    url, key, _ = _cfg()
    if not url or not key:
        return "❌ QDRANT_URL / QDRANT_API_KEY .env me nahi"
    if not os.path.exists(DB_PATH):
        return "❌ Memory DB nahi mili"

    try:
        con = sqlite3.connect(DB_PATH)
        rows = con.execute(
            "SELECT id, content, role, mtype, importance, ts FROM memories "
            "ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        con.close()
    except Exception as e:
        return f"❌ DB read error: {e}"
    if not rows:
        return "ℹ️ Sync ke liye koi memory nahi"

    texts = [r[1] for r in rows]
    vecs = _embed(texts)
    if not vecs:
        _mark_dead()
        return "❌ Embedding fail — Gemini key/network check karo"

    ok, msg = ensure_collection()
    if not ok:
        _mark_dead()
        return f"❌ Qdrant collection error: {msg}"

    points = []
    for (mid, content, role, mtype, imp, ts), vec in zip(rows, vecs):
        points.append({
            "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"oktimas-mem-{mid}")),
            "vector": vec,
            "payload": {"memory_id": mid, "content": content[:2000],
                        "role": role, "mtype": mtype,
                        "importance": imp, "ts": ts},
        })
    try:
        res = requests.put(f"{url}/collections/{COLLECTION}/points",
                           headers=_headers(),
                           json={"points": points}, timeout=60)
        if res.status_code in (200, 201):
            return f"✅ {len(points)} memories cloud me sync ho gayin " \
                   f"(semantic search ab live)"
        _mark_dead()
        return f"❌ Qdrant upsert HTTP {res.status_code}: {res.text[:200]}"
    except Exception as e:
        _mark_dead()
        return f"❌ Qdrant error: {e}"


# ============================================================
# SEARCH — semantic
# ============================================================
def search(query="", k=5):
    if not query:
        return "❌ Query do"
    if not _alive():
        return "⏸️ Vector cloud down (10 min cache) — offline memory use karo"
    url, key, _ = _cfg()
    if not url or not key:
        return "❌ Qdrant keys .env me nahi"

    vecs = _embed([query])
    if not vecs:
        _mark_dead()
        return "❌ Embedding fail"
    bodies = (
        ("points/query", {"query": {"nearest": vecs[0]},
                          "limit": int(k), "with_payload": True}),
        ("points/search", {"vector": vecs[0],
                           "limit": int(k), "with_payload": True}),
    )
    for endpoint, body in bodies:
        try:
            res = requests.post(f"{url}/collections/{COLLECTION}/{endpoint}",
                                headers=_headers(), json=body, timeout=20)
            if res.status_code == 200:
                data = res.json().get("result", [])
                # /query returns {"result": [...]}; /search returns list
                if isinstance(data, dict):
                    data = data.get("result", data.get("points", []))
                if not data:
                    return "ℹ️ Cloud me kuch nahi mila — pehle 'vector sync' chalao"
                lines = [f"🧲 SEMANTIC SEARCH — {len(data)} hits "
                         f"(meaning-level, Qdrant cloud)", "─" * 40]
                for h in data:
                    p = h.get("payload", {})
                    score = h.get("score", 0)
                    lines.append(f"• [{score:.2f}] {p.get('content', '')[:150]}")
                return "\n".join(lines)
        except Exception as e:
            print(f"[Vector] search {endpoint}: {e}")
    _mark_dead()
    return "❌ Vector search fail — cloud down (10 min silent mode)"


def augment_recall(query, hits, k=2):
    """memory_engine.recall() ke results me cloud semantic hits jodo (silent)."""
    if not hits or not _alive() or k <= 0:
        return
    url, key, _ = _cfg()
    if not url or not key:
        return
    try:
        vecs = _embed([query])
        if not vecs:
            _mark_dead()
            return
        bodies = (
            ("points/query", {"query": {"nearest": vecs[0]},
                              "limit": k + 2, "with_payload": True}),
            ("points/search", {"vector": vecs[0],
                               "limit": k + 2, "with_payload": True}),
        )
        data = None
        for endpoint, body in bodies:
            try:
                res = requests.post(f"{url}/collections/{COLLECTION}/{endpoint}",
                                    headers=_headers(), json=body, timeout=6)
                if res.status_code == 200:
                    data = res.json().get("result", [])
                    if isinstance(data, dict):
                        data = data.get("result", data.get("points", []))
                    break
            except Exception as _e:
                continue
        if data is None:
            _mark_dead()
            return
        existing = " ".join(str(h.get("content", "")) for h in hits).lower()
        added = 0
        for h in data:
            if added >= k:
                break
            p = h.get("payload", {})
            c = str(p.get("content", ""))
            if c and c[:80].lower() not in existing:
                hits.append({"id": f"cloud-{h.get('id', '?')[:8]}", "content": c,
                             "role": p.get("role", "memory"), "mtype": "semantic",
                             "importance": p.get("importance", 3), "pinned": 0,
                             "access_count": 0, "ts": p.get("ts", ""),
                             "score": round(h.get("score", 0), 3), "assoc": True})
                added += 1
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def status():
    url, key, gem = _cfg()
    lines = ["🧲 VECTOR MEMORY (cloud semantic layer)", "─" * 40]
    lines.append(f"Qdrant URL: {'✅ set' if url else '❌ missing'}")
    lines.append(f"Qdrant key: {'✅ set' if key else '❌ missing'}")
    lines.append(f"Gemini embed key: {'✅ set' if gem else '❌ missing'}")
    # --- honest embed probe: key set hona aur kaam karna alag hai ---
    embed_ok = False
    if gem:
        try:
            test = _embed(["oktimas health check"])
            embed_ok = bool(test)
        except Exception as _e:
            embed_ok = False
    lines.append(f"Embeddings: {'✅ working' if embed_ok else '❌ BROKEN (Gemini key 401/invalid)'}")
    if _alive():
        lines.append("Cloud state: live")
    else:
        mins = int((_DEAD_UNTIL - time.time()) / 60) + 1
        lines.append(f"Cloud state: DOWN (silent mode, {mins} min baad retry)")
    if url and key and _alive():
        try:
            res = requests.get(f"{url}/collections/{COLLECTION}",
                               headers=_headers(), timeout=10)
            if res.status_code == 200:
                info = res.json().get("result", {})
                cnt = info.get("points_count", "?")
                lines.append(f"Collection '{COLLECTION}': {cnt} vectors")
            else:
                lines.append(f"Collection '{COLLECTION}': abhi nahi bani — "
                             f"'vector sync' chalao")
        except Exception as e:
            lines.append(f"Qdrant error: {str(e)[:100]}")
    lines.append("Offline layer (BM25+graph+emotional): hamesha ON")
    return "\n".join(lines)
