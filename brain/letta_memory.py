"""Letta Memory Layer v1.0 — brain/letta_memory.py

Feature adopted: letta-ai/letta (**Apache-2.0**, LICENSE verbatim +
ORIGIN.md in `external/letta/`). Letta = MemGPT ka production form:
agent ke paas **tiered memory** hoti hai, aur wo khud usay edit karta hai.

Teen tiers (house implementation, stdlib-only, offline-testable):

  1. CORE memory      — chhote, labelled blocks (persona / human / project)
                        jo hamesha context mein rehte hain. Character limit
                        hard-enforced. Agent khud append/replace karta hai.
  2. RECALL memory    — poora message buffer, searchable + paginated
                        (Letta ka `conversation_search` pattern).
  3. ARCHIVAL memory  — unbounded long-term store, semantic-ish search
                        (`archival_memory_insert` / `archival_memory_search`).

Plus:
  - **consolidation / sleep-time pass** — core block bhar jaye to purana
    hissa archival mein move hota hai (summarizer injectable).
  - **block history** — har core edit ka before/after JSONL (auditable).
  - **redacted audit** — super_guard.AuditLog reuse.
  - privacy: sab kuch local (brain/data/), koi network call nahi.

Existing `brain/memory/` store (6 types, bi-temporal, permissions) ko
REUSE karte hain — archival usi tested SQLite store par baithta hai,
naya duplicate DB nahi banaya.

Commands (`letta ...` — master_brain route + tool #241 `letta`):
    letta check | blocks | get <label> | history [n]
    letta append <label> <text> | replace <label> |old|new| | set <label> <text>
    letta recall [n] | search <query> [page]
    letta archive add <text> | archive search <query>
    letta consolidate
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_CORE_DEFAULT = _DATA_DIR / "letta_core.json"
_HISTORY_DEFAULT = _DATA_DIR / "letta_core_history.jsonl"
_RECALL_DEFAULT = _DATA_DIR / "letta_recall.jsonl"
_ARCHIVAL_DEFAULT = _DATA_DIR / "letta_archival.db"
_AUDIT_DEFAULT = _DATA_DIR / "letta_audit.jsonl"

DEFAULT_BLOCK_LIMIT = 2000
RECALL_KEEP = 2000
HISTORY_KEEP = 1000

# open archival stores (SQLite handles) — close_all() tests/shutdown ke liye
_OPEN_STORES: List[Any] = []


def close_all() -> int:
    """Har open archival store band karo (Windows file-lock safe)."""
    closed = 0
    for st in list(_OPEN_STORES):
        try:
            st.close()
            closed += 1
        except Exception:
            pass
        if st in _OPEN_STORES:
            _OPEN_STORES.remove(st)
    return closed

DEFAULT_BLOCKS = {
    "persona": ("Main OKTIMAS hoon — Hassan ka dost aur Chief Empire Engineer.",
                1500),
    "human": ("Hassan Ali — 13-14 saal, Roman Urdu + English, chhote aur "
              "seedhe jawab pasand.", 1500),
    "project": ("OKTIMAS AI agent — local-first, safety-first, 252 tools.",
                1500),
}


class BlockError(Exception):
    """Memory-block failure with machine-readable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── paths / env ──────────────────────────────────────────────────────
def core_path() -> Path:
    p = os.environ.get("OKTIMAS_LETTA_CORE")
    return Path(p) if p else _CORE_DEFAULT


def history_path() -> Path:
    p = os.environ.get("OKTIMAS_LETTA_HISTORY")
    return Path(p) if p else _HISTORY_DEFAULT


def recall_path() -> Path:
    p = os.environ.get("OKTIMAS_LETTA_RECALL")
    return Path(p) if p else _RECALL_DEFAULT


