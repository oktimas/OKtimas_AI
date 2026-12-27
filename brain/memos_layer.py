"""MemOS Layer v1.0 — brain/memos_layer.py

Feature adopted: MemTensor/MemOS (**Apache-2.0**, LICENSE verbatim +
ORIGIN.md in `external/memos/`). MemOS = Memory Operating System for LLM
agents: unified add/search/edit/delete API, multi-cube knowledge bases with
isolation + controlled sharing, async ingestion via MemScheduler, memory
feedback/correction, tiered memory (L1 traces / L2 policies / L3 world model),
multi-modal records (text / image / tool trace / persona).

Native house port (stdlib-only, offline, no API key, no Neo4j/Qdrant):

  * Cubes        — create/list/inspect; owner + visibility + read/write scopes
  * add()        — messages -> memories; sync or queued (async_mode)
  * search()     — hybrid BM25 + TF-IDF + graph across readable cubes
  * edit()/delete()/feedback() — correction never duplicates
  * scheduler    — enqueue / drain / stats (memos MemScheduler pattern)
  * tiers        — L1 trace / L2 policy / L3 world model
  * modalities   — text / image / tool_trace / persona
  * audit        — redacted super_guard.AuditLog reuse

Commands (`memos ...`): check | stats | cubes | create_cube <name> [owner]
| add <text> [cube_id] [--modality M] [--async] | search <query> [cube_id] [k]
| edit <id> <new-text> | feedback <id> <text> | forget <id> confirm=yes
| schedule | drain | context <query> [cube_id] | export | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/MemTensor/MemOS"
LICENSE = "Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "memos_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "memos_audit.jsonl"

MAX_TEXT = 100_000
MAX_MEMORIES = 10_000
MODALITIES = ("text", "image", "tool_trace", "persona")
TIERS = ("L1", "L2", "L3")

_USAGE = ("memos: check | stats | cubes | create_cube <name> [owner] | "
          "add <text> [cube_id] [--modality M] [--async] | "
          "search <query> [cube_id] [k] | edit <id> <new-text> | "
          "feedback <id> <text> | forget <id> confirm=yes | schedule | "
          "drain | context <query> [cube_id] | export | audit [n]")

_POLICY_CUES = re.compile(r"^(always|never|do not|must|should|use)\b", re.I)
_WORLD_CUES = re.compile(r"\b(is|are|was|were|born in|works at|prefers|location)\b", re.I)


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMOS_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMOS_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_seq": 1, "cubes": {}, "memories": {},
            "queue": [], "feedback": []}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="memos", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _slug(name: str, default: str = "default") -> str:
    v = re.sub(r"[^\w\-]+", "_", str(name or "").strip().casefold()).strip("_")
    if not v or ".." in v:
        return default
    return v[:64]


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _jaccard(a: List[str], b: List[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _tier(text: str) -> str:
    if _POLICY_CUES.search(str(text or "").strip()):
        return "L2"
    if _WORLD_CUES.search(str(text or "")):
        return "L3"
    return "L1"


@dataclass
class Cube:
    """A memory cube: isolated knowledge base with owner + visibility."""
    cube_id: str
    name: str
    owner: str = "default"
    visibility: str = "private"  # private | shared | public
    created: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {"cube_id": self.cube_id, "name": self.name, "owner": self.owner,
                "visibility": self.visibility, "created": self.created}


class MemOS:
    """Unified memory OS — add / search / edit / delete / feedback / cubes."""

    def __init__(self, user_id: str = "default") -> None:
        self.user_id = _slug(user_id)

    # -- cubes ----------------------------------------------------------
    def create_cube(self, name: str, owner: str = "",
                    cube_id: str = "", visibility: str = "private") -> Dict[str, Any]:
        s = _load()
        cid = _slug(cube_id or name, "cube")
        if cid in s["cubes"]:
            return {"ok": False, "error": "cube already exists"}
        vis = str(visibility or "private").casefold()
        if vis not in ("private", "shared", "public"):
            vis = "private"
        cube = Cube(cube_id=cid, name=str(name or cid)[:120],
                    owner=_slug(owner or self.user_id), visibility=vis)
        s["cubes"][cid] = cube.to_dict()
        s["cubes"][cid]["items"] = []
        _save(s)
        _audit("create_cube", {"cube_id": cid, "owner": cube.owner, "visibility": vis})
        return {"ok": True, **cube.to_dict()}

    def list_cubes(self, user_id: str = "") -> List[Dict[str, Any]]:
        s = _load()
        uid = _slug(user_id or self.user_id)
        return [c for c in s["cubes"].values()
                if c.get("owner") == uid or c.get("visibility") in ("shared", "public")]

    def cube_info(self, cube_id: str) -> Dict[str, Any]:
        s = _load()
        c = s["cubes"].get(_slug(cube_id))
        if not c:
            return {"ok": False, "error": "unknown cube"}
        return {"ok": True, **c, "items": len(c.get("items", []))}

    def _resolve_write_cubes(self, s: Dict[str, Any], user_id: str,
                             cube_ids: Optional[Iterable[str]]) -> List[str]:
        uid = _slug(user_id or self.user_id)
        if cube_ids:
            out = []
            for cid in cube_ids:
                c = s["cubes"].get(_slug(cid))
                if not c:
                    continue
                if c.get("owner") != uid and c.get("visibility") != "shared":
                    continue  # isolation + controlled sharing
                out.append(_slug(cid))
            return out
        return [cid for cid, c in s["cubes"].items() if c.get("owner") == uid]

    def _resolve_read_cubes(self, s: Dict[str, Any], user_id: str,
                            cube_ids: Optional[Iterable[str]]) -> List[str]:
        uid = _slug(user_id or self.user_id)
        if cube_ids:
            return [_slug(c) for c in cube_ids if _slug(c) in s["cubes"]]
        return [cid for cid, c in s["cubes"].items()
                if c.get("owner") == uid or c.get("visibility") in ("shared", "public")]

    # -- add / scheduler ------------------------------------------------
    def add(self, messages: Any, cube_ids: Optional[Iterable[str]] = None,
            user_id: str = "", async_mode: str = "sync",
            modality: str = "text") -> Dict[str, Any]:
        payload = {"messages": messages, "cube_ids": list(cube_ids or []),
                   "user_id": _slug(user_id or self.user_id),
                   "modality": str(modality or "text").casefold()}
        if str(async_mode).casefold() in ("async", "queue", "defer"):
            s = _load()
            jid = "j%08x" % int(s["next_seq"])
            s["next_seq"] += 1
            s["queue"].append({"id": jid, "op": "add", "payload": payload,
                               "ts": time.time()})
            _save(s)
            _audit("schedule_add", {"job": jid})
            return {"ok": True, "scheduled": True, "job": jid,
                    "queue_size": len(s["queue"])}
        return self._ingest(payload)

    def _ingest(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        s = _load()
        uid = payload.get("user_id", self.user_id)
        cubes = self._resolve_write_cubes(s, uid, payload.get("cube_ids"))
        if not cubes:
            # auto-create a personal cube, like MemOS local plugin
            cid = "cube_" + uid
            if cid not in s["cubes"]:
                s["cubes"][cid] = Cube(cid, "Personal memory", uid, "private").to_dict()
                s["cubes"][cid]["items"] = []
                cubes = [cid]
        messages = payload.get("messages")
        if isinstance(messages, str):
            messages = [{"role": "user", "content": messages}]
        if not isinstance(messages, list):
            return {"ok": False, "error": "messages must be str or list"}
        modality = payload.get("modality", "text")
        if modality not in MODALITIES:
            modality = "text"
        created, skipped = [], 0
        for msg in messages:
            content = str(msg.get("content", "")) if isinstance(msg, dict) else str(msg)
            content = content.strip()
            if len(content) < 3 or len(content) > MAX_TEXT:
                skipped += 1
                continue
            toks = _tokens(content)
            # dedupe inside target cubes
            dup = False
            for mid in [i for c in cubes for i in s["cubes"][c].get("items", [])]:
                m = s["memories"].get(mid)
                if m and _jaccard(toks, m.get("tokens", [])) >= 0.9:
                    m["uses"] = int(m.get("uses", 0)) + 1
                    m["updated"] = time.time()
                    dup = True
                    break
            if dup:
                continue
            if len(s["memories"]) >= MAX_MEMORIES:
                skipped += 1
                continue
            mid = uuid.uuid4().hex
            s["memories"][mid] = {
                "id": mid, "cube_id": cubes[0], "cubes": cubes,
                "owner": uid, "user_id": uid, "text": content,
                "role": str(msg.get("role", "user")) if isinstance(msg, dict) else "user",
                "modality": modality, "tier": _tier(content),
                "tokens": toks, "uses": 0, "source": "add",
                "created": time.time(), "updated": time.time(),
            }
            for cid in cubes:
                s["cubes"][cid].setdefault("items", []).append(mid)
            created.append(mid)
        _save(s)
        _audit("add", {"user": uid, "cubes": cubes, "created": len(created),
                       "skipped": skipped})
        return {"ok": True, "created": len(created), "skipped": skipped,
                "ids": created, "cubes": cubes}

    def drain(self, limit: int = 50) -> Dict[str, Any]:
        """MemScheduler: run queued ingest jobs."""
        s = _load()
        jobs = s["queue"][:max(1, min(int(limit), 200))]
        done, failed = 0, 0
        for job in jobs:
            try:
                r = self._ingest(job.get("payload", {}) or {})
                if r.get("ok"):
                    done += 1
                else:
                    failed += 1
            except Exception:
                failed += 1
        s = _load()
        s["queue"] = s["queue"][len(jobs):]
        _save(s)
        _audit("drain", {"ran": len(jobs), "done": done, "failed": failed})
        return {"ok": True, "ran": len(jobs), "done": done, "failed": failed,
                "remaining": len(s["queue"])}

    def scheduler_stats(self) -> Dict[str, Any]:
        s = _load()
        return {"queued": len(s["queue"]),
                "jobs": [{"id": j.get("id"), "op": j.get("op"), "ts": j.get("ts")}
                         for j in s["queue"][:20]]}

    # -- retrieval ------------------------------------------------------
    def search(self, query: str, cube_ids: Optional[Iterable[str]] = None,
               user_id: str = "", limit: int = 5) -> List[Dict[str, Any]]:
        from brain.langmem_memory import _score_rows
        s = _load()
        cubes = self._resolve_read_cubes(s, user_id or self.user_id, cube_ids)
        ids = [i for cid in cubes for i in s["cubes"].get(cid, {}).get("items", [])]
        rows = [s["memories"][i] for i in dict.fromkeys(ids) if i in s["memories"]]
        out = _score_rows(query, rows)[:max(1, min(int(limit), 50))]
        for r in out:
            r["cube_id"] = r.get("cube_id", "")
            r["tier"] = r.get("tier", "L1")
        return out

    def context(self, query: str, cube_ids: Optional[Iterable[str]] = None,
                user_id: str = "", limit: int = 4) -> str:
        rows = self.search(query, cube_ids, user_id, limit)
        if not rows:
            return ""
        lines = ["MEMOS MEMORY CONTEXT:"]
        for r in rows:
            lines.append(f"  [{r['id'][:12]}|{r.get('tier')}|{r.get('cube_id')}|"
                         f"{r['score']}] {r['text'][:180]}")
        return "\n".join(lines)

    # -- edit / feedback / delete ---------------------------------------
    def edit(self, mid: str, new_text: str, user_id: str = "") -> Dict[str, Any]:
        s = _load()
        m = s["memories"].get(str(mid))
        if not m:
            return {"ok": False, "error": "unknown memory id"}
        uid = _slug(user_id or self.user_id)
        if m.get("owner") != uid:
            return {"ok": False, "error": "memory belongs to another user"}
        text = str(new_text or "").strip()
        if len(text) < 3:
            return {"ok": False, "error": "text too short"}
        m["text"] = text
        m["tokens"] = _tokens(text)
        m["tier"] = _tier(text)
        m["updated"] = time.time()
        _save(s)
        _audit("edit", {"id": mid, "chars": len(text)}, "memory corrected")
        return {"ok": True, "id": mid, "op": "edit"}

    def feedback(self, mid: str, feedback_text: str,
                 user_id: str = "") -> Dict[str, Any]:
        """Natural-language feedback -> correction / supplement / replace."""
        s = _load()
        m = s["memories"].get(str(mid))
        if not m:
            return {"ok": False, "error": "unknown memory id"}
        fb = str(feedback_text or "").strip()
        if len(fb) < 3:
            return {"ok": False, "error": "feedback too short"}
        s["feedback"].append({"id": mid, "text": fb[:2000], "ts": time.time()})
        action = "supplement"
        if re.search(r"\b(replace|instead|not|wrong|incorrect|actually)\b", fb, re.I):
            action = "replace"
            m["text"] = fb[:MAX_TEXT]
            m["tokens"] = _tokens(m["text"])
            m["tier"] = _tier(m["text"])
        else:
            m["text"] = (str(m.get("text", "")) + " | " + fb)[:MAX_TEXT]
            m["tokens"] = _tokens(m["text"])
        m["updated"] = time.time()
        _save(s)
        _audit("feedback", {"id": mid, "action": action}, "memory refined")
        return {"ok": True, "id": mid, "action": action}

    def delete(self, mid: str, confirm: str = "") -> Dict[str, Any]:
        s = _load()
        m = s["memories"].get(str(mid))
        if not m:
            return {"ok": False, "error": "unknown memory id"}
        if str(confirm).casefold() not in ("yes", "confirm", "haan"):
            return {"ok": False, "dry_run": True, "id": mid,
                    "hint": 'confirm="yes" se delete karein'}
        s["memories"].pop(str(mid), None)
        for c in s["cubes"].values():
            c["items"] = [i for i in c.get("items", []) if i != mid]
        _save(s)
        _audit("delete", {"id": mid}, "memory removed")
        return {"ok": True, "id": mid, "deleted": True}

    # -- stats ----------------------------------------------------------
    def stats(self) -> Dict[str, Any]:
        s = _load()
        tiers: Dict[str, int] = {}
        modalities: Dict[str, int] = {}
        for m in s["memories"].values():
            tiers[m.get("tier", "L1")] = tiers.get(m.get("tier", "L1"), 0) + 1
            modalities[m.get("modality", "text")] = modalities.get(m.get("modality", "text"), 0) + 1
        return {"version": VERSION, "license": LICENSE, "source": SOURCE,
                "cubes": len(s["cubes"]), "memories": len(s["memories"]),
                "queued": len(s["queue"]), "feedback": len(s["feedback"]),
                "tiers": tiers, "modalities": modalities,
                "state": str(state_path())}

    def export(self, limit: int = 200) -> Dict[str, Any]:
        s = _load()
        return {"cubes": list(s["cubes"].values())[:limit],
                "memories": list(s["memories"].values())[:limit],
                "queue": s["queue"][:limit]}


def check_view() -> str:
    g = MemOS().stats()
    return (f"🧠 MEMOS {VERSION} [{LICENSE}]\n"
            f"   cubes={g['cubes']} memories={g['memories']} "
            f"queued={g['queued']} tiers={g['tiers']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def tool_memos(op: str = "check", text: str = "", cube_id: str = "",
               user_id: str = "", query: str = "", limit: int = 5,
               memory_id: str = "", modality: str = "text",
               confirm: str = "") -> str:
    """Registry tool `memos` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        mos = MemOS(user_id or "default")
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(mos.stats(), indent=2, ensure_ascii=False)
        if o == "cubes":
            return json.dumps(mos.list_cubes(user_id), indent=2, ensure_ascii=False)
        if o == "create_cube":
            r = mos.create_cube(text, user_id or "default")
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "cube":
            return json.dumps(mos.cube_info(cube_id), indent=2, ensure_ascii=False)
        if o == "add":
            r = mos.add(text, [cube_id] if cube_id else None, user_id,
                        "async" if "async" in str(text).casefold() else "sync", modality)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "search":
            rows = mos.search(query or text, [cube_id] if cube_id else None,
                              user_id, limit)
            if not rows:
                return "🧠 memos search: koi match nahi"
            return "\n".join(f"  • [{r['id'][:12]}|{r.get('tier')}|{r['score']}] "
                             f"{r['text'][:140]}" for r in rows)
        if o == "context":
            return mos.context(query or text, [cube_id] if cube_id else None,
                               user_id, limit) or "🧠 memos context: khaali"
        if o == "edit":
            r = mos.edit(memory_id, text, user_id)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "feedback":
            r = mos.feedback(memory_id, text, user_id)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "forget" or o == "delete":
            r = mos.delete(memory_id, confirm)
            return json.dumps(r, indent=2, ensure_ascii=False)
        if o == "schedule":
            return json.dumps(mos.scheduler_stats(), indent=2, ensure_ascii=False)
        if o == "drain":
            return "✅ " + json.dumps(mos.drain(limit), ensure_ascii=False)
        if o == "export":
            return json.dumps(mos.export(limit), indent=2, ensure_ascii=False)[:12000]
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ memos %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_memos_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "memos":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_memos("stats")
    if sub == "cubes":
        return tool_memos("cubes", user_id=rest)
    if sub == "create_cube":
        return tool_memos("create_cube", text=rest, user_id=extra or "default")
    if sub == "cube":
        return tool_memos("cube", cube_id=rest)
    if sub == "add":
        # `memos add <text> [--cube CID] [--user UID] [--modality M] [--async]`
        split = t.split(maxsplit=2)
        full = split[2].strip() if len(split) > 2 else ""
        c_opt = re.search(r"\s--cube\s+(\S+)", full)
        u_opt = re.search(r"\s--user\s+(\S+)", full)
        md_opt = re.search(r"\s--modality\s+(\S+)", full)
        is_async = "--async" in full
        cid = c_opt.group(1) if c_opt else ""
        uid = u_opt.group(1) if u_opt else "default"
        modality = md_opt.group(1) if md_opt else "text"
        content = re.sub(r"\s--(?:cube|user|modality)\s+\S+", "", full)
        content = content.replace("--async", "").strip()
        if is_async:
            r = MemOS(uid).add(content, [cid] if cid else None,
                                 uid, "async", modality)
            return "✅ " + json.dumps(r, ensure_ascii=False)
        return tool_memos("add", text=content, cube_id=cid, user_id=uid,
                          modality=modality)
    if sub == "search":
        return tool_memos("search", query=rest, cube_id=extra,
                          limit=int(more) if more.isdigit() else 5)
    if sub == "context":
        return tool_memos("context", query=rest, cube_id=extra)
    if sub == "edit":
        return tool_memos("edit", memory_id=rest, text=extra)
    if sub == "feedback":
        return tool_memos("feedback", memory_id=rest, text=extra)
    if sub == "forget":
        return tool_memos("forget", memory_id=rest,
                          confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "schedule":
        return tool_memos("schedule")
    if sub == "drain":
        return tool_memos("drain", limit=int(rest) if rest.isdigit() else 50)
    if sub == "export":
        return tool_memos("export")
    if sub == "audit":
        return tool_memos("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
