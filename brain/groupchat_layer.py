"""AutoGen-style group chat for OKTIMAS.

Feature Source: microsoft/autogen — **ARCHIVED** (Microsoft says don't use in prod).
So we adopt the *pattern* without the dependency: multi-agent group chat
with round-robin + speaker selection, over OKTIMAS' own agents.

Commands (via handle_chat_command):
    gc create <name>                       — naya group chat
    gc join <chat> <agent> [seat]          — OKTIMAS agent add karo
    gc say <chat> <agent> <message>        — ek agent bolta hai
    gc run <chat> [rounds]                 — moderator chalata hai
    gc list / gc show <chat>
"""

from __future__ import annotations

import json
import os

STATE_FILE = os.path.join(os.path.dirname(__file__), "groupchat_state.json")

ROUNDS_DEFAULT = 4
_MAX_SEATS = 6


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("chats", {})
        s.setdefault("next_chat", 1)
        return s
    except Exception:
        return {"chats": {}, "next_chat": 1}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def _key(s, chat_id: str) -> str:
    cid = str(chat_id or "").strip().upper()
    if not cid.startswith("GC"):
        cid = "GC-" + cid.lstrip("GC-")
    return cid if cid in s["chats"] else ""


def _lookup(s, chat_id):
    cid = _key(s, chat_id)
    return (cid, s["chats"][cid]) if cid else (None, None)


def _unknown(chat_id: str) -> str:
    return f"❌ Group chat '{chat_id}' nahi mila — 'gc list'."


# ---------------------------------------------------------------
# COMMANDS
# ---------------------------------------------------------------
def gc_create(name: str) -> str:
    """Naya group chat banao."""
    name = str(name or "").strip()
    if len(name) < 2:
        return "❌ Chat ka naam do — 'gc create strategy-room'"
    s = _load()
    cid = "GC-%d" % int(s.get("next_chat", 1))
    s["next_chat"] = int(s.get("next_chat", 1)) + 1
    s["chats"][cid] = {
        "name": name, "created": _now(),
        "seats": {}, "transcript": [], "rounds_run": 0,
    }
    _save(s)
    return (f"💬 GROUP CHAT: {cid} '{name}'\n"
            f"   Join: gc join {cid} <agent-name> [seat-role]\n"
            f"   Run:  gc run {cid} [rounds]")


def gc_join(chat_id: str, agent_target: str, seat: str = "") -> str:
    """OKTIMAS agent ko chat seat do (max 6 — context hygiene)."""
    s = _load()
    cid, chat = _lookup(s, chat_id)
    if chat is None:
        return _unknown(chat_id)
    if len(chat["seats"]) >= _MAX_SEATS:
        return f"❌ {cid} full ({_MAX_SEATS} seats) — chhota chat behtar hai."
    from brain import agent_os
    os_state = agent_os._load_state()
    aid, agent = agent_os._find_agent(os_state, agent_target)
    if aid is None:
        return ("❌ Agent nahi mila. 'aos hire <naam> | <role>' pehle.")
    if aid in chat["seats"]:
        return f"❌ {aid} pehle se {cid} mein hai."
    seat = seat.strip() or agent["role"]
    chat["seats"][aid] = {
        "name": agent["name"], "seat": seat,
        "persona": agent.get("persona", ""),
    }
    chat["transcript"].append({
        "t": _now(), "who": "system",
        "msg": f"{aid} '{agent['name']}' joined as {seat}"})
    _save(s)
    return (f"🪑 {aid} '{agent['name']}' seat: {seat} in {cid} "
            f"({len(chat['seats'])}/{_MAX_SEATS})")


def gc_say(chat_id: str, agent_target: str, message: str) -> str:
    """Agent bolta hai (LLM se uski persona ke saath reply generate)."""
    s = _load()
    cid, chat = _lookup(s, chat_id)
    if chat is None:
        return _unknown(chat_id)
    from brain import agent_os
    os_state = agent_os._load_state()
    aid, _agent = agent_os._find_agent(os_state, agent_target)
    if aid is None or aid not in chat["seats"]:
        return f"❌ {agent_target} is chat ka member nahi ({cid})."
    reply = _agent_reply(chat, aid, message)
    chat["transcript"].append({"t": _now(), "who": aid, "msg": message[:500]})
    chat["transcript"].append({"t": _now(), "who": aid + "-reply",
                               "msg": reply[:2000]})
    _save(s)
    return f"🗣 {aid}: {reply[:600]}"


