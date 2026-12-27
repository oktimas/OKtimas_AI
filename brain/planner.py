"""
OKTIMAS PLANNER ENGINE v1.0 — PLANNING MODE + TASK BOARD + PROJECT MEMORY
======================================================================
Blueprint lines 12/15/16/17/18/5/43:
  12. Planning mode: pehle plan dikhana, phir amal karna.
  15. Dependencies: pehle zaroori kaam, phir us par mabni kaam.
  13. Step tracking: completed, pending, blocked steps record.
  17. Progress updates: lambi task mein mukhtasar status.
  18. Resume work: ruka kaam baad mein wahan se jari.
   5. Clarifying questions: zaroorat par sahi sawal poochna.
  43. Project memory: har project ke decisions aur open tasks.

Store: brain/planner_tasks.json (atomic). Deadline → calendar_engine entry.

Router (planner_command):
  plan <goal> [by <date>]     — LLM breakdown → PLANNING MODE (approve intezar)
  plan approve <id>           — plan manzoor → active task
  plan status | plan show <id>
  plan next <id>              — agla actionable step (deps resolved)
  plan done <id> <n>          — step #n mukammal
  plan blocked <id> <n> <reason>
  plan drop <id> | plan projects
"""
import json
import os
import datetime

_FILE = os.path.join(os.path.dirname(__file__), "planner_tasks.json")
_MAX = 200

_STEP_BREAKDOWN_PROMPT = """Tum OKTIMAS ke planner ho. Goal ko chhote executable steps me todo.
RULES:
- 3 se 8 steps. Har step concrete aur verifiable ho.
- depends_on: 1-based step numbers jo PEHLE complete hone chahiye (khali list agar koi nahi).
- criteria: step kab "done" hoga — ek checkable condition.
- Agar goal ambiguous/incomplete hai to clear=false karo aur max 2 focused sawal poocho (misal: target user? format? budget?).
- JSON ONLY, koi aur text nahi:
{"clear": true, "questions": [],
 "steps": [{"title": "...", "depends_on": [], "criteria": "..."}]}

GOAL: {goal}
Aaj ki date: {today}"""


