"""
WAVE-15 — DASHBOARD EXTRAS (Area 12): LIVE VIEW + MEMORY EDITOR + PERMISSIONS
100% offline — sirf local files/state, koi LLM call nahi.
"""
import json
import os
import time

_BRAIN = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_BRAIN)
_MEMBANK = os.path.join(_ROOT, "memory-bank")

_LIVE_SOURCES = [
    ("SAFETY AUDIT", os.path.join(_BRAIN, "safety_audit.jsonl")),
    ("COMM INBOX", os.path.join(_BRAIN, "comm_inbox.json")),
    ("COMM DRAFTS", os.path.join(_BRAIN, "comm_drafts.json")),
    ("DESKTOP LOG", os.path.join(_BRAIN, "desktop.log")),
    ("ALWAYS-ON LOG", os.path.join(_ROOT, "always_on.log")),
    ("DASHBOARD ERR", os.path.join(_BRAIN, "dashboard_run_err.txt")),
]

_MAX_TAIL = 12
_MAX_LINE = 220
_MAX_VIEW = 40000
_MAX_SAVE = 512 * 1024


def _tail(path, n=_MAX_TAIL):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        return [ln.rstrip("\r\n")[:_MAX_LINE] for ln in lines[-n:]]
    except OSError:
        return None


def _is_stopped():
    try:
        from brain.stop_manager import stop_manager
        return stop_manager.is_stopped()
    except Exception:
        return False


def api_live():
    """Live view — agent ki recent activities, har source ka tail."""
    out = {"ok": True, "ts": time.strftime("%H:%M:%S"), "stopped": _is_stopped(),
           "sources": []}
    for label, path in _LIVE_SOURCES:
        lines = _tail(path)
        out["sources"].append({
            "label": label,
            "path": os.path.basename(path),
            "exists": lines is not None,
            "lines": lines or []})
    return out


def _safe_mem_path(name):
    """Sirf memory-bank/ ke andar — '..' aur absolute paths reject."""
    name = (name or "").strip().replace("\\", "/")
    if not name or name.startswith("/") or ":" in name:
        return None
    if ".." in name.split("/"):
        return None
    try:
        base = os.path.realpath(_MEMBANK)
        full = os.path.realpath(os.path.join(base, *name.split("/")))
        if os.path.commonpath([full, base]) != base:
            return None
        return full
    except (OSError, ValueError):
        return None


def api_memfile(name=None, do_list=False):
    if do_list or not name:
        files = []
        try:
            for dirpath, _dirs, fnames in os.walk(_MEMBANK):
                for fn in sorted(fnames):
                    if fn.endswith((".md", ".txt", ".json")):
                        full = os.path.join(dirpath, fn)
                        rel = os.path.relpath(full, _MEMBANK).replace("\\", "/")
                        st = os.stat(full)
                        files.append({"name": rel, "size": st.st_size,
                                      "mtime": time.strftime(
                                          "%Y-%m-%d %H:%M",
                                          time.localtime(st.st_mtime))})
        except OSError:
            pass
        return {"ok": True, "files": files}
    full = _safe_mem_path(name)
    if not full or not os.path.isfile(full):
        return {"ok": False, "error": "file not found / path not allowed"}
    try:
        with open(full, encoding="utf-8", errors="replace") as f:
            content = f.read(_MAX_VIEW + 1)
    except OSError as e:
        return {"ok": False, "error": str(e)[:200]}
    truncated = len(content) > _MAX_VIEW
    return {"ok": True, "name": name, "content": content[:_MAX_VIEW],
            "truncated": truncated}


