"""CrewAI-style role-based crew orchestration for OKTIMAS.

Feature Source: crewAIInc/crewAI — AI agent teams (role, goal, backstory, process).

OKTIMAS fit:
- ``brain.agent_os`` personal agents ko role templates deta hai; CrewAI ka
  core idea "role + goal + backstory + process (sequential/hierarchical)"
  hai. OKTIMAS employees ke upar crew patterns layer karta hai.
- Optional dependency: agar ``crewai`` package installed nahi, layer pure
  house implementation se kaam karta hai (zero hard dependency).
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field

try:  # optional — house implementation fallback
    from crewai import Agent, Crew, Task  # type: ignore
except Exception:  # pragma: no cover - exercised via monkeypatched tests
    Agent = Crew = Task = None  # type: ignore

from brain.agent_os import ROLE_TEMPLATES, _load_state, _save_state, _iso, _log

STATE_FILE = os.path.join(os.path.dirname(__file__), "crew_state.json")


# ---------------------------------------------------------------
# DATA MODEL — crew, crew agent, kick
# ---------------------------------------------------------------
PROCESSES = {"sequential": 0, "hierarchical": 1}


@dataclass
class CrewMember:
    """Ek crew ka member — OKTIMAS agent (A-n) se bandha hua."""

    agent_id: str            # A-n from agent_os
    agent_name: str = ""     # human-readable name (Bilal etc.)
    role: str = ""           # crew-level role title (crewai.Agent.role)
    goal: str = ""           # crewai.Agent.goal
    backstory: str = ""      # crewai.Agent.backstory


@dataclass
class CrewTask:
    """crewai.Task — description, expected_output, assigned member."""

    description: str
    expected_output: str
    member_index: int = 0
    status: str = "pending"      # pending/running/done/failed
    result: str = ""


@dataclass
class Crew:
    """crewai.Crew — members, tasks, process type."""

    name: str
    process: str = "sequential"          # sequential | hierarchical
    members: list[CrewMember] = field(default_factory=list)
    tasks: list[CrewTask] = field(default_factory=list)
    kicks: list[dict] = field(default_factory=list)
    created: str = ""


def _now_iso() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load_crews() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("crews", {})
        s.setdefault("next_crew", 1)
        return s
    except Exception:
        return {"crews": {}, "next_crew": 1}


def _save_crews(s) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def _crew_encode(c: Crew) -> dict:
    return {
        "name": c.name, "process": c.process, "created": c.created or _now_iso(),
        "members": [
            {"agent_id": m.agent_id, "agent_name": m.agent_name,
             "role": m.role, "goal": m.goal,
             "backstory": m.backstory} for m in c.members
        ],
        "tasks": [
            {"description": t.description, "expected_output": t.expected_output,
             "member_index": t.member_index, "status": t.status,
             "result": t.result} for t in c.tasks
        ],
        "kicks": c.kicks[-20:],
    }


def _crew_decode(d: dict) -> Crew:
    c = Crew(
        name=d.get("name", "crew"),
        process=d.get("process", "sequential"),
        created=d.get("created", ""),
    )
    c.members = [CrewMember(**m) for m in d.get("members", [])]
    c.tasks = [CrewTask(**t) for t in d.get("tasks", [])]
    c.kicks = list(d.get("kicks", []))
    return c


# ---------------------------------------------------------------
# PUBLIC COMMANDS — crew hire member/task, kick, list
# ---------------------------------------------------------------
def crew_create(name: str, process: str = "sequential") -> str:
    """Naya crew banao (crewai.Crew)."""
    name = str(name or "").strip()
    if len(name) < 2:
        return "❌ Crew naam chhota. Misal: crew create 'launch-crew'"
    process = str(process or "sequential").strip().casefold()
    if process not in PROCESSES:
        return "❌ process: sequential | hierarchical"
    s = _load_crews()
    cid = "C-%d" % int(s.get("next_crew", 1))
    s["next_crew"] = int(s.get("next_crew", 1)) + 1
    crew = Crew(name=name, process=process, created=_now_iso())
    s["crews"][cid] = _crew_encode(crew)
    _save_crews(s)
    return (f"👥 CREW BANA: {cid} '{name}' (process: {process})\n"
            f"   Members: crew member add {cid} <agent-id> [role]\n"
            f"   Tasks:   crew task {cid} <description> | <expected output>")


def crew_member_add(crew_id: str, agent_target: str, role: str = "",
                    goal: str = "", backstory: str = "") -> str:
    """OKTIMAS agent (A-n) ko crew mein shaamil karo."""
    s = _load_crews()
    crew = _crew_lookup(s, crew_id)
    if crew is None:
        return _crew_unknown(crew_id)
    os_state = _load_state()
    aid, agent = _agent_lookup(os_state, agent_target)
    if aid is None:
        return ("❌ Agent nahi mila. Pehle 'aos hire <naam> | <role>' — "
                "phir crew member add.")
    role = role.strip() or agent["role"]
    goal = goal.strip() or f"Best-in-class output as {role} for crew {crew.name}."
    backstory = backstory.strip() or agent.get("persona", "")
    crew.members.append(CrewMember(agent_id=aid, agent_name=agent["name"],
                                   role=role, goal=goal,
                                   backstory=backstory))
    s["crews"][_crew_key(s, crew_id)] = _crew_encode(crew)
    _save_crews(s)
    return (f"➕ MEMBER: {aid} '{agent['name']}' as '{role}' in {crew_id}\n"
            f"   Goal: {goal[:110]}\n   Members total: {len(crew.members)}")


def crew_task_add(crew_id: str, description: str, expected: str = "",
                  member_index: int = 0) -> str:
    """crewai.Task — description + expected_output."""
    s = _load_crews()
    crew = _crew_lookup(s, crew_id)
    if crew is None:
        return _crew_unknown(crew_id)
    description = str(description or "").strip()
    if len(description) < 3:
        return "❌ Task description do."
    if crew.members and not 0 <= int(member_index) < len(crew.members):
        member_index = 0
    crew.tasks.append(CrewTask(
        description=description,
        expected_output=expected.strip() or "Clear, verified result.",
        member_index=int(member_index),
    ))
    s["crews"][_crew_key(s, crew_id)] = _crew_encode(crew)
    _save_crews(s)
    return (f"📋 TASK #{len(crew.tasks)} → member {member_index}: "
            f"{description[:100]}\n   Tasks total: {len(crew.tasks)}")


def crew_kickoff(crew_id: str, dry_run: bool = True) -> str:
    """crew.kickoff() — sequential process execute (human-review report).

    dry_run=True (default): execution plan print, kuch bhi nahi chalaya —
    safety. dry_run=False: OKTIMAS LLM facade se members ko run karta hai
    (crewai package optional; house engine fallback).
    """
    s = _load_crews()
    crew = _crew_lookup(s, crew_id)
    if crew is None:
        return _crew_unknown(crew_id)
    if not crew.members:
        return "❌ Crew mein koi member nahi — crew member add pehle."
    if not crew.tasks:
        return "❌ Crew mein koi task nahi — crew task pehle."
    if dry_run:
        lines = [f"🧪 KICKOFF (dry-run) {crew_id} '{crew.name}' "
                 f"[{crew.process}]:"]
        for i, t in enumerate(crew.tasks, 1):
            member = crew.members[min(t.member_index, len(crew.members) - 1)]
            lines.append(f"  {i}. {member.role}: {t.description[:90]}")
        lines.append("   Execute: crew kickoff %s live=yes" % crew_id)
        return "\n".join(lines)
    return _kickoff_live(crew_id, crew, s)


def crew_list() -> str:
    """Sab crews ka summary."""
    s = _load_crews()
    if not s["crews"]:
        return "Koi crew nahi — 'crew create <naam>'."
    lines = ["👥 Crews:"]
    for cid, enc in sorted(s["crews"].items()):
        lines.append(f"  • {cid} '{enc['name']}' [{enc['process']}] — "
                     f"{len(enc['members'])} members, {len(enc['tasks'])} tasks")
    return "\n".join(lines)


def crew_show(crew_id: str) -> str:
    """Ek crew ki poori detail."""
    s = _load_crews()
    crew = _crew_lookup(s, crew_id)
    if crew is None:
        return _crew_unknown(crew_id)
    lines = [f"👥 {crew_id} '{crew.name}' [{crew.process}]"]
    for i, m in enumerate(crew.members):
        lines.append(f"  member[{i}] {m.agent_id} '{m.agent_name}' as "
                     f"'{m.role}' — {m.goal[:80]}")
    for i, t in enumerate(crew.tasks, 1):
        lines.append(f"  task[{i}] ({t.status}) {t.description[:80]}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# ENGINE
# ---------------------------------------------------------------
def _kickoff_live(crew_id: str, crew: Crew, s: dict) -> str:
    """Sequential execution — har task uske member se, result record."""
    if Agent is not None:  # real crewai package
        return _kickoff_crewai_pkg(crew_id, crew, s)
    return _kickoff_house(crew_id, crew, s)


def _kickoff_house(crew_id: str, crew: Crew, s: dict) -> str:
    """House engine — OKTIMAS universal LLM se member runs.

    Wave 9: Empire Kernel ON ho to har member ko relevant memories
    milte hain (cross-agent recall) aur uska output memory mein save
    hota hai (doosre agents recall kar sakte hain).
    """
    from brain import empire_kernel
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return "❌ LLM facade nahi mila — crew kickoff house engine block."
    outputs = []
    for i, task in enumerate(crew.tasks, 1):
        member = crew.members[min(task.member_index, len(crew.members) - 1)]
        memory_ctx = empire_kernel.agent_context(
            member.agent_name or member.role, task.description)
        prompt = (f"You are {member.role}. Goal: {member.goal}\n"
                  f"Backstory: {member.backstory}"
                  f"{memory_ctx}\n"
                  f"Task: {task.description}\n"
                  f"Expected output: {task.expected_output}\n"
                  f"Reply ONLY with the deliverable.")
        answer = universal_llm.ask(prompt)
        task.status = "done" if answer else "failed"
        task.result = str(answer or "")[:4000]
        empire_kernel.record_output(
            member.agent_name or member.role, task.description, task.result)
        outputs.append(f"  {i}. [{member.role}] {task.result[:150]}")
    s["crews"][_crew_key(s, crew_id)] = _crew_encode(crew)
    crew.kicks.append({"ts": _now_iso(), "engine": "house"})
    _save_crews(s)
    return "🚀 KICKOFF COMPLETE:\n" + "\n".join(outputs)


def _kickoff_crewai_pkg(crew_id: str, crew: Crew, s: dict) -> str:
    """Official crewai package par kickoff (jab installed ho)."""
    raise NotImplementedError(
        "crewai package path — live LLM keys ke saath enable hoga")


# ---------------------------------------------------------------
# LOOKUPS
# ---------------------------------------------------------------
def _crew_lookup(s, crew_id: str):
    cid = _crew_key(s, crew_id)
    return _crew_decode(s["crews"][cid]) if cid else None


def _crew_key(s, crew_id: str) -> str:
    crew_id = str(crew_id or "").strip().upper()
    if not crew_id.startswith("C"):
        crew_id = "C-" + crew_id.lstrip("C-")
    return crew_id if crew_id in s["crews"] else ""


def _crew_unknown(crew_id: str) -> str:
    return f"❌ Crew '{crew_id}' nahi mila — 'crew list' se dekho."


def _agent_lookup(os_state, target):
    from brain.agent_os import _find_agent
    return _find_agent(os_state, target)


def handle_crew_command(text: str, raw: str = ""):
    """`crew ...` natural dispatcher — master_brain se call hota hai.

    Returns response string, ya None agar crew command nahi thi.
    """
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0] != "crew":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "create":
        name, _, proc = rest.partition("|")
        return crew_create(name, proc.strip() or "sequential")
    if sub == "member":
        cid, _, rest2 = rest.partition(" ")
        target, _, rest3 = rest2.partition(" ")
        role_goal = rest3.strip()
        role, _, goal = role_goal.partition("|")
        return crew_member_add(cid, target, role, goal)
    if sub == "task":
        cid, _, rest2 = rest.partition(" ")
        desc, _, expected = rest2.partition("|")
        return crew_task_add(cid, desc, expected)
    if sub == "kickoff" or sub == "kick":
        cid, _, flag = rest.partition(" ")
        return crew_kickoff(cid, dry_run="live" not in flag.casefold())
    if sub in ("list", "crews"):
        return crew_list()
    if sub in ("show", "status"):
        return crew_show(rest)
    return ("❌ Crew commands: create | member | task | kickoff | "
            "list | show")