def _load():
    try:
        with open(_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(tasks):
    tmp = _FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(tasks[-_MAX:], f, ensure_ascii=False, indent=1)
    os.replace(tmp, _FILE)


def _ask_llm(prompt):
    from brain.universal_llm import universal_llm
    return universal_llm.ask(prompt, json_mode=True)


def _find(tasks, tid):
    for t in tasks:
        if t["id"] == tid:
            return t
    return None


def _parse_by(text):
    """'... by kal/2026-12-25/15 dec' → (deadline iso, goal)."""
    low = text.lower()
    if " by " not in low:
        return None, text
    goal, _, date_part = text.rpartition(" by ") if low.rfind(" by ") > 0 else (None, None, None)
    if not date_part:
        return None, text
    from brain.calendar_engine import _parse_date_phrase
    iso, _rest = _parse_date_phrase(date_part.strip())
    if iso:
        return iso, goal.strip()
    return None, text


def create_plan(goal):
    """PLANNING MODE: LLM breakdown → plan dikhao → approve ka intezar."""
    goal = (goal or "").strip()
    if not goal:
        return "❌ Format: plan <goal> [by <date>]"
    deadline, goal = _parse_by(goal)
    raw = _ask_llm(_STEP_BREAKDOWN_PROMPT
                   .replace("{goal}", goal)
                   .replace("{today}", str(datetime.date.today())))
    if not raw:
        return "❌ LLM chain nahi chal rahi — thori der baad 'plan <goal>' dobara."
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except Exception:
            return "❌ LLM ka jawab JSON nahi tha — dobara try karo."
    if not raw.get("clear", True):
        qs = raw.get("questions") or []
        if qs:
            lines = ["🤔 PLANNING MODE — pehle 2 sawal saaf kar lo:", "─" * 46]
            for i, q in enumerate(qs[:2], 1):
                lines.append(f"  {i}. {q}")
            lines.append("─" * 46)
            lines.append("💡 Jawab ke sath dobara likho: plan <goal> (jawab: ...)")
            return "\n".join(lines)
    steps_raw = raw.get("steps") or []
    if not steps_raw:
        return "❌ Breakdown khali aayi — dobara try karo."
    steps = []
    for i, s in enumerate(steps_raw, 1):
        deps = []
        for d in (s.get("depends_on") or []):
            try:
                d = int(d)
                if 1 <= d <= len(steps_raw) and d != i:
                    deps.append(d)
            except (TypeError, ValueError):
                pass
        steps.append({"n": i, "title": str(s.get("title", f"Step {i}"))[:200],
                      "criteria": str(s.get("criteria", ""))[:300],
                      "depends_on": deps, "status": "pending"})
    tasks = _load()
    tid = (max((t["id"] for t in tasks), default=0) + 1)
    task = {"id": tid, "goal": goal[:300], "steps": steps, "status": "awaiting_approval",
            "priority": "P2", "deadline": deadline, "project": "",
            "created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated": None}
    tasks.append(task)
    _save(tasks)
    lines = [f"📋 PLAN #{tid} — '{goal}'" +
             (f"  🎯 by {deadline}" if deadline else ""),
             "─" * 50, "  PENDING APPROVAL (planning mode — amal approve ke baad):"]
    for s in steps:
        dep = f" (needs: {', '.join(map(str, s['depends_on']))})" if s["depends_on"] else ""
        lines.append(f"  {s['n']}. {s['title']}{dep}")
        if s["criteria"]:
            lines.append(f"      ✓ done jab: {s['criteria']}")
    lines += ["─" * 50,
              f"✅ Manzoor hai: 'plan approve {tid}'   ❌ Rejected: 'plan drop {tid}'"]
    return "\n".join(lines)


def approve(tid):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila — 'plan status' dekho."
    if t["status"] != "awaiting_approval":
        return f"ℹ️ Plan #{tid} pehle se '{t['status']}' hai."
    t["status"] = "active"
    t["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _save(tasks)
    if t.get("deadline"):
        try:
            from brain.calendar_engine import add_event
            note = add_event(f"{t['goal'][:120]} on {t['deadline']} deadline")
            cal_line = f"\n📅 Calendar deadline bhi ban gayi: {note.splitlines()[0]}"
        except Exception:
            cal_line = ""
    else:
        cal_line = ""
    return (f"✅ PLAN #{tid} APPROVED — ab active task hai. "
            f"Shuru karo: 'plan next {tid}'" + cal_line)


def _render(t, detailed=True):
    done = sum(1 for s in t["steps"] if s["status"] == "done")
    blocked = sum(1 for s in t["steps"] if s["status"] == "blocked")
    total = len(t["steps"])
    pct = int(100 * done / total) if total else 0
    bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
    head = (f"📋 #{t['id']} [{t['status']}] {t['goal']}\n"
            f"   Progress: {bar} {pct}% ({done}/{total} done"
            + (f", {blocked} blocked" if blocked else "") + ")"
            + (f"  🎯 by {t['deadline']}" if t.get("deadline") else ""))
    if not detailed:
        return head
    lines = [head, "─" * 50]
    icons = {"done": "✅", "pending": "⬜", "blocked": "🚫"}
    for s in t["steps"]:
        dep = f" (needs: {','.join(map(str, s['depends_on']))})" if s["depends_on"] else ""
        lines.append(f"  {icons.get(s['status'], '⬜')} {s['n']}. {s['title']}{dep}"
                     + (f"  🚫 {s.get('block_reason', '')}" if s["status"] == "blocked" else ""))
    return "\n".join(lines)


def status():
    tasks = _load()
    if not tasks:
        return ("📋 PLANNER khali. Planning mode try karo:\n"
                "   plan website banao portfolio ki by next monday\n"
                "   plan client project deliver karo by 15 dec")
    active = [t for t in tasks if t["status"] == "active"]
    pending = [t for t in tasks if t["status"] == "awaiting_approval"]
    lines = [f"📋 PLANNER — {len(active)} active, {len(pending)} approval-intezar, "
             f"{len(tasks) - len(active) - len(pending)} done/archived", "─" * 50]
    for t in tasks:
        lines.append(_render(t, detailed=False))
    lines.append("─" * 50)
    lines.append("Detail: 'plan show <id>' | Agla step: 'plan next <id>'")
    return "\n".join(lines)


def show(tid):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila."
    return _render(t, detailed=True)


def next_step(tid):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila."
    if t["status"] == "awaiting_approval":
        return f"⏸️ Plan #{tid} approval ka intezar me hai — pehle 'plan approve {tid}'"
    done_ns = {s["n"] for s in t["steps"] if s["status"] == "done"}
    for s in t["steps"]:
        if s["status"] == "blocked":
            return (f"🚫 Step {s['n']} BLOCKED: {s.get('block_reason', '')}\n"
                    f"   Hatao: 'plan done {tid} {s['n']}' jab rukawat khatam ho, "
                    f"ya reason update: 'plan blocked {tid} {s['n']} <naya reason>'")
        if s["status"] == "pending" and all(d in done_ns for d in s["depends_on"]):
            return (f"👉 NEXT STEP (plan #{tid}): {s['n']}. {s['title']}\n"
                    + (f"   ✓ done jab: {s['criteria']}" if s["criteria"] else "") +
                    f"\n   Mukammal: 'plan done {tid} {s['n']}'")
    done = sum(1 for s in t["steps"] if s["status"] == "done")
    if done == len(t["steps"]):
        t["status"] = "done"
        t["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _save(tasks)
        return f"🎉 PLAN #{tid} MUKAMMAL — saare steps done! (status → done)"
    blocked = [s for s in t["steps"] if s["status"] == "blocked"]
    if blocked:
        return f"🚫 Sab pending steps blocked hain — pehle block hatao (plan #{blocked[0]['n']})."
    return "ℹ️ Koi actionable step nahi — deps cycle check karo."


def mark_done(tid, n):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila."
    for s in t["steps"]:
        if s["n"] == n:
            s["status"] = "done"
            s.pop("block_reason", None)
            t["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            _save(tasks)
            done = sum(1 for x in t["steps"] if x["status"] == "done")
            pct = int(100 * done / len(t["steps"]))
            extra = ""
            if done == len(t["steps"]):
                t["status"] = "done"
                _save(tasks)
                extra = f"\n🎉 PLAN {tid} POORA MUKAMMAL!"
            else:
                extra = f"\n👉 Agla: 'plan next {tid}'"
            return f"✅ Step {n} done — {done}/{len(t['steps'])} ({pct}%).{extra}"
    return f"❌ Plan {tid} me step {n} nahi mila."


def mark_blocked(tid, n, reason=""):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila."
    for s in t["steps"]:
        if s["n"] == n:
            s["status"] = "blocked"
            s["block_reason"] = (reason or "reason nahi diya")[:200]
            t["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            _save(tasks)
            return (f"🚫 Step {n} blocked: {s['block_reason']}\n"
                    f"   'plan done {tid} {n}' se hatao jab hal ho jaye.")
    return f"❌ Plan {tid} me step {n} nahi mila."


def drop(tid):
    tasks = _load()
    t = _find(tasks, tid)
    if not t:
        return f"❌ Plan #{tid} nahi mila."
    t["status"] = "dropped"
    t["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _save(tasks)
    return f"🗑️ Plan #{tid} drop/archive kar diya (record project-memory me mehfooz hai)."


def projects():
    """Project memory view (blueprint 43): har goal ka record + open tasks."""
    tasks = _load()
    if not tasks:
        return "📭 Koi project/plan record nahi — 'plan <goal>' se shuru karo."
    lines = ["📁 PROJECT MEMORY — sab plans ka record", "─" * 50]
    for t in tasks:
        done = sum(1 for s in t["steps"] if s["status"] == "done")
        lines.append(f"  #{t['id']} [{t['status']}] {t['goal'][:70]} "
                     f"({done}/{len(t['steps'])} steps, {t['created']})")
    lines.append("─" * 50)
    lines.append("Ye record kabhi delete nahi hota — planning decisions ka lifetime memory.")
    return "\n".join(lines)


def planner_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    parts = low.split()
    # Router full-sentence bhejta hai ("plan status") — "plan" prefix yahan strip
    if parts and parts[0] == "plan":
        t = t[4:].strip()
        low = t.lower()
        parts = low.split()
    if not t or parts[0] == "status":
        return status()
    if parts[0] == "projects":
        return projects()
    if parts[0] in ("approve", "manzoor"):
        if len(parts) > 1 and parts[1].isdigit():
            return approve(int(parts[1]))
        return "❌ Format: plan approve <id>"
    if parts[0] in ("show", "detail"):
        if len(parts) > 1 and parts[1].isdigit():
            return show(int(parts[1]))
        return "❌ Format: plan show <id>"
    if parts[0] == "next":
        if len(parts) > 1 and parts[1].isdigit():
            return next_step(int(parts[1]))
        return "❌ Format: plan next <id>"
    if parts[0] == "done":
        if len(parts) > 2 and parts[1].isdigit() and parts[2].isdigit():
            return mark_done(int(parts[1]), int(parts[2]))
        return "❌ Format: plan done <id> <step#>"
    if parts[0] == "blocked":
        if len(parts) > 2 and parts[1].isdigit() and parts[2].isdigit():
            reason = t.split(None, 3)[3] if len(t.split(None, 3)) > 3 else ""
            return mark_blocked(int(parts[1]), int(parts[2]), reason)
        return "❌ Format: plan blocked <id> <step#> <reason>"
    if parts[0] in ("drop", "archive", "cancel"):
        if len(parts) > 1 and parts[1].isdigit():
            return drop(int(parts[1]))
        return "❌ Format: plan drop <id>"
    # default: naya plan (prefix pehle hi strip ho chuka)
    return create_plan(t)