def archival_path() -> Path:
    p = os.environ.get("OKTIMAS_LETTA_ARCHIVAL_DB")
    return Path(p) if p else _ARCHIVAL_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LETTA_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    """super_guard.AuditLog reuse — fail NEVER breaks memory ops."""
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="letta", arguments=dict(args),
            decision="ok" if status in ("ok", "success", "consolidated")
            else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="letta-memory")
    except Exception:
        pass


def _append_jsonl(path: Path, row: Dict[str, Any], keep: int) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        lines = path.read_text(encoding="utf-8",
                               errors="replace").splitlines()
        if len(lines) > keep:
            path.write_text("\n".join(lines[-keep:]) + "\n", encoding="utf-8")
    except Exception:
        pass        # history failure never breaks the operation


def _read_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8",
                              errors="replace").splitlines():
        try:
            rows.append(json.loads(raw))
        except Exception:
            continue
    return rows


# ── core memory ──────────────────────────────────────────────────────
@dataclass
class MemoryBlock:
    label: str
    value: str = ""
    limit: int = DEFAULT_BLOCK_LIMIT
    description: str = ""

    @property
    def used(self) -> int:
        return len(self.value or "")

    @property
    def remaining(self) -> int:
        return max(0, int(self.limit) - self.used)

    @property
    def is_full(self) -> bool:
        return self.used >= int(self.limit)

    @property
    def fill_ratio(self) -> float:
        return round(self.used / max(1, int(self.limit)), 3)

    def to_dict(self) -> Dict[str, Any]:
        return {"label": self.label, "value": self.value,
                "limit": int(self.limit), "description": self.description}


