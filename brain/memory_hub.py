# -*- coding: utf-8 -*-
"""MEMORY HUB v1.0 — OKTIMAS ki saari agent memory EK darwaza (2026-11-30)

Kya hai: OKTIMAS mein 17 memory backends hain (memory_engine, letta, cognee,
mem0, zep, langmem, memos, supermemory, memary, amem, agent-memory,
memory-agent, graphiti, conversation, master-facts, mcp-memory,
memory-integration) — sab ke API alag. Ye facade sab se EK jawab deta hai:

  recall(query, k)   -> sab backends par fan-out, RRF fusion, ek ranked list
  write(text)        -> core engine mein durable write (consent gate ke sath)
  forget(...)        -> candidates dhoondo, confirm ke baad hi delete
  status()           -> har backend ka health + totals (koi chhupa nahi)

Read-only fusion: koi backend duplicate nahi likhta. Write sirf core engine
mein (master_brain ka asli store) — mirror optional (letta archival / cognee).

Safety:
  - consent: `memory capture` band ho to write consent-honest message deta hai
  - forget HAMESHA dry-run pehle; delete sirf confirm in (yes/confirm/haan)
  - har call redacted audit (super_guard.AuditLog reuse)
  - koi backend fail ho to baqi chalte rehte hain; error status mein dikhta hai

Env: OKTIMAS_MEMORY_HUB_ON  = sirf ye backends (comma list)
     OKTIMAS_MEMORY_HUB_OFF = ye backends band
House pattern: stdlib-only, offline, lazy imports, never-raises tool.
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

BASE = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"

_LOCK = threading.RLock()

RRF_K = 60          # reciprocal-rank-fusion constant
PER_BACKEND_K = 6   # har backend se itne hits lete hain
DEFAULT_K = 8


def state_path() -> Path:
    v = os.environ.get("OKTIMAS_MEMORY_HUB_STATE")
    return Path(v) if v else BASE / "brain" / "data" / "memory_hub.json"


def audit_path() -> Path:
    v = os.environ.get("OKTIMAS_MEMORY_HUB_AUDIT")
    return Path(v) if v else BASE / "brain" / "data" / "memory_hub_audit.jsonl"


def _audit(op: str, args: Dict[str, Any], decision: str = "ok",
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="memory_hub", arguments=args, decision=decision,
            status="ok", risk="low", detail=detail)
    except Exception:
        pass  # audit must never break the hub


# ------------------------------------------------------------- normalizer
def _clean_text(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, str):
        return v.strip()
    keys = ("content", "text", "memory", "fact", "value", "message",
            "observation", "summary", "chunk")
    if isinstance(v, dict):
        for k in keys:
            if k in v and isinstance(v[k], (str, int, float)):
                return str(v[k]).strip()
        try:
            return json.dumps(v, ensure_ascii=False, default=str)[:400]
        except Exception:
            return str(v)[:400]
    # objects (RecallResult jaisay) — attribute se text nikaalo
    for k in keys:
        try:
            val = getattr(v, k, None)
        except Exception:
            val = None
        if isinstance(val, (str, int, float)) and str(val).strip():
            return str(val).strip()
    return str(v).strip()


def _pick_id(v: Any) -> str:
    if isinstance(v, dict):
        for k in ("id", "mid", "memory_id", "uuid", "_id"):
            if k in v and v[k] not in (None, ""):
                return str(v[k])
    return ""


def _pick_score(v: Any) -> float:
    if isinstance(v, dict):
        for k in ("score", "similarity", "relevance", "rating"):
            if k in v:
                try:
                    f = float(v[k])
                    if 0 <= f <= 1.0001:
                        return f
                    return max(0.0, min(1.0, f / 100.0 if f > 1 else 0.0))
                except (TypeError, ValueError):
                    continue
    return 0.0


def _pick_ts(v: Any) -> str:
    if isinstance(v, dict):
        for k in ("ts", "timestamp", "created", "created_at", "time",
                  "last_access"):
            if k in v and v[k]:
                return str(v[k])
    return ""


def normalize_hits(raw: Any) -> List[Dict[str, Any]]:
    """Backend ka jawab -> uniform hits. Shape kuch bhi ho, kabhi nahi tootta."""
    hits: List[Dict[str, Any]] = []
    if raw is None:
        return hits
    rows: List[Any] = []
    if isinstance(raw, str):
        t = raw.strip()
        if t:
            rows = [{"content": t[:400]}]
    elif isinstance(raw, dict):
        for key in ("results", "hits", "memories", "data", "items", "rows"):
            if key in raw and isinstance(raw[key], list):
                rows = raw[key]
                break
        else:
            rows = [raw]
    elif isinstance(raw, (list, tuple)):
        rows = list(raw)
    else:
        rows = [{"content": str(raw)[:400]}]
    for r in rows[:PER_BACKEND_K * 2]:
        text = _clean_text(r)
        if not text or text in ("{}", "[]", "None"):
            continue
        hits.append({"id": _pick_id(r), "text": text[:500],
                     "score": _pick_score(r), "ts": _pick_ts(r)})
        if len(hits) >= PER_BACKEND_K:
            break
    return hits


# ------------------------------------------------------------- backends
# Adapter = (init_fn, read_fn, stats_fn, delete_fn | None, write_fn | None)
# init lazy hota hai (pehli use par import). Koi bhi fn fail ho -> backend
# "error" status mein, baqi backends kaam karte rehte hain.
def _b_core():
    from brain.memory_engine import memory_engine as me
    return me


def _r_core(me, query, k):
    rows = me.recall(query, k=k) or []
    out = []
    for r in rows:
        out.append({"id": str(r.get("id", "")), "text": str(r.get("content", "")),
                    "score": float(r.get("score", 0) or 0),
                    "ts": str(r.get("ts", "")),
                    "meta": {"mtype": r.get("mtype"), "pinned": r.get("pinned"),
                             "source": r.get("source")}})
    return out


def _s_core(me):
    return me.stats()


def _d_core(me, mid):
    me.delete_memory(mid)
    return True


def _w_core(me, text, tags):
    tag_list = [x.strip() for x in str(tags or "").split(",") if x.strip()]
    r = me.remember(text, tags=tag_list or None)
    mid = r if isinstance(r, str) else (r or {}).get("id", "") \
        if isinstance(r, dict) else ""
    return {"ok": True, "id": str(mid or "")}


def _b_ml():
    from brain import memory_layer as ml
    return ml


def _r_ml(ml, query, k):
    raw = ml.mem_search(query, k=k)
    return normalize_hits(_parse_ml_search(raw))


def _parse_ml_search(raw: Any) -> Any:
    """mem_search ka text output -> rows (id | score-ish | text)."""
    rows = []
    if isinstance(raw, str):
        for line in raw.splitlines():
            t = line.strip(" •-")
            if t and ("|" in t or len(t) > 8):
                parts = [p.strip() for p in t.split("|", 1)]
                if len(parts) == 2 and parts[0].isdigit():
                    rows.append({"id": parts[0], "content": parts[1]})
                elif len(t) > 8:
                    rows.append({"content": t})
    return rows


def _s_ml(ml):
    raw = ml.mem_stats()
    return {"raw": str(raw)[:300]}


def _b_letta():
    from brain.letta_memory import LettaMemory
    return LettaMemory()


def _r_letta(mem, query, k):
    out = []
    try:
        for h in (mem.recall.search(query, page=1, page_size=k) or {}).get(
                "messages", []) or []:
            out.append({"id": _pick_id(h), "text": _clean_text(h),
                        "score": _pick_score(h), "ts": _pick_ts(h),
                        "meta": {"tier": "recall"}})
    except Exception:
        pass
    try:
        for h in mem.archival.search(query, limit=k) or []:
            out.append({"id": str(h.get("id", "")), "text": _clean_text(h),
                        "score": _pick_score(h), "ts": _pick_ts(h),
                        "meta": {"tier": "archival"}})
    except Exception:
        pass
    return out[:k]


def _s_letta(mem):
    return mem.stats()


def _b_cognee():
    from brain import cognee_memory as cg
    return cg


def _r_cognee(cg, query, k):
    return [{"id": str(r.get("id", "")), "text": _clean_text(r),
             "score": _pick_score(r), "ts": "",
             "meta": {"dataset": r.get("dataset")}}
            for r in (cg.recall(query, limit=k) or [])]


def _s_cognee(cg):
    return cg.graph_stats()


def _b_agentmem():
    from brain.agent_memory_layer import AgentMemoryServer
    return AgentMemoryServer()


def _r_agentmem(srv, query, k):
    out = []
    for h in srv.search_long_term_memory(query, limit=k) or []:
        out.append({"id": _pick_id(h), "text": _clean_text(h),
                    "score": _pick_score(h), "ts": _pick_ts(h)})
    return out


def _s_agentmem(srv):
    return srv.stats()


def _b_amem():
    from brain.amem_memory import AgenticMemorySystem
    return AgenticMemorySystem()


def _r_amem(sysm, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (sysm.search_agentic(query, k=k) or [])]


def _s_amem(sysm):
    return sysm.stats()


def _b_mem0():
    from brain.mem0_layer import get_memory
    return get_memory()


def _r_mem0(store, query, k):
    res = store.search(query, user_id="default", limit=k) or {}
    rows = res.get("results", res.get("memories", [])) \
        if isinstance(res, dict) else res
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (rows or [])[:k]]


def _s_mem0(store):
    try:
        st = store.stats()
        return st if isinstance(st, dict) else {"raw": str(st)[:200]}
    except Exception as e:  # noqa: BLE001
        return {"note": "stats unavailable", "error": str(e)[:120]}


def _b_memos():
    from brain.memos_layer import MemOS
    return MemOS()


def _r_memos(mos, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (mos.search(query, limit=k) or [])]


def _s_memos(mos):
    return mos.stats()


def _b_supermemory():
    from brain.supermemory_layer import Supermemory
    return Supermemory()


def _r_supermem(cli, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (cli.search(query, limit=k) or [])]


def _s_supermem(cli):
    return cli.stats()


def _b_langmem():
    from brain import langmem_memory as lm
    return lm


def _r_langmem(lm, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (lm.search_memory(query, k=k) or [])]


def _s_langmem(lm):
    return lm.graph_stats()


def _b_memary():
    from brain import memary_layer as my
    return my


def _r_memary(my, query, k):
    r = my.query(query, writeback=False) or {}
    rows = r.get("results", r.get("hits", [])) if isinstance(r, dict) else []
    if not rows and isinstance(r, dict):
        ctx = r.get("context") or r.get("answer")
        if ctx:
            rows = [{"content": str(ctx)[:400]}]
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in rows[:k]]


def _s_memary(my):
    return my.stats()


def _b_memagent():
    from brain import memory_agent_layer as ma
    return ma


def _r_memagent(ma, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (ma.search_memories(query, limit=k) or [])]


def _s_memagent(ma):
    return ma.graph_stats()


def _b_memint():
    from brain.memory_integration import get_memory_integration
    return get_memory_integration()


def _r_memint(mi, query, k):
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in (mi.recall(query, max_results=k) or [])]


def _s_memint(mi):
    return mi.get_stats()


def _b_graphiti():
    from brain import graphiti_layer as gl
    return gl


def _r_graphiti(gl, query, k):
    raw = gl.search(query)
    return normalize_hits(raw)[:k]


def _s_graphiti(gl):
    try:
        return {"episodes": len(gl._load().get("episodes", []))}
    except Exception:
        return {"raw": "?"}


def _b_conv():
    from brain.conversation_memory import conversation_memory as cm
    return cm


def _r_conv(cm, query, k):
    raw = cm.search(query, limit=k)
    rows = raw if isinstance(raw, list) else []
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)} for h in rows]


def _s_conv(cm):
    return cm.get_stats()


def _b_master():
    from brain.master_memory import MasterMemory
    return MasterMemory()


def _r_master(mm, query, k):
    q = query.casefold()
    out = []
    try:
        for f in mm.get_all_facts() or []:
            if q and any(w and w in f.casefold() for w in q.split()):
                out.append({"id": "", "text": str(f)[:400], "score": 0.5,
                            "ts": "", "meta": {"kind": "fact"}})
            if len(out) >= k:
                break
    except Exception:
        pass
    return out


def _s_master(mm):
    facts = mm.get_all_facts()
    return {"facts": len(facts), "cloud": bool(mm.db)}


def _b_mcpmem():
    from brain import mcp_memory_server as ms
    return ms


def _r_mcpmem(ms, query, k):
    r = ms.search_nodes(query) or {}
    rows = []
    if isinstance(r, dict):
        for e in r.get("entities", []) or []:
            rows.append({"content": _clean_text(e)})
    return [{"id": _pick_id(h), "text": _clean_text(h),
             "score": _pick_score(h), "ts": _pick_ts(h)}
            for h in rows[:k]]


def _s_mcpmem(ms):
    return ms.stats()


# name -> (prio, init, read, stats, delete, write)
BACKENDS: Dict[str, Dict[str, Any]] = {
    "core":       {"prio": 0, "init": _b_core, "read": _r_core,
                   "stats": _s_core, "delete": _d_core, "write": _w_core},
    "letta":      {"prio": 1, "init": _b_letta, "read": _r_letta,
                   "stats": _s_letta, "delete": None, "write": None},
    "cognee":     {"prio": 2, "init": _b_cognee, "read": _r_cognee,
                   "stats": _s_cognee, "delete": None, "write": None},
    "master":     {"prio": 1, "init": _b_master, "read": _r_master,
                   "stats": _s_master, "delete": None, "write": None},
    "conversation": {"prio": 3, "init": _b_conv, "read": _r_conv,
                     "stats": _s_conv, "delete": None, "write": None},
    "mem0":       {"prio": 4, "init": _b_mem0, "read": _r_mem0,
                   "stats": _s_mem0, "delete": None, "write": None},
    "memos":      {"prio": 5, "init": _b_memos, "read": _r_memos,
                   "stats": _s_memos, "delete": None, "write": None},
    "supermemory": {"prio": 5, "init": _b_supermemory, "read": _r_supermem,
                    "stats": _s_supermem, "delete": None, "write": None},
    "langmem":    {"prio": 4, "init": _b_langmem, "read": _r_langmem,
                   "stats": _s_langmem, "delete": None, "write": None},
    "agent-memory": {"prio": 5, "init": _b_agentmem, "read": _r_agentmem,
                     "stats": _s_agentmem, "delete": None, "write": None},
    "amem":       {"prio": 5, "init": _b_amem, "read": _r_amem,
                   "stats": _s_amem, "delete": None, "write": None},
    "memory-agent": {"prio": 5, "init": _b_memagent, "read": _r_memagent,
                     "stats": _s_memagent, "delete": None, "write": None},
    "memary":     {"prio": 6, "init": _b_memary, "read": _r_memary,
                   "stats": _s_memary, "delete": None, "write": None},
    "memory-integration": {"prio": 6, "init": _b_memint, "read": _r_memint,
                           "stats": _s_memint, "delete": None, "write": None},
    "graphiti":   {"prio": 6, "init": _b_graphiti, "read": _r_graphiti,
                   "stats": _s_graphiti, "delete": None, "write": None},
    "mcp-memory": {"prio": 7, "init": _b_mcpmem, "read": _r_mcpmem,
                   "stats": _s_mcpmem, "delete": None, "write": None},
}

_INSTANCES: Dict[str, Any] = {}


def backend_names() -> List[str]:
    on = os.environ.get("OKTIMAS_MEMORY_HUB_ON")
    off = {x.strip().casefold() for x in
           os.environ.get("OKTIMAS_MEMORY_HUB_OFF", "").split(",") if x.strip()}
    if on:
        want = [x.strip().casefold() for x in on.split(",") if x.strip()]
        return [n for n in BACKENDS if n in want and n not in off]
    return [n for n in BACKENDS if n not in off]


def _instance(name: str) -> Any:
    with _LOCK:
        if name in _INSTANCES:
            return _INSTANCES[name]
        spec = BACKENDS[name]
        inst = spec["init"]()
        _INSTANCES[name] = inst
        return inst


def reset_instances() -> None:
    """Test ke baad singletons saaf karo."""
    with _LOCK:
        _INSTANCES.clear()


# ------------------------------------------------------------- recall
def recall(query: str, k: int = DEFAULT_K, backends: Optional[List[str]] = None
           ) -> Dict[str, Any]:
    """Sab backends par fan-out -> RRF fusion -> ek ranked jawab. Never raises."""
    q = str(query or "").strip()
    try:
        k = max(1, min(30, int(k)))
    except (TypeError, ValueError):
        k = DEFAULT_K
    names = [n for n in (backends or backend_names()) if n in BACKENDS]
    if not q:
        return {"query": q, "hits": [], "ok": [], "errors": [],
                "note": "khaali query"}
    fused: Dict[str, Dict[str, Any]] = {}
    ok, errors = [], []
    t0 = time.time()
    for name in names:
        spec = BACKENDS[name]
        try:
            inst = _instance(name)
            rows = spec["read"](inst, q, PER_BACKEND_K)
            rows = normalize_hits(rows) if not (
                rows and isinstance(rows[0], dict) and "text" in rows[0]) \
                else rows
        except Exception as e:  # noqa: BLE001
            errors.append({"backend": name, "error": "%s: %s"
                           % (type(e).__name__, str(e)[:160])})
            continue
        if rows is None:
            rows = []
        ok.append(name)
        prio = spec["prio"]
        for rank, h in enumerate(rows[:PER_BACKEND_K], 1):
            rrf = (1.0 / (RRF_K + rank)) * (1.15 if prio <= 1 else 1.0)
            key = h["text"][:200].casefold()
            slot = fused.get(key)
            if slot is None:
                fused[key] = {"text": h["text"], "id": h.get("id", ""),
                              "rrf": rrf, "backends": [name],
                              "raw_score": h.get("score", 0.0),
                              "ts": h.get("ts", ""),
                              "meta": h.get("meta", {})}
            else:
                slot["rrf"] += rrf
                if name not in slot["backends"]:
                    slot["backends"].append(name)
                if not slot.get("id") and h.get("id"):
                    slot["id"] = h["id"]
    hits = sorted(fused.values(), key=lambda h: (-h["rrf"], -len(h["backends"])))
    max_rrf = hits[0]["rrf"] if hits else 1.0
    for h in hits:
        h["score"] = round(min(1.0, h["rrf"] / max_rrf), 3)
        h["rrf"] = round(h["rrf"], 5)
    hits = hits[:k]
    out = {"query": q, "hits": hits, "ok": ok, "errors": errors,
           "sec": round(time.time() - t0, 3)}
    _audit("recall", {"query": q[:120], "k": k},
           detail="ok=%d err=%d" % (len(ok), len(errors)))
    return out


# ------------------------------------------------------------- write
def write(text: str, tags: str = "", mtype: str = "chat",
          mirror: str = "") -> Dict[str, Any]:
    """Core engine mein durable write. Consent gate honest respect hota hai."""
    t = str(text or "").strip()
    if not t:
        return {"ok": False, "error": "khaali text"}
    try:
        from brain.memory_engine import memory_capture_allowed
        if not memory_capture_allowed():
            return {"ok": False, "error": "memory capture Hassan ne band kiya "
                    "hai (consent) — likha nahi gaya",
                    "consent_blocked": True}
    except Exception:
        pass  # consent check fail ho to core waise bhi likhega/rokega
    spec = BACKENDS["core"]
    try:
        inst = _instance("core")
        r = spec["write"](inst, t, tags)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": "core write fail: %s" % e}
    mirrors = []
    if str(mirror or "").strip():
        for name in [x.strip().casefold()
                     for x in str(mirror).split(",") if x.strip()]:
            if name not in ("letta-archival", "cognee"):
                mirrors.append({"backend": name, "ok": False,
                                "error": "mirror sirf letta-archival/cognee"})
                continue
            try:
                if name == "letta-archival":
                    _instance("letta").archival.insert(t, tags=[x.strip()
                        for x in tags.split(",") if x.strip()])
                else:
                    _instance("cognee").remember(t)
                mirrors.append({"backend": name, "ok": True})
            except Exception as e:  # noqa: BLE001
                mirrors.append({"backend": name, "ok": False,
                                "error": str(e)[:120]})
    _audit("write", {"len": len(t), "tags": tags[:60], "mirror": mirror[:60]})
    return {"ok": True, "id": r.get("id", ""), "mirrors": mirrors}


# ------------------------------------------------------------- status
def status() -> Dict[str, Any]:
    """Har backend ka health — koi chhupa nahi, error bhi dikhta hai."""
    rows = []
    for name in backend_names():
        spec = BACKENDS[name]
        row = {"backend": name, "prio": spec["prio"],
               "deletable": bool(spec["delete"])}
        try:
            st = spec["stats"](_instance(name))
            row["ok"] = True
            row["stats"] = _compact_stats(st)
        except Exception as e:  # noqa: BLE001
            row["ok"] = False
            row["error"] = "%s: %s" % (type(e).__name__, str(e)[:160])
        rows.append(row)
    return {"version": VERSION, "backends": rows,
            "ok": sum(1 for r in rows if r.get("ok")),
            "total": len(rows)}


def _compact_stats(st: Any) -> Any:
    """Stats ko chhota karo (dashboard-friendly)."""
    if isinstance(st, dict):
        out = {}
        for k, v in st.items():
            if isinstance(v, (int, float, bool, str)):
                out[k] = v
            elif isinstance(v, dict) and len(out) < 12:
                out[k] = {kk: vv for kk, vv in list(v.items())[:4]
                          if isinstance(vv, (int, float, str, bool))}
            if len(out) >= 14:
                break
        return out
    return {"raw": str(st)[:200]}


# ------------------------------------------------------------- forget
def forget_find(query: str, k: int = 8) -> Dict[str, Any]:
    """Delete ke candidates dhoondo (dry-run — kuch delete NAHI hota)."""
    r = recall(query, k=k, backends=[n for n in backend_names()
                                     if BACKENDS[n]["delete"]])
    cands = [{"backend": h["backends"][0], "id": h["id"], "text": h["text"]}
             for h in r["hits"] if h.get("id")]
    return {"query": r["query"], "candidates": cands, "note":
            "dry-run — delete ke liye confirm='yes' + backend + id chahiye"}


def forget_delete(backend: str, mid: str, confirm: str = "") -> Dict[str, Any]:
    """Ek backend se ek memory delete — sirf explicit confirm par."""
    b = str(backend or "").strip().casefold()
    m = str(mid or "").strip()
    if str(confirm or "").strip().casefold() not in ("yes", "confirm", "haan"):
        return {"ok": False, "error": "confirm chahiye ('yes' / 'confirm' / "
                "'haan') — ye destructive action hai", "needs_confirm": True}
    if b not in BACKENDS or not BACKENDS[b]["delete"]:
        return {"ok": False, "error": "backend '%s' delete support nahi karta"
                % b}
    if not m:
        return {"ok": False, "error": "memory id khaali"}
    try:
        BACKENDS[b]["delete"](_instance(b), m)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": "delete fail: %s" % e}
    _audit("forget", {"backend": b, "mid": m[:80]}, decision="confirmed")
    return {"ok": True, "backend": b, "id": m}


# ------------------------------------------------------------- views
def _recall_view(r: Dict[str, Any]) -> str:
    if not r["hits"]:
        note = r.get("note") or ""
        extra = ""
        if r["errors"]:
            extra = " (errors: " + ", ".join(
                e["backend"] for e in r["errors"][:4]) + ")"
        return "🧠 '%s' — kuch nahi mila%s%s" % (r["query"], note, extra)
    lines = ["🧠 RECALL '%s' — %d fused hits (%.2fs, ok=%d err=%d)" % (
        r["query"], len(r["hits"]), r.get("sec", 0), len(r["ok"]),
        len(r["errors"]))]
    for i, h in enumerate(r["hits"], 1):
        src = ",".join(h["backends"])
        lines.append("  %d. [%.2f · %s] %s" % (i, h["score"], src,
                                               h["text"][:140]))
    for e in r["errors"][:3]:
        lines.append("  ⚠ %s: %s" % (e["backend"], e["error"][:90]))
    return "\n".join(lines)


def _status_view() -> str:
    s = status()
    lines = ["🧠 MEMORY HUB v%s — %d/%d backends OK" % (VERSION, s["ok"],
                                                        s["total"])]
    for b in s["backends"]:
        if b.get("ok"):
            keys = list(b["stats"].items())[:3] if isinstance(b["stats"], dict) else []
            tail = " · ".join("%s=%s" % kv for kv in keys)
            lines.append("  ✓ %-18s %s" % (b["backend"], tail[:90]))
        else:
            lines.append("  ✗ %-18s %s" % (b["backend"], b.get("error", "")[:90]))
    return "\n".join(lines)


def check_view() -> str:
    try:
        return _status_view() + (
            "\n   bol: memoryhub recall <sawal> | memoryhub stats | "
            "memoryhub find <sawal> (delete dry-run)")
    except Exception as e:  # noqa: BLE001
        return "❌ memory hub: %s" % e


# ------------------------------------------------------------- tool
def tool_memory_hub(op: str = "check", query: str = "", text: str = "",
                    tags: str = "", mtype: str = "chat", mirror: str = "",
                    k: int = DEFAULT_K, backend: str = "", mid: str = "",
                    confirm: str = "") -> str:
    """Registry tool `memory_hub` — never raises."""
    o = str(op or "check").strip().casefold()
    q = str(query or "").strip()
    try:
        if o in ("check", "status", "health"):
            return check_view()
        if o == "stats":
            return json.dumps(status(), indent=2, ensure_ascii=False)
        if o in ("recall", "search", "yaad"):
            return _recall_view(recall(q or text, k=k))
        if o == "recall_json":
            return json.dumps(recall(q or text, k=k), indent=2,
                              ensure_ascii=False)
        if o in ("write", "remember"):
            r = write(text or q, tags=tags, mtype=mtype, mirror=mirror)
            if r.get("ok"):
                return ("✅ yaad rakh liya (id=%s)%s"
                        % (r.get("id") or "-",
                           " + mirrors: " + ", ".join(
                               m["backend"] for m in r["mirrors"] if m.get("ok"))
                           if r.get("mirrors") else ""))
            if r.get("consent_blocked"):
                return "🔒 " + r["error"]
            return "❌ " + r.get("error", "")
        if o in ("find", "forget_find"):
            r = forget_find(q, k=k)
            if not r["candidates"]:
                return "🧠 delete ke liye kuch nahi mila (sirf deletable " \
                       "backends: core)"
            lines = ["🗑 DELETE CANDIDATES (dry-run — kuch delete nahi hua):"]
            for c in r["candidates"]:
                lines.append("  - [%s] id=%s  %s" % (c["backend"], c["id"],
                                                     c["text"][:100]))
            lines.append("  (" + r["note"] + ")")
            return "\n".join(lines)
        if o in ("delete", "forget"):
            r = forget_delete(backend, mid, confirm)
            if r.get("ok"):
                return "🗑 [%s] id=%s delete ho gaya" % (r["backend"], r["id"])
            return "❌ " + r.get("error", "")
        return ("❓ unknown op '%s' — op: check | stats | recall | recall_json | "
                "write | find | delete" % o)
    except Exception as e:  # noqa: BLE001
        return "❌ memory hub error: %s" % e


_OPS = {"recall": "recall", "yaad": "recall", "search": "recall",
        "stats": "stats", "status": "check", "check": "check",
        "health": "check", "find": "find", "delete": "delete",
        "forget": "delete", "write": "write", "remember": "write"}


def handle_memory_hub_command(text: str, raw: str = "") -> str:
    """master_brain route: `memoryhub <op> ...` — bolne se hub khulta hai."""
    t = str(raw or text or "").strip()
    low = t.casefold()
    body = t
    for pfx in ("memory hub", "memoryhub", "memhub"):
        if low.startswith(pfx):
            body = t[len(pfx):].strip()
            break
    if not body:
        return check_view()
    first, _sep, rest = body.partition(" ")
    op = _OPS.get(first.casefold())
    arg = rest.strip()
    try:
        if op is None:
            return _recall_view(recall(body))
        if op == "check":
            return check_view()
        if op == "stats":
            return json.dumps(status(), indent=2, ensure_ascii=False)
        if op == "recall":
            return _recall_view(recall(arg))
        if op == "find":
            r = forget_find(arg)
            if not r["candidates"]:
                return "🧠 delete ke liye kuch nahi mila"
            return "\n".join(
                ["🗑 DELETE CANDIDATES (dry-run):"]
                + ["  - [%s] id=%s  %s" % (c["backend"], c["id"],
                                           c["text"][:100])
                   for c in r["candidates"]])
        if op == "write":
            txt, _s, tg = arg.partition("#")
            r = write(txt.strip(), tags=tg.strip())
            return "✅ yaad rakh liya" if r.get("ok") else "❌ " + r.get("error", "")
    except Exception as e:  # noqa: BLE001
        return "❌ memory hub: %s" % e
    return check_view()


__all__ = [
    "VERSION", "BACKENDS", "backend_names", "normalize_hits", "recall",
    "write", "status", "forget_find", "forget_delete", "reset_instances",
    "check_view", "tool_memory_hub", "handle_memory_hub_command",
    "state_path", "audit_path",
]


