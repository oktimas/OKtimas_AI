# File: brain/enterprise_patterns.py
"""OKTIMAS Enterprise Patterns Pack (WorldScan items 11-12, 20-23) — Tier 1.

Agent-to-agent DEEP (11): shared-state workspace with leases (two agents
never edit one slot blindly) + supervisor routing (12) with retries.
Observability (21): span tree with timings, exported to memory.
Governance (22): policy pack versioning + change-log diff.
RAG pipeline (23): chunk → embed-free fuzzy index → retrieve → cite, fully
offline, deterministic (uses OKTIMAS memory engine).

All patterns are deterministic; LLM providers plug in at the edges.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import time
from dataclasses import dataclass, field

from brain import memory_layer as ml

_NS = "enterprise"


# ------------------------------------------------- 11: shared-state leases

@dataclass
class Lease:
    slot: str
    holder: str
    expires_at: float


class SharedWorkspace:
    """Slots with leases — concurrent agents coordinate safely."""

    def __init__(self, ttl_seconds: float = 120.0):
        self.data: dict[str, dict] = {}
        self.leases: dict[str, Lease] = {}
        self.ttl = ttl_seconds

    def acquire(self, slot: str, agent: str) -> str:
        now = time.time()
        existing = self.leases.get(slot)
        if existing and existing.holder != agent and now < existing.expires_at:
            return (f"⛔ slot '{slot}' leased to {existing.holder} "
                    f"({int(existing.expires_at - now)}s baaqi)")
        self.leases[slot] = Lease(slot, agent, now + self.ttl)
        return f"✅ lease '{slot}' → {agent}"

    def write(self, slot: str, agent: str, payload: dict) -> str:
        lease = self.leases.get(slot)
        if not lease or lease.holder != agent or time.time() > lease.expires_at:
            return f"⛔ write denied — {agent} ka lease {slot} par nahi"
        self.data[slot] = {"by": agent, "payload": payload,
                           "ts": time.strftime("%H:%M:%S")}
        ml.mem_add(f"[ws] {agent} wrote {slot}: "
                   f"{json.dumps(payload, default=str)[:100]}", ns=_NS)
        return f"✅ {slot} written by {agent}"

    def read(self, slot: str):
        return self.data.get(slot)


# ------------------------------------------------ 12: supervisor routing

class Supervisor:
    """Routes tasks to worker agents with retry + escalation ladder."""

    def __init__(self, workers: dict[str, int]):  # name -> capability score
        self.workers = dict(workers)
        self.attempts: list[dict] = []

    def route(self, task: str) -> str:
        ranked = sorted(self.workers.items(), key=lambda kv: -kv[1])
        for name, score in ranked:
            self.attempts.append({"task": task[:60], "worker": name,
                                  "ts": time.strftime("%H:%M:%S")})
            # deterministic 'simulated load' — score decay per attempt
            load_penalty = sum(1 for a in self.attempts if a["worker"] == name) * 0.2
            if score - load_penalty >= 0.5:
                self.workers[name] = round(score - load_penalty, 2)
                ml.mem_add(f"[supervisor] {task[:50]} → {name}", ns=_NS)
                return (f"🧭 routed '{task[:40]}' → {name} "
                        f"(score {self.workers[name]})")
        return f"🚨 all workers overloaded — escalate to human (Hassan)"


# ------------------------------------------------ 21: observability spans

class Span:
    def __init__(self, name: str, parent: "Span | None" = None):
        self.name, self.parent = name, parent
        self.t0 = time.perf_counter()
        self.children: list["Span"] = []
        self.meta: dict = {}

    def child(self, name: str) -> "Span":
        s = Span(name, self)
        self.children.append(s)
        return s

    def end(self) -> float:
        self.ms = round((time.perf_counter() - self.t0) * 1000, 1)
        return self.ms

    def tree(self, indent: int = 0) -> str:
        lines = [f"{'  ' * indent}└─ {self.name} {getattr(self, 'ms', '?')}ms"]
        for c in self.children:
            lines.append(c.tree(indent + 1))
        return "\n".join(lines)


class Trace:
    """Root span helper; saves tree to memory (observability record)."""

    def __init__(self, op: str):
        self.root = Span(op)

    def finish(self) -> str:
        total = self.root.end()
        out = self.root.tree()
        ml.mem_add(f"[trace] {out[:300]} total={total}ms", ns=_NS)
        return out + f"\n⚡ total {total}ms"


# ------------------------------------------------ 22: governance pack

class PolicyPack:
    """Versioned policy rules with change-log diff."""

    def __init__(self, name: str, rules: dict):
        self.name = name
        self.rules = rules
        self.history: list[tuple[str, dict]] = []

    def version_hash(self) -> str:
        blob = json.dumps(self.rules, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:8]

    def amend(self, who: str, changes: dict) -> str:
        old = dict(self.rules)
        self.rules.update(changes)
        self.history.append((who, changes))
        diff = [f"  {k}: {old.get(k)} → {changes[k]}" for k in changes]
        ml.mem_add(f"[gov] {self.name} amended by {who}: "
                   f"{json.dumps(changes)}", ns=_NS)
        return (f"📜 POLICY {self.name} v{self.version_hash()} amended:\n" +
                "\n".join(diff) + "\n  by: " + who +
                "\n  (change-logged; hash updated)")


# ------------------------------------------------ 23: offline RAG pipeline

def rag_ingest(docs: list[str], source: str = "inline") -> str:
    """Chunk + index docs into OKTIMAS memory with citation handles."""
    chunks = 0
    for i, doc in enumerate(docs, 1):
        for j, chunk in enumerate(re.findall(r".{40,220}(?:\.|$)", doc), 1):
            cid = f"DOC{i}C{j}"
            ml.mem_add(f"{cid}|{source}|{chunk.strip()}", ns="rag-store")
            chunks += 1
    return f"📥 ingested {chunks} chunks from {len(docs)} doc(s)"


def rag_query(query: str, k: int = 3) -> str:
    """Retrieve with citations — every answer traceable."""
    rows = ml.mem_search(query, ns="rag-store", k=k * 2) or []
    picks = []
    for line in rows if isinstance(rows, list) else str(rows).splitlines():
        m = re.search(r"(DOC\d+C\d+)\|([^|]+)\|(.{40,})", str(line))
        if m:
            picks.append((m.group(1), m.group(2), m.group(3).strip()))
        if len(picks) >= k:
            break
    if not picks:
        return "📭 rag-store mein match nahi — pehle 'rag ingest' karo"
    out = [f"🔎 RAG ANSWER MATERIAL for '{query}':"]
    for cid, src, txt in picks:
        out.append(f"  [{cid} @{src}] {txt[:150]}")
    out.append("  (cite handles in brackets — verifiable, no guessing)")
    return "\n".join(out)


# -------------------------------------------------------------- router

def enterprise_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("lease "):
        m = re.fullmatch(r"lease\s+(\S+)\s+(\S+)", t)
        ws = SharedWorkspace()
        return ws.acquire(m.group(1), m.group(2))
    if t.startswith("route "):
        sup = Supervisor({"alpha": 1.0, "beta": 0.8, "gamma": 0.6})
        return sup.route(t[6:])
    if t.startswith("amend "):
        m = re.fullmatch(r"amend\s+(\S+)\s+(\w+)\s+(\S+):(\S+)", t)
        if not m:
            return "Usage: ent amend <pack> <who> <rule>:<value>"
        pp = PolicyPack(m.group(1), {"existing": "rule"})
        return pp.amend(m.group(2), {m.group(3): m.group(4)})
    if t.startswith("rag-ingest-doc "):
        return rag_ingest([t[len('rag-ingest-doc '):]])
    if t.startswith("rag "):
        return rag_query(t[4:])
    return ("🏢 ENTERPRISE PATTERNS\n"
            " lease <slot> <agent>   — workspace lease\n"
            " route <task>           — supervisor routing\n"
            " amend <pack> <who> <k>:<v> — governance change\n"
            " rag-ingest-doc <text>  — chunk+index\n"
            " rag <query>            — retrieve with citations")


__all__ = ["SharedWorkspace", "Supervisor", "Trace", "PolicyPack",
           "rag_ingest", "rag_query", "enterprise_command"]