class CoreMemory:
    """Character-limited, self-editable in-context blocks (Letta core)."""

    def __init__(self, path: Optional[Path] = None,
                 history: Optional[Path] = None):
        self.path = Path(path) if path else core_path()
        self.history = Path(history) if history else history_path()
        self._blocks: Dict[str, MemoryBlock] = {}
        self._loaded = False

    # -- persistence
    def load(self, force: bool = False) -> "CoreMemory":
        if self._loaded and not force:
            return self
        blocks: Dict[str, MemoryBlock] = {}
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:
                data = {}
            raw = (data or {}).get("blocks") or {}
            for label, meta in raw.items():
                if not isinstance(meta, dict):
                    continue
                blocks[str(label)] = MemoryBlock(
                    label=str(label),
                    value=str(meta.get("value") or ""),
                    limit=int(meta.get("limit") or DEFAULT_BLOCK_LIMIT),
                    description=str(meta.get("description") or ""))
        for label, (value, limit) in DEFAULT_BLOCKS.items():
            blocks.setdefault(label, MemoryBlock(label=label, value=value,
                                                 limit=limit,
                                                 description="default"))
        self._blocks = blocks
        self._loaded = True
        return self

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": VERSION, "updated": _now(),
                   "blocks": {k: v.to_dict() for k, v in
                              self._blocks.items()}}
        self.path.write_text(json.dumps(payload, indent=2,
                                        ensure_ascii=False),
                             encoding="utf-8")

    # -- read
    def labels(self) -> List[str]:
        self.load()
        return sorted(self._blocks)

    def get(self, label: str) -> MemoryBlock:
        self.load()
        blk = self._blocks.get(str(label))
        if blk is None:
            raise BlockError("unknown_block",
                             "block %r nahi hai (available: %s)"
                             % (label, ", ".join(self.labels())))
        return blk

    def stats(self) -> Dict[str, Any]:
        self.load()
        return {
            "blocks": len(self._blocks),
            "used": sum(b.used for b in self._blocks.values()),
            "capacity": sum(b.limit for b in self._blocks.values()),
            "full": [b.label for b in self._blocks.values() if b.is_full],
            "fill": {b.label: b.fill_ratio for b in self._blocks.values()},
        }

    # -- write (self-editing)
    def _record(self, op: str, label: str, before: str, after: str) -> None:
        _append_jsonl(self.history,
                      {"ts": _now(), "op": op, "label": label,
                       "before": before, "after": after,
                       "delta": len(after) - len(before)}, HISTORY_KEEP)
        _audit(op, {"label": label, "delta": len(after) - len(before)},
               "ok", "chars %d -> %d" % (len(before), len(after)))

    def set_value(self, label: str, value: str,
                  limit: Optional[int] = None,
                  description: Optional[str] = None) -> MemoryBlock:
        blk = self.get(label)
        new_value = str(value or "")
        new_limit = int(limit) if limit is not None else blk.limit
        if len(new_value) > new_limit:
            raise BlockError(
                "block_overflow",
                "block %r limit %d chars, value %d chars — chhota karo ya "
                "limit barhao" % (label, new_limit, len(new_value)))
        before = blk.value
        blk.value = new_value
        blk.limit = new_limit
        if description is not None:
            blk.description = str(description)
        self.save()
        self._record("set", label, before, new_value)
        return blk

    def append(self, label: str, text: str, sep: str = "\n") -> MemoryBlock:
        """Letta `core_memory_append` — limit cross ho to hard reject."""
        blk = self.get(label)
        add = str(text or "")
        if not add.strip():
            raise BlockError("empty_text", "append text khaali hai")
        candidate = (blk.value + sep + add) if blk.value else add
        if len(candidate) > blk.limit:
            raise BlockError(
                "block_overflow",
                "append se block %r limit cross (%d > %d) — %d chars "
                "remaining hain; consolidate karo ya replace use karo"
                % (label, len(candidate), blk.limit, blk.remaining))
        before = blk.value
        blk.value = candidate
        self.save()
        self._record("append", label, before, candidate)
        return blk

    def replace(self, label: str, old: str, new: str) -> MemoryBlock:
        """Letta `core_memory_replace` — exact substring swap."""
        blk = self.get(label)
        old_s = str(old or "")
        if not old_s:
            raise BlockError("empty_old", "replace ke liye 'old' khaali nahi "
                                          "ho sakta")
        if old_s not in blk.value:
            raise BlockError("not_found",
                             "block %r mein ye text nahi mila: %r"
                             % (label, old_s[:80]))
        candidate = blk.value.replace(old_s, str(new or ""), 1)
        if len(candidate) > blk.limit:
            raise BlockError(
                "block_overflow",
                "replace se block %r limit cross (%d > %d)"
                % (label, len(candidate), blk.limit))
        before = blk.value
        blk.value = candidate
        self.save()
        self._record("replace", label, before, candidate)
        return blk

    def clear(self, label: str) -> MemoryBlock:
        return self.set_value(label, "")

    def add_block(self, label: str, value: str = "",
                  limit: int = DEFAULT_BLOCK_LIMIT,
                  description: str = "") -> MemoryBlock:
        self.load()
        key = str(label or "").strip().casefold()
        if not key:
            raise BlockError("bad_label", "block label khaali hai")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", key):
            raise BlockError("bad_label",
                             "label lowercase letters/digits/_ (max 32)")
        if key in self._blocks:
            raise BlockError("block_exists", "block %r pehle se hai" % key)
        blk = MemoryBlock(label=key, value=str(value or ""),
                          limit=max(1, int(limit)),
                          description=str(description or ""))
        if blk.used > blk.limit:
            raise BlockError("block_overflow", "initial value limit se bara")
        self._blocks[key] = blk
        self.save()
        self._record("create", key, "", blk.value)
        return blk

    # -- render
    def render(self) -> str:
        """Prompt-style view (Letta: core memory always in context)."""
        self.load()
        chunks: List[str] = ["<memory_blocks>"]
        for label in self.labels():
            blk = self._blocks[label]
            chunks.append("<%s characters=\"%d/%d\">"
                          % (label, blk.used, blk.limit))
            chunks.append(blk.value or "")
            chunks.append("</%s>" % label)
        chunks.append("</memory_blocks>")
        return "\n".join(chunks)