def api_memfile_save(name, content):
    full = _safe_mem_path(name)
    if not full:
        return {"ok": False, "error": "path not allowed (memory-bank only)"}
    if not isinstance(content, str):
        return {"ok": False, "error": "content must be text"}
    if len(content) > _MAX_SAVE:
        return {"ok": False, "error": "file too large (512KB max)"}
    os.makedirs(os.path.dirname(full), exist_ok=True)
    backup = None
    if os.path.exists(full):
        backup = full + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
        try:
            os.replace(full, backup)
        except OSError:
            backup = None
    tmp = full + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    os.replace(tmp, full)
    return {"ok": True, "saved": name, "bytes": len(content),
            "backup": os.path.basename(backup) if backup else None}


def _sv(cmd):
    from brain.safety_vault import safety_vault_command
    return str(safety_vault_command(cmd))


def api_perms():
    auto_on = False
    try:
        from brain.approval_system import approval_system
        auto_on = bool(getattr(approval_system, "autonomous_mode", False))
    except Exception:
        pass
    return {"ok": True,
            "stopped": _is_stopped(),
            "autonomous": auto_on,
            "mukhtar": _sv("mukhtar status")[:600],
            "kill": _sv("vault kill status")[:300],
            "spend": _sv("spend report")[:900]}


def api_perms_action(action, payload):
    payload = payload or {}
    if action == "mukhtar":
        mode = str(payload.get("mode", "")).lower()
        if mode not in ("pro", "balanced", "assist"):
            return {"ok": False, "error": "mode must be pro|balanced|assist"}
        return {"ok": True, "text": _sv("mukhtar " + mode)[:600]}
    if action == "kill":
        on = bool(payload.get("on"))
        return {"ok": True, "text": _sv("vault kill on" if on else "vault kill off")[:400]}
    if action == "autonomous":
        try:
            from brain.approval_system import approval_system
            on = bool(payload.get("on"))
            state = approval_system.enable_autonomous_mode(on)
            return {
                "ok": True,
                "autonomous": state,
                "text": ("⚡ Autonomous L5 (Khod-Mokhtar) ON — no approval prompts"
                         if state else "🛡️ Autonomous L5 OFF — manual approvals active"),
            }
        except Exception as e:
            return {"ok": False, "error": str(e)[:200]}
    return {"ok": False, "error": "unknown action"}


# ============================================================
# WAVE-16 — LIVE ACTION (backend 60s ticker) + MEMORY DB + SHOTS
# ============================================================
import re as _re

_SHOTS_DIR = os.path.join(_ROOT, "browser_profile", "screenshots")
_SHOT_NAME_RE = _re.compile(r"^[A-Za-z0-9_-]+\.(png|jpe?g|webp)$")


def _latest_shot():
    """Screenshots dir ki naye-est image (naam, mtime) ya None."""
    try:
        best = None
        for fn in os.listdir(_SHOTS_DIR):
            if not _SHOT_NAME_RE.match(fn):
                continue
            p = os.path.join(_SHOTS_DIR, fn)
            mt = os.path.getmtime(p)
            if best is None or mt > best[1]:
                best = (fn, mt)
        return best
    except OSError:
        return None


def api_shot_take(name="dash_live", _before=None):
    """Browser screenshot → JSON {url}. Browser band ho to ok False (raw
    error neeche). (_before = prior newest mtime, test inject ke liye)"""
    raw = ""
    url_ret = None
    try:
        import time as _time
        if _before is None:
            _before = (_latest_shot() or (None, 0))[1]
        from brain.browser_layer import browser_engine
        raw = str(browser_engine.screenshot(name or "dash_live"))
        best = _latest_shot()
        if best and best[1] > float(_before or 0):
            url_ret = "/ui-live/" + best[0]
    except Exception as e:
        _sf_log(__file__, 0, e)
        raw = str(e)
    return {"ok": bool(url_ret), "url": url_ret,
            "raw": raw[:160] if raw else "screenshot nahi bana"}


def api_shot_latest():
    """Abhi ki latest screenshot ka URL (without naye shot)."""
    try:
        best = _latest_shot()
        if best:
            return {"ok": True, "url": "/ui-live/" + best[0],
                    "mtime": best[1]}
    except Exception as e:
        _sf_log(__file__, 0, e)
    return {"ok": False, "url": None}


