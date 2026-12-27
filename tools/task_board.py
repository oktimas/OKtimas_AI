#!/usr/bin/env python
"""
Task Board — local task tracker with strict validation.

Features:
- Add / list / update tasks (todo / in_progress / done)
- JSON storage with atomic writes
- Strict validation: title, priority, ISO due date, description length
- Safe IDs (8 hex chars) — path traversal aur injection reject
- `task_board_command` for MasterBrain routing:
    task add | <title> | <description> | <priority> | <due>
    task board [status]
    task status | <id> | <status>
"""
import json
import os
import re
import tempfile
import time
import uuid
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_TASKS_FILE = os.path.join(BASE_DIR, "brain", "task_board.json")

VALID_PRIORITIES = ("low", "medium", "high")
VALID_STATUSES = ("todo", "in_progress", "done")
_ID_RE = re.compile(r"^[0-9a-f]{8}$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_DESCRIPTION = 2000
MAX_TITLE = 200


def _load():
    if not os.path.isfile(_TASKS_FILE):
        return []
    try:
        with open(_TASKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _save(tasks):
    """Atomic-ish write: temp file + replace. May raise OSError."""
    os.makedirs(os.path.dirname(_TASKS_FILE), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="tasks_", suffix=".json",
                               dir=os.path.dirname(_TASKS_FILE))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        os.replace(tmp, _TASKS_FILE)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _valid_due_date(value):
    if not value:
        return True
    if not _DATE_RE.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _validate(title, description, priority, due_date):
    if not isinstance(title, str) or not title.strip():
        return "Title zaroori hai."
    if len(title.strip()) > MAX_TITLE:
        return "Title bohat lamba hai (max %d)." % MAX_TITLE
    if priority not in VALID_PRIORITIES:
        return "Priority invalid — low / medium / high mein se ek do."
    if due_date and not _valid_due_date(due_date):
        return "Due date invalid — YYYY-MM-DD format do (calendar date sahi ho)."
    if not isinstance(description, str):
        return "Description text hona chahiye."
    if len(description) > MAX_DESCRIPTION:
        return "Description bohat lambi hai (max %d chars)." % MAX_DESCRIPTION
    return None


def add_task(title, description="", priority="medium", due_date=""):
    """Add a task. Returns {'ok': bool, 'task': {...}} or {'ok': False, 'error': ...}."""
    title = (title or "").strip() if isinstance(title, str) else title
    description = (description or "").strip() if isinstance(description, str) else description
    due_date = (due_date or "").strip() if isinstance(due_date, str) else due_date
    error = _validate(title, description, priority, due_date)
    if error:
        return {"ok": False, "error": error}

    task = {
        "id": uuid.uuid4().hex[:8],
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": due_date,
        "status": "todo",
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    tasks = _load()
    tasks.append(task)
    try:
        _save(tasks)
    except OSError as e:
        return {"ok": False, "error": "Save fail: %s" % e}
    return {"ok": True, "task": task}


def list_tasks(status=None):
    tasks = _load()
    if status is not None:
        if status not in VALID_STATUSES:
            return {"ok": False, "error": "Status invalid: %s" % status,
                    "tasks": []}
        tasks = [t for t in tasks if t.get("status") == status]
    return {"ok": True, "tasks": tasks}


def update_task(task_id, status=None, title=None, description=None,
                priority=None, due_date=None):
    if not isinstance(task_id, str) or not _ID_RE.match(task_id):
        return {"ok": False, "error": "Task id invalid."}
    if status is not None and status not in VALID_STATUSES:
        return {"ok": False, "error": "Status invalid — todo / in_progress / done."}

    tasks = _load()
    target = None
    for t in tasks:
        if t.get("id") == task_id:
            target = t
            break
    if target is None:
        return {"ok": False, "error": "Task nahi mila: %s" % task_id}

    changed = False
    if status is not None:
        target["status"] = status
        changed = True
    if title is not None:
        if not isinstance(title, str) or not title.strip():
            return {"ok": False, "error": "Title khali nahi ho sakta."}
        target["title"] = title.strip()
        changed = True
    if description is not None:
        if not isinstance(description, str) or len(description) > MAX_DESCRIPTION:
            return {"ok": False, "error": "Description invalid."}
        target["description"] = description.strip()
        changed = True
    if priority is not None:
        if priority not in VALID_PRIORITIES:
            return {"ok": False, "error": "Priority invalid."}
        target["priority"] = priority
        changed = True
    if due_date is not None:
        if due_date and not _valid_due_date(due_date):
            return {"ok": False, "error": "Due date invalid."}
        target["due_date"] = due_date.strip() if isinstance(due_date, str) else due_date
        changed = True

    if not changed:
        return {"ok": False, "error": "Koi field change nahi ki."}
    target["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        _save(tasks)
    except OSError as e:
        return {"ok": False, "error": "Save fail: %s" % e}
    return {"ok": True, "task": target}


def _format_task(t):
    due = (" due %s" % t["due_date"]) if t.get("due_date") else ""
    return "• [%s] %s (%s)%s — id %s" % (
        t.get("status", "todo"), t.get("title", ""),
        t.get("priority", "medium"), due, t.get("id", ""))


# ------------------------------------------------- goal -> steps (Stage 2)
_FALLBACK_STEPS = (
    ("Goal saaf likho", "Ek line mein kamyab ka kya chehra hoga (measure)?"),
    ("Todo toRna", "Goal ko 3-5 chhote, poore-hone-wale steps mein baanto."),
    ("Sab se mushkil pehle", "Sab se bada risk/kaam pehle karo — baqi aasan hai."),
    ("Chhota test", "Har step ke baad chhota check — chalte fix hota hai."),
    ("Deadline + review", "Date rakho aur aakhir mein 5-min review (kya seekha)."),
)


def plan_goal(goal):
    """Goal ko suggested milestones/steps mein toRo.
    Pehle mind.plan (LLM, offline-fallback honest template). Sirf
    SUGGESTION deta hai — koi task auto-create NAHI hota."""
    goal = str(goal or "").strip()[:300]
    if not goal:
        return {"ok": False, "error": "goal khali"}
    try:
        from brain.mind import plan as mind_plan
        r = mind_plan(goal)
        ms = r.get("milestones") or []
        if ms:
            return {"ok": True, "source": "mind", "goal": goal,
                    "milestones": [
                        {"name": str(m.get("name", ""))[:100],
                         "steps": [str(x)[:200] for x in
                                   (m.get("steps") or [])[:6]],
                         "success": str(m.get("success", ""))[:150]}
                        for m in ms[:6]]}
    except Exception:
        pass  # LLM down -> honest fallback
    return {"ok": True, "source": "template", "goal": goal,
            "milestones": [{"name": n, "steps": [s], "success": ""}
                           for n, s in _FALLBACK_STEPS]}


def _format_plan(p):
    src = ("mind (LLM soch)" if p["source"] == "mind"
           else "template (offline — honest fallback)")
    lines = ["🧭 Goal: %s\n   [source: %s]" % (p["goal"], src)]
    for i, m in enumerate(p["milestones"], 1):
        lines.append("%d) %s" % (i, m["name"]))
        for s in m["steps"]:
            lines.append("   - %s" % s)
        if m.get("success"):
            lines.append("   ✓ kamyabi: %s" % m["success"])
    lines.append("(ye SUGGESTIONS hain — task banane ke liye "
                 "'task plan-apply' ya 'task add' use karo)")
    return "\n".join(lines)


def plan_apply(goal):
    """Suggested milestones ko REAL tasks bana do (todo, medium)."""
    p = plan_goal(goal)
    if not p["ok"]:
        return p
    made = []
    for m in p["milestones"]:
        title = ("[%s] %s" % (p["goal"][:30], m["name"]))[:200]
        desc = ("; ".join(m["steps"]))[:MAX_DESCRIPTION]
        r = add_task(title, desc, "medium", "")
        if r["ok"]:
            made.append(r["task"]["id"])
    return {"ok": bool(made), "created": made, "count": len(made),
            "source": p["source"]}


def task_board_command(text):
    """Route `task ...` commands. Returns string or None (not a task command)."""
    if not isinstance(text, str):
        return None
    raw = text.strip()
    if not raw.lower().startswith("task"):
        return None
    parts = [p.strip() for p in raw.split("|")]
    head = parts[0].lower().split()

    if len(head) < 2:
        return None
    sub = head[1]

    if sub == "add":
        if len(parts) < 2 or not parts[1]:
            return "Format: task add | <title> | <description> | <priority> | <due>"
        title = parts[1]
        description = parts[2] if len(parts) > 2 else ""
        priority = parts[3].lower() if len(parts) > 3 and parts[3] else "medium"
        due_date = parts[4] if len(parts) > 4 else ""
        result = add_task(title, description, priority, due_date)
        if not result["ok"]:
            return "❌ %s" % result["error"]
        t = result["task"]
        return "✅ Task add ho gaya: %s (id: %s)" % (t["title"], t["id"])

    if sub in ("board", "list"):
        status = parts[1].lower() if len(parts) > 1 and parts[1] else None
        result = list_tasks(status)
        if not result["ok"]:
            return "❌ %s" % result["error"]
        tasks = result["tasks"]
        if not tasks:
            return "📋 Task board khali hai."
        return "📋 Task Board (%d):\n%s" % (
            len(tasks), "\n".join(_format_task(t) for t in tasks))

    if sub == "status":
        if len(parts) < 3:
            return "Format: task status | <id> | <status>"
        result = update_task(parts[1], status=parts[2].lower())
        if not result["ok"]:
            return "❌ %s" % result["error"]
        t = result["task"]
        return "✅ Task %s status: %s" % (t["id"], t["status"])

    if sub == "remind":
        # Stage-2 safety: external reminder = approval-ke-bagher NAHI
        return ("⏸ External reminder (phone/OS alarm/teesri app) sirf "
                "parent/guardian ki approval ke baad — abhi ye task "
                "board par rehne do: 'task add | <title> | ... | <due>'")

    if sub == "plan":
        if len(parts) < 2 or not parts[1]:
            return "Format: task plan | <goal>"
        p = plan_goal(parts[1])
        if not p["ok"]:
            return "❌ %s" % p["error"]
        return _format_plan(p)

    if sub == "plan-apply":
        if len(parts) < 2 or not parts[1]:
            return "Format: task plan-apply | <goal>"
        r = plan_apply(parts[1])
        if not r["ok"]:
            return "❌ Plan apply fail (koi task nahi bana)."
        return ("✅ %d suggested tasks bane (todo, medium) — ids: %s "
                "[source: %s]" % (r["count"], ", ".join(r["created"][:6]),
                                  r["source"]))

    return None


if __name__ == "__main__":
    import tempfile as _tf
    old = _TASKS_FILE
    _TASKS_FILE = os.path.join(_tf.mkdtemp(), "tasks.json")
    print(task_board_command("task add | Demo task | Testing | high | 2026-12-01"))
    print(task_board_command("task board"))
    print(task_board_command("task status | 00000000 | done"))
    _TASKS_FILE = old