# ── recall memory (message buffer) ───────────────────────────────────
class RecallMemory:
    """Searchable, paginated conversation buffer (Letta recall)."""

    def __init__(self, path: Optional[Path] = None, keep: int = RECALL_KEEP):
        self.path = Path(path) if path else recall_path()
        self.keep = max(10, int(keep or RECALL_KEEP))

    def append(self, role: str, content: str,
               **meta: Any) -> Dict[str, Any]:
        row = {"ts": _now(), "role": str(role or "user"),
               "content": str(content or "")}
        if meta:
            row["meta"] = {k: v for k, v in meta.items()}
        _append_jsonl(self.path, row, self.keep)
        return row

    def all(self) -> List[Dict[str, Any]]:
        return _read_jsonl(self.path)

    def recent(self, n: int = 10) -> List[Dict[str, Any]]:
        rows = self.all()
        try:
            k = max(1, min(int(n or 10), self.keep))
        except Exception:
            k = 10
        return rows[-k:]

    def search(self, query: str, page: int = 1,
               page_size: int = 10) -> Dict[str, Any]:
        """Letta-style paginated search result."""
        terms = [t.casefold() for t in str(query or "").split() if t]
        rows = self.all()
        if terms:
            hits = [r for r in rows
                    if all(t in str(r.get("content", "")).casefold()
                           for t in terms)]
        else:
            hits = rows
        try:
            size = max(1, min(int(page_size or 10), 100))
        except Exception:
            size = 10
        pages = max(1, (len(hits) + size - 1) // size)
        try:
            pg = max(1, min(int(page or 1), pages))
        except Exception:
            pg = 1
        start = (pg - 1) * size
        return {"results": hits[start:start + size], "total": len(hits),
                "page": pg, "num_pages": pages, "query": str(query or "")}

    def clear(self) -> int:
        n = len(self.all())
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass
        return n


# ── archival memory (unbounded, on the existing memory store) ────────
class ArchivalMemory:
    """Letta archival tier — `brain.memory` store REUSE (no new schema)."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else archival_path()
        self._store = None

    def store(self):
        if self._store is None:
            from brain.memory.storage import get_store
            self._store = get_store(str(self.db_path))
            self._store.initialize()
            _OPEN_STORES.append(self._store)
        return self._store

    def close(self) -> None:
        try:
            if self._store is not None:
                self._store.close()
                if self._store in _OPEN_STORES:
                    _OPEN_STORES.remove(self._store)
        except Exception:
            pass
        self._store = None

    def insert(self, text: str, tags: Optional[List[str]] = None,
               importance: float = 0.5) -> str:
        content = str(text or "").strip()
        if not content:
            raise BlockError("empty_text", "archival text khaali hai")
        from brain.memory.models import (MemoryRecord, MemoryType,
                                         SensitivityLevel)
        scope = ("archive:" + ",".join(str(t) for t in (tags or []))) \
            if tags else "archive"
        record = MemoryRecord(
            type=MemoryType.EPISODIC, content=content, scope=scope,
            source="letta", importance=float(importance or 0.5),
            sensitivity_level=SensitivityLevel.PUBLIC, user_approved=True)
        self.store().create(record, check_permission=False)
        _audit("archival_insert", {"chars": len(content), "tags": tags or []},
               "ok", "id=%s" % record.id)
        return record.id

    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        try:
            lim = max(1, min(int(limit or 5), 50))
        except Exception:
            lim = 5
        rows = self.store().search(query=query, max_results=lim)
        return [{"id": r.id, "content": r.content, "scope": r.scope,
                 "importance": r.importance,
                 "created_at": r.created_at.isoformat()} for r in rows]

    def count(self) -> int:
        try:
            return int(self.store().get_stats().get("active_memories") or 0)
        except Exception:
            return 0


# ── facade + consolidation ───────────────────────────────────────────
class LettaMemory:
    """Teeno tiers + consolidation (sleep-time pass)."""

    def __init__(self, core_path_: Optional[Path] = None,
                 recall_path_: Optional[Path] = None,
                 archival_path_: Optional[Path] = None):
        self.core = CoreMemory(core_path_).load()
        self.recall = RecallMemory(recall_path_)
        self.archival = ArchivalMemory(archival_path_)

    def consolidate(self, threshold: float = 0.85,
                    summarizer: Optional[Callable[[str, int], str]] = None
                    ) -> Dict[str, Any]:
        """Block bhar jaye to purana hissa archival mein bhejo.

        Deterministic default (koi LLM nahi): sab se purani lines move
        hoti hain, block mein ek `[archived: N chars]` marker reh jata hai.
        `summarizer(text, budget)` inject karo to LLM summary use hogi.
        """
        self.core.load()
        moved: List[Dict[str, Any]] = []
        for label in self.core.labels():
            blk = self.core.get(label)
            if blk.fill_ratio < float(threshold):
                continue
            lines = [ln for ln in (blk.value or "").splitlines() if ln.strip()]
            if len(lines) < 3:
                continue
            half = len(lines) // 2
            keep_lines = lines[half:]
            old_text = "\n".join(lines[:half])
            if summarizer is not None:
                budget = max(80, len("\n".join(keep_lines)) // 2)
                try:
                    summary = str(summarizer(old_text, budget) or "").strip()
                except Exception:
                    summary = ""
            else:
                summary = ""
            marker = ("[archived: %d chars -> archival]"
                      % len(old_text))
            new_value = (summary + "\n" if summary else "") \
                + marker + "\n" + "\n".join(keep_lines)
            if len(new_value) > blk.limit:
                new_value = new_value[-blk.limit:]
            try:
                self.archival.insert(
                    "core:%s | %s" % (label, old_text),
                    tags=["consolidate", label])
            except Exception:
                continue
            before = blk.value
            blk.value = new_value
            self.core._record("consolidate", label, before, new_value)
            moved.append({"label": label, "archived_chars": len(old_text),
                          "kept_chars": len(new_value),
                          "summarized": bool(summary)})
        self.core.save()
        if moved:
            _audit("consolidate", {"blocks": [m["label"] for m in moved]},
                   "consolidated", "moved=%d" % len(moved))
        return {"moved": moved, "blocks_moved": len(moved),
                "total_archived_chars": sum(m["archived_chars"]
                                            for m in moved)}

    def context_window(self) -> str:
        """Core memory + recall tail — jo model ko dikhega."""
        self.core.load()
        tail = self.recall.recent(6)
        lines = [self.core.render(), "", "<recent_messages>"]
        for row in tail:
            lines.append("%s: %s" % (row.get("role", "?"),
                                     str(row.get("content", ""))[:200]))
        lines.append("</recent_messages>")
        return "\n".join(lines)

    def stats(self) -> Dict[str, Any]:
        return {"core": self.core.stats(),
                "recall_messages": len(self.recall.all()),
                "archival_items": self.archival.count()}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    mem = LettaMemory()
    st = mem.stats()
    core = st["core"]
    return "\n".join([
        "🧠 LETTA MEMORY v%s (core / recall / archival — MemGPT tiers)"
        % VERSION,
        "  core:     %d blocks | %d/%d chars | full: %s"
        % (core["blocks"], core["used"], core["capacity"],
           ", ".join(core["full"]) or "none"),
        "  recall:   %d messages  (%s)" % (st["recall_messages"],
                                           mem.recall.path),
        "  archival: %d items     (%s)" % (st["archival_items"],
                                           mem.archival.db_path),
        "  history:  %s" % mem.core.history,
        "  audit:    %s" % audit_path(),
        "  privacy:  local-only — koi network call nahi",
    ])


def blocks_view() -> str:
    mem = LettaMemory()
    lines = ["🧠 CORE MEMORY BLOCKS (%d):" % len(mem.core.labels())]
    for label in mem.core.labels():
        blk = mem.core.get(label)
        lines.append("  • %-10s %4d/%4d  (%d%% full)%s"
                     % (label, blk.used, blk.limit,
                        int(blk.fill_ratio * 100),
                        "  ⚠️ FULL" if blk.is_full else ""))
        preview = blk.value.replace("\n", " ⏎ ")
        lines.append("      %s" % (preview[:140] or "(khaali)"))
    return "\n".join(lines)


def history_view(limit: int = 10) -> str:
    rows = _read_jsonl(history_path())[-max(1, int(limit or 10)):]
    if not rows:
        return "🧠 core history: khaali (koi edit nahi)"
    lines = ["🧠 CORE MEMORY HISTORY (latest %d):" % len(rows)]
    for r in rows:
        lines.append("  • [%s] %s %s  %+d chars"
                     % (r.get("ts", "?"), r.get("op", "?"),
                        r.get("label", "?"), int(r.get("delta") or 0)))
    return "\n".join(lines)


# ── tool surface ─────────────────────────────────────────────────────
_USAGE = ("letta ops: check | blocks | get <label> | history [n] | "
          "append <label> <text> | replace <label> |old|new| | "
          "set <label> <text> | addblock <label> <text> | "
          "recall [n] | search <query> [page] | "
          "archive add <text> | archive search <query> | consolidate")


def tool_letta(op: str = "check", label: str = "", text: str = "",
               old: str = "", new: str = "", query: str = "",
               role: str = "user", page: int = 1, limit: int = 10,
               tags: str = "", confirm: str = "") -> str:
    """Registry tool #241 `letta` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        mem = LettaMemory()
        if o in ("check", "status"):
            return check_view()
        if o == "blocks":
            return blocks_view()
        if o == "get":
            blk = mem.core.get(label)
            return json.dumps(blk.to_dict(), indent=2, ensure_ascii=False)
        if o == "history":
            return history_view(limit)
        if o == "append":
            blk = mem.core.append(label, text)
            return "✅ append %s → %d/%d chars" % (blk.label, blk.used,
                                                    blk.limit)
        if o == "replace":
            blk = mem.core.replace(label, old, new)
            return "✅ replace %s → %d/%d chars" % (blk.label, blk.used,
                                                    blk.limit)
        if o == "set":
            blk = mem.core.set_value(label, text)
            return "✅ set %s → %d/%d chars" % (blk.label, blk.used,
                                                 blk.limit)
        if o == "addblock":
            tag_list = [t.strip() for t in str(tags or "").split(",")
                        if t.strip()]
            blk = mem.core.add_block(label, text, description=tags or "")
            _ = tag_list
            return "✅ block %s bana (limit %d)" % (blk.label, blk.limit)
        if o == "recall":
            rows = mem.recall.recent(limit)
            if not rows:
                return "🧠 recall: khaali (koi message nahi)"
            lines = ["🧠 RECALL (latest %d):" % len(rows)]
            for r in rows:
                lines.append("  • [%s] %s: %s"
                             % (r.get("ts", "?"), r.get("role", "?"),
                                str(r.get("content", ""))[:120]))
            return "\n".join(lines)
        if o == "search":
            res = mem.recall.search(query, page=page, page_size=limit)
            lines = ["🧠 RECALL SEARCH %r — total %d, page %d/%d"
                     % (res["query"], res["total"], res["page"],
                        res["num_pages"])]
            for r in res["results"]:
                lines.append("  • [%s] %s: %s"
                             % (r.get("ts", "?"), r.get("role", "?"),
                                str(r.get("content", ""))[:140]))
            return "\n".join(lines)
        if o == "archive_add":
            new_id = mem.archival.insert(text, tags=[t.strip() for t in
                                                     str(tags or "").split(",")
                                                     if t.strip()])
            return "✅ archival insert → id %s" % new_id[:8]
        if o == "archive_search":
            rows = mem.archival.search(query or text, limit=limit)
            if not rows:
                return "🧠 archival: koi match nahi (%r)" % (query or text)
            lines = ["🧠 ARCHIVAL SEARCH %r — %d hits"
                     % (query or text, len(rows))]
            for r in rows:
                lines.append("  • %s…  (%s)" % (r["content"][:120],
                                                r["created_at"][:19]))
            return "\n".join(lines)
        if o == "consolidate":
            rep = mem.consolidate()
            if not rep["blocks_moved"]:
                return "🧠 consolidate: kuch move karne ki zaroorat nahi"
            return ("🧠 consolidate: %d blocks moved, %d chars archival "
                    "mein → %s"
                    % (rep["blocks_moved"], rep["total_archived_chars"],
                       ", ".join(m["label"] for m in rep["moved"])))
        if o == "context":
            return mem.context_window()
        if o == "reset":
            if str(confirm).strip().casefold() not in ("yes", "confirm",
                                                       "haan"):
                return ("⚠️ DRY-RUN reset: core + recall saaf ho jayenge "
                        "(archival safe rahega). Confirm ke liye "
                        "confirm=\"yes\" bhejo.")
            core_n = len(mem.core.labels())
            recall_n = mem.recall.clear()
            try:
                Path(core_path()).unlink()
            except FileNotFoundError:
                pass
            fresh = CoreMemory().load(force=True)
            fresh.save()
            _audit("reset", {"core_blocks": core_n,
                             "recall_cleared": recall_n}, "ok",
                   "core reset to defaults")
            return ("✅ reset: core defaults par wapas (%d blocks), "
                    "recall %d messages cleared. Archival safe hai."
                    % (core_n, recall_n))
        return "❌ " + _USAGE
    except BlockError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ letta %s: %s: %s" % (o, type(exc).__name__,
                                       str(exc)[:150])