def api_live():
    """v1.1: log-tails + LIVE ACTION (60s ticker) + backend heartbeat."""
    out = {"ok": True, "ts": time.strftime("%H:%M:%S"), "stopped": _is_stopped(),
           "sources": [], "action": None, "progress": [], "backend": {}}
    for label, path in _LIVE_SOURCES:
        lines = _tail(path)
        out["sources"].append({
            "label": label,
            "path": os.path.basename(path),
            "exists": lines is not None,
            "lines": lines or []})
    try:
        from brain.backend_agent import (PROGRESS_TICK, _progress_peek,
                                         progress_snapshot)
        entries = _progress_peek(8)
        out["progress"] = entries
        if entries:
            latest = entries[-1]
            out["action"] = (f"{latest.get('title', '?')} — "
                             f"step {latest.get('step', '?')}/"
                             f"{latest.get('max', '?')}: "
                             f"{latest.get('last', '')}")
    except Exception as e:
        _sf_log(__file__, 0, e)
    try:
        from brain.backend_agent import agent_manager
        tasks = getattr(agent_manager, "tasks", {}) or {}
        out["backend"] = {
            "running": sum(1 for t in tasks.values()
                           if t.get("status") == "running"),
            "queued": sum(1 for t in tasks.values()
                          if t.get("status") == "queued")}
    except Exception as e:
        _sf_log(__file__, 0, e)
    return out


def api_mem_records(q="", n=20):
    """Memory DB (SQLite lifetime) ke records — dashboard editor list."""
    n = max(1, min(50, int(n or 20)))
    try:
        from brain.memory_engine import memory_engine
        if str(q or "").strip():
            recs = memory_engine.recall(str(q).strip(), max(n, 10))
        else:
            recs = memory_engine.recent(n)
        if isinstance(recs, dict):
            recs = recs.get("records") or []
        out = []
        for r in (recs or [])[:n]:
            if not isinstance(r, dict):
                continue
            out.append({
                "id": str(r.get("id", ""))[:40],
                "ts": str(r.get("ts", ""))[:19],
                "role": str(r.get("role", ""))[:20],
                "type": str(r.get("mtype", r.get("type", "")))[:20],
                "owner": str(r.get("owner", ""))[:40],
                "importance": r.get("importance", ""),
                "confidence": r.get("confidence", ""),
                "content": str(r.get("content", ""))[:400]})
        return {"ok": True, "records": out}
    except Exception as e:
        _sf_log(__file__, 0, e)
        return {"ok": False, "error": str(e)[:200]}