def gc_run(chat_id: str, rounds: int = ROUNDS_DEFAULT) -> str:
    """Moderator round-robin run — har seat ko baari, LLM se reply."""
    s = _load()
    cid, chat = _lookup(s, chat_id)
    if chat is None:
        return _unknown(chat_id)
    if not chat["seats"]:
        return f"❌ {cid} khali hai — gc join pehle."
    rounds = max(1, min(int(rounds or ROUNDS_DEFAULT), 8))
    last_user = next(
        (m["msg"] for m in reversed(chat["transcript"]) if m["who"] == "user"),
        "Start the discussion; propose concrete next steps.")
    lines = [f"▶️ RUN {cid} — {rounds} rounds, {len(chat['seats'])} seats:"]
    for r in range(1, rounds + 1):
        for aid, seat in chat["seats"].items():
            reply = _agent_reply(chat, aid, last_user)
            chat["transcript"].append({
                "t": _now(), "who": aid, "msg": reply[:2000]})
            lines.append(f"  r{r} {aid} ({seat['seat']}): {reply[:110]}")
    chat["rounds_run"] += rounds
    _save(s)
    return "\n".join(lines)


def gc_list() -> str:
    s = _load()
    if not s["chats"]:
        return "Koi group chat nahi — 'gc create <naam>'."
    lines = ["💬 Group chats:"]
    for cid, c in sorted(s["chats"].items()):
        lines.append(f"  • {cid} '{c['name']}' — {len(c['seats'])} seats, "
                     f"{len(c['transcript'])} msgs, {c['rounds_run']} rounds")
    return "\n".join(lines)


def gc_show(chat_id: str) -> str:
    s = _load()
    cid, chat = _lookup(s, chat_id)
    if chat is None:
        return _unknown(chat_id)
    lines = [f"💬 {cid} '{chat['name']}' — {len(chat['seats'])} seats:"]
    for aid, seat in chat["seats"].items():
        lines.append(f"  🪑 {aid} {seat['name']} — {seat['seat']}")
    lines.append("  transcript (last 6):")
    for m in chat["transcript"][-6:]:
        lines.append(f"    [{m['who']}] {m['msg'][:90]}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# LLM BRIDGE
# ---------------------------------------------------------------
def _agent_reply(chat: dict, aid: str, incoming: str) -> str:
    """Agent ki persona ke saath LLM reply (house facade).

    Wave 9: Empire Kernel ON ho to group chat bhi shared brain use
    karta hai — relevant memories reply se pehle, output baad mein.
    """
    seat = chat["seats"][aid]
    from brain import empire_kernel
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return "(LLM unavailable)"
    context = "\n".join(
        f"{m['who']}: {m['msg'][:200]}" for m in chat["transcript"][-8:])
    memory_ctx = empire_kernel.agent_context(
        seat["name"], incoming)
    prompt = (f"You are {seat['name']} ({seat['seat']}) in a group chat.\n"
              f"Persona: {seat['persona']}\nRecent transcript:\n{context}"
              f"{memory_ctx}\n"
              f"Latest input: {incoming}\n"
              f"Reply in <=120 words, concrete and professional.")
    try:
        reply = str(universal_llm.ask(prompt) or "(empty)")
    except Exception as exc:
        return f"(LLM error: {type(exc).__name__})"
    empire_kernel.record_output(seat["name"], incoming, reply)
    return reply


def handle_chat_command(text: str, raw: str = ""):
    """`gc ...` dispatcher — None if not a gc command."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0] != "gc":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "create":
        return gc_create(rest)
    if sub == "join":
        cid, _, rest2 = rest.partition(" ")
        target, _, seat = rest2.partition(" ")
        return gc_join(cid, target, seat)
    if sub == "say":
        cid, _, rest2 = rest.partition(" ")
        target, _, msg = rest2.partition(" ")
        return gc_say(cid, target, msg)
    if sub == "run":
        cid, _, rounds = rest.partition(" ")
        return gc_run(cid, rounds)
    if sub == "list":
        return gc_list()
    if sub == "show":
        return gc_show(rest)
    return ("❌ gc commands: create | join | say | run | list | show")