def handle_letta_command(text: str, raw: str = ""):
    """`letta ...` dispatcher — None agar prefix match na ho."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() != "letta":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "blocks":
        return blocks_view()
    if sub == "history":
        n = rest or "10"
        return history_view(int(n) if str(n).isdigit() else 10)
    if sub == "get":
        return tool_letta(op="get", label=rest)
    if sub in ("append", "set", "addblock"):
        label, _, text_ = rest.partition(" ")
        if not label or not text_.strip():
            return "❌ %s <label> <text> — dono chahiye" % sub
        return tool_letta(op=sub, label=label, text=text_.strip())
    if sub == "replace":
        label, _, body = rest.partition(" ")
        if not label or "|" not in body:
            return "❌ replace <label> |old|new| — pipes ke sath do"
        body = body.strip()
        if body.startswith("|"):
            body = body[1:]
        if body.endswith("|"):
            body = body[:-1]
        old_s, _, new_s = body.partition("|")
        if not old_s:
            return "❌ replace <label> |old|new| — 'old' khaali nahi ho sakta"
        return tool_letta(op="replace", label=label, old=old_s, new=new_s)
    if sub == "recall":
        n = rest or "10"
        return tool_letta(op="recall",
                          limit=int(n) if str(n).isdigit() else 10)
    if sub == "search":
        bits = rest.split()
        page = 1
        if len(bits) > 1 and bits[-1].isdigit():
            page = int(bits[-1])
            bits = bits[:-1]
        return tool_letta(op="search", query=" ".join(bits), page=page)
    if sub == "archive":
        inner, _, body = rest.partition(" ")
        inner = inner.casefold()
        if inner == "add":
            return tool_letta(op="archive_add", text=body.strip())
        if inner == "search":
            return tool_letta(op="archive_search", query=body.strip())
        return "❌ archive add <text> | archive search <query>"
    if sub in ("consolidate", "context", "reset"):
        return tool_letta(op=sub)
    return "❌ " + _USAGE