def api_mem_record_edit(mid, content):
    try:
        from brain.memory_engine import memory_engine
        ok, msg = memory_engine.edit_memory(str(mid), str(content))
        return {"ok": bool(ok), "text": str(msg)[:200]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


def api_mem_record_delete(mid):
    try:
        from brain.memory_engine import memory_engine
        ok, msg = memory_engine.delete_memory(str(mid))
        return {"ok": bool(ok), "text": str(msg)[:200]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


def api_mem_record_conf(mid, value):
    try:
        from brain.memory_engine import memory_engine
        ok, msg = memory_engine.set_confidence(str(mid), float(value))
        return {"ok": bool(ok), "text": str(msg)[:200]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


# ============================================================
# EMPIRE COMMAND CENTER — TOOLS CATALOG + OVERVIEW (100% OFFLINE)
# ============================================================
_TOOLS_CACHE = {"ts": 0.0, "data": None}
_TOOLS_CACHE_TTL = 60.0


def _build_tools_index():
    """Build and cache a lightweight searchable catalog from brain.tool_registry."""
    now = time.time()
    if _TOOLS_CACHE["data"] and now - _TOOLS_CACHE["ts"] < _TOOLS_CACHE_TTL:
        return _TOOLS_CACHE["data"]

    from brain.tool_registry import TOOLS, _CATEGORIES

    tool_to_cat = {}
    cat_counts = {}
    for cat_name, names in (_CATEGORIES or {}).items():
        valid = [n for n in names if n in TOOLS]
        if valid:
            cat_counts[str(cat_name)] = len(valid)
            for n in valid:
                tool_to_cat.setdefault(n, str(cat_name))

    items = []
    uncat = 0
    for name, spec in TOOLS.items():
        if not isinstance(spec, dict):
            continue
        cat = tool_to_cat.get(name, "Specialized / Repo Adapters")
        if cat == "Specialized / Repo Adapters":
            uncat += 1
        items.append({
            "name": str(name),
            "desc": str(spec.get("desc", ""))[:180],
            "params": [str(p) for p in (spec.get("params") or [])[:8]],
            "category": cat,
        })
    if uncat:
        cat_counts["Specialized / Repo Adapters"] = uncat

    index = {
        "total": len(TOOLS),
        "categories": dict(sorted(cat_counts.items(), key=lambda kv: -kv[1])),
        "items": items,
    }
    _TOOLS_CACHE.update(ts=now, data=index)
    return index


def api_tools_catalog(q="", cat="", limit=60):
    """Search/filter registered OKTIMAS tools safely without executing any."""
    try:
        limit = max(1, min(150, int(limit or 60)))
    except (TypeError, ValueError):
        limit = 60
    q_low = str(q or "").strip().lower()
    cat_filter = str(cat or "").strip()
    try:
        index = _build_tools_index()
        matches = []
        for item in index["items"]:
            if cat_filter and item["category"] != cat_filter:
                continue
            if q_low and (q_low not in item["name"].lower()
                          and q_low not in item["desc"].lower()):
                continue
            matches.append(item)
        return {
            "ok": True,
            "total": index["total"],
            "filtered": len(matches),
            "categories": index["categories"],
            "tools": matches[:limit],
        }
    except Exception as e:
        _sf_log(__file__, 0, e)
        return {"ok": False, "error": str(e)[:200]}


def api_empire_overview():
    """Fast C-suite KPI summary for header badges & Empire hub."""
    import sys as _sys
    auto_on = False
    try:
        from brain.approval_system import approval_system
        auto_on = bool(getattr(approval_system, "autonomous_mode", False))
    except Exception:
        pass

    tools_total = None
    reg_mod = _sys.modules.get("brain.tool_registry")
    if reg_mod is not None and isinstance(getattr(reg_mod, "TOOLS", None), dict):
        tools_total = len(reg_mod.TOOLS)
    elif _TOOLS_CACHE["data"]:
        tools_total = _TOOLS_CACHE["data"]["total"]

    llm_providers = 0
    try:
        from brain.key_manager import key_manager
        keys = getattr(key_manager, "keys", None) or getattr(key_manager, "_keys", None)
        if isinstance(keys, dict):
            llm_providers = sum(1 for v in keys.values() if v)
    except Exception:
        pass

    projects_count = 0
    proj_dir = os.path.join(_ROOT, "projects")
    try:
        if os.path.isdir(proj_dir):
            projects_count = sum(
                1 for d in os.listdir(proj_dir)
                if os.path.isdir(os.path.join(proj_dir, d))
            )
    except OSError:
        pass

    social_queued = 0
    social_file = os.path.join(_BRAIN, "social_queue.json")
    try:
        if os.path.isfile(social_file):
            with open(social_file, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                social_queued = sum(
                    1 for p in data if isinstance(p, dict) and p.get("status") == "queued"
                )
    except Exception:
        pass

    return {
        "ok": True,
        "ts": time.strftime("%H:%M:%S"),
        "autonomous": auto_on,
        "stopped": _is_stopped(),
        "tools_total": tools_total,
        "llm_providers": llm_providers,
        "projects_count": projects_count,
        "social_queued": social_queued,
    }
