"""Code.org Layer v1.0 — brain/codeorg_layer.py

Repo adopted: code-dot-org/code-dot-org (**BSD-3-Clause** — LICENSE
verbatim in `external/codeorg/LICENSE`; provenance
`external/codeorg/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no React/Node).
Core Code.org concepts implemented in pure Python:
  * Courses — CS Fundamentals A-F, CS Discoveries, CS Principles, AP CSA,
              Hour of Code
  * Lessons — within each course, with concept tags + grade level
  * Puzzles/Levels — block-based challenges, sequence/loops/conditionals/
                    functions/variables/events/debugging
  * Students — profiles with progress tracking per course/lesson/puzzle
  * Progress — completed/attempted/hints_used/attempts per puzzle
  * Concept library — sequencing, loops, conditionals, functions,
                    variables, events, debugging, abstraction
  * Puzzle runner — execute block JSON against a puzzle, check solution
  * Hints — per-puzzle hint text
  * Environments — App Lab, Game Lab, Web Lab (descriptor only)

Commands (`codeorg ...`):
    codeorg check | version | ops
    codeorg course_list | course_show <id>
    codeorg lesson_list <course> | lesson_show <course> <lesson>
    codeorg puzzle_list <lesson> | puzzle_show <lesson> <puzzle>
    codeorg student_add <name> | student_list | student_show <id>
    codeorg progress <student_id> <course> <lesson> <puzzle> <status>
    codeorg run_puzzle <puzzle_id> <blocks_json>
    codeorg concept_list | concept_show <name>
    codeorg hint <puzzle_id>
    codeorg env_list | env_show <name>
    codeorg report | stats | clean

Safety/privacy: sab local (JSON state), student/progress state persisted,
audit redacted (super_guard reuse), tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "codeorg_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "codeorg_audit.jsonl"

STUDENTS_KEEP = 200


class CodeOrgError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_CODEORG_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_CODEORG_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="codeorg", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="codeorg-education")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "courses": {}, "lessons": {}, "puzzles": {},
            "students": {}, "progress": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("courses", {})
    s.setdefault("lessons", {})
    s.setdefault("puzzles", {})
    s.setdefault("students", {})
    s.setdefault("progress", {})
    s.setdefault("runs", [])
    s.setdefault("cache", {})
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        if path.exists():
            path.unlink()
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise CodeOrgError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── built-in seed data ───────────────────────────────────────────────
_COURSES = {
    "csf-a": {"id": "csf-a", "name": "CS Fundamentals A",
              "grade": "K-1", "concepts": ["sequencing", "loops"]},
    "csf-b": {"id": "csf-b", "name": "CS Fundamentals B",
              "grade": "2-3", "concepts": ["sequencing", "loops",
                                           "conditionals"]},
    "csf-c": {"id": "csf-c", "name": "CS Fundamentals C",
              "grade": "3-4", "concepts": ["conditionals", "functions",
                                           "events"]},
    "csf-d": {"id": "csf-d", "name": "CS Fundamentals D",
              "grade": "4-5", "concepts": ["functions", "variables",
                                           "debugging"]},
    "csf-e": {"id": "csf-e", "name": "CS Fundamentals E",
              "grade": "5-6", "concepts": ["variables", "abstraction",
                                           "functions"]},
    "csf-f": {"id": "csf-f", "name": "CS Fundamentals F",
              "grade": "6+", "concepts": ["abstraction", "debugging",
                                           "variables"]},
    "csd": {"id": "csd", "name": "CS Discoveries",
            "grade": "6-10", "concepts": ["abstraction", "data",
                                          "design", "programming"]},
    "csp": {"id": "csp", "name": "CS Principles",
            "grade": "9-12", "concepts": ["abstraction", "algorithms",
                                          "data", "internet", "impact"]},
    "apcsa": {"id": "apcsa", "name": "AP CSA",
              "grade": "9-12", "concepts": ["java", "oop", "algorithms",
                                            "data structures"]},
    "hour": {"id": "hour", "name": "Hour of Code",
             "grade": "K-12", "concepts": ["sequencing", "loops"]},
}

_LESSONS = {
    "csf-a": [{"id": "a1", "course": "csf-a", "name": "Sequencing",
               "concepts": ["sequencing"], "puzzles": ["a1-p1", "a1-p2"]},
              {"id": "a2", "course": "csf-a", "name": "Loops",
               "concepts": ["loops"], "puzzles": ["a2-p1"]}],
    "csf-b": [{"id": "b1", "course": "csf-b", "name": "Conditionals",
               "concepts": ["conditionals"], "puzzles": ["b1-p1"]}],
    "csf-c": [{"id": "c1", "course": "csf-c", "name": "Functions",
               "concepts": ["functions"], "puzzles": ["c1-p1"]}],
}

_PUZZLES = {
    "a1-p1": {"id": "a1-p1", "lesson": "a1", "course": "csf-a",
              "name": "Move forward 3 steps",
              "concepts": ["sequencing"],
              "solution_blocks": ["move_forward", "move_forward",
                                  "move_forward"],
              "hint": "Use three move_forward blocks in order."},
    "a1-p2": {"id": "a1-p2", "lesson": "a1", "course": "csf-a",
              "name": "Turn right then move",
              "concepts": ["sequencing"],
              "solution_blocks": ["turn_right", "move_forward"],
              "hint": "Turn first, then move forward."},
    "a2-p1": {"id": "a2-p1", "lesson": "a2", "course": "csf-a",
              "name": "Repeat 5 times",
              "concepts": ["loops"],
              "solution_blocks": ["repeat 5", "move_forward"],
              "hint": "Put move_forward inside a repeat block."},
    "b1-p1": {"id": "b1-p1", "lesson": "b1", "course": "csf-b",
              "name": "If path ahead, move",
              "concepts": ["conditionals"],
              "solution_blocks": ["if path ahead", "move_forward"],
              "hint": "Check path ahead before moving."},
    "c1-p1": {"id": "c1-p1", "lesson": "c1", "course": "csf-c",
              "name": "Define and call function",
              "concepts": ["functions"],
              "solution_blocks": ["define_function jump", "call jump"],
              "hint": "Define jump, then call it."},
}

_CONCEPTS = {
    "sequencing": {"id": "sequencing", "name": "Sequencing",
                   "description": "Do steps one after another in order."},
    "loops": {"id": "loops", "name": "Loops",
              "description": "Repeat a block of code multiple times."},
    "conditionals": {"id": "conditionals", "name": "Conditionals",
                     "description": "Run code only when a condition is true."},
    "functions": {"id": "functions", "name": "Functions",
                  "description": "Reusable named blocks of code."},
    "variables": {"id": "variables", "name": "Variables",
                  "description": "Store and update values in named slots."},
    "events": {"id": "events", "name": "Events",
               "description": "Run code when something happens (click, key)."},
    "debugging": {"id": "debugging", "name": "Debugging",
                  "description": "Find and fix errors in code."},
    "abstraction": {"id": "abstraction", "name": "Abstraction",
                    "description": "Hide complexity behind simple interfaces."},
    "data": {"id": "data", "name": "Data",
             "description": "Collect, store, and analyze information."},
    "design": {"id": "design", "name": "Design",
               "description": "Plan how something looks and works."},
    "algorithms": {"id": "algorithms", "name": "Algorithms",
                   "description": "Step-by-step procedure to solve a problem."},
}

_ENVS = {
    "applab": {"id": "applab", "name": "App Lab",
               "description": "Design and code apps with JavaScript blocks."},
    "gamelab": {"id": "gamelab", "name": "Game Lab",
                "description": "Make animations and games with sprites."},
    "weblab": {"id": "weblab", "name": "Web Lab",
               "description": "Build web pages with HTML and CSS."},
}


def _student_default(name: str) -> Dict[str, Any]:
    return {"id": str(uuid.uuid4())[:8], "name": name,
            "courses": {}, "created_at": _now()}


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "codeorg", "version": VERSION,
            "ops": ["course_list", "course_show", "lesson_list",
                    "lesson_show", "puzzle_list", "puzzle_show",
                    "student_add", "student_list", "student_show",
                    "progress", "run_puzzle", "concept_list",
                    "concept_show", "hint", "env_list", "env_show",
                    "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "codeorg", "version": VERSION,
            "port": "oktimas-native-zero-deps"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "courses": list(_COURSES.keys()),
            "concepts": list(_CONCEPTS.keys()),
            "envs": list(_ENVS.keys())}


def op_course_list(state: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "courses": list(_COURSES.values()),
            "count": len(_COURSES)}


def op_course_show(state: Dict[str, Any], cid: str) -> Dict[str, Any]:
    if cid not in _COURSES:
        raise CodeOrgError("no_course", "course '%s' nahi mila" % cid)
    return {"ok": True, "course": _COURSES[cid]}


def op_lesson_list(state: Dict[str, Any], course: str) -> Dict[str, Any]:
    if course not in _COURSES:
        raise CodeOrgError("no_course", "course '%s' nahi mila" % course)
    lessons = _LESSONS.get(course, [])
    return {"ok": True, "course": course, "lessons": lessons,
            "count": len(lessons)}


def op_lesson_show(state: Dict[str, Any], course: str, lesson: str) -> Dict[str, Any]:
    if course not in _COURSES:
        raise CodeOrgError("no_course", "course '%s' nahi mila" % course)
    for l in _LESSONS.get(course, []):
        if l["id"] == lesson:
            return {"ok": True, "course": course, "lesson": l}
    raise CodeOrgError("no_lesson", "lesson '%s' nahi mila" % lesson)


def op_puzzle_list(state: Dict[str, Any], lesson: str) -> Dict[str, Any]:
    puzzles = [p for p in _PUZZLES.values() if p["lesson"] == lesson]
    return {"ok": True, "lesson": lesson, "puzzles": puzzles,
            "count": len(puzzles)}


def op_puzzle_show(state: Dict[str, Any], lesson: str, puzzle: str) -> Dict[str, Any]:
    if puzzle not in _PUZZLES:
        raise CodeOrgError("no_puzzle", "puzzle '%s' nahi mila" % puzzle)
    return {"ok": True, "lesson": lesson, "puzzle": _PUZZLES[puzzle]}


def op_student_add(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if not name or not name.strip():
        raise CodeOrgError("empty_name", "student name chahiye")
    name = name.strip()
    students = state.setdefault("students", {})
    for s in students.values():
        if s["name"].lower() == name.lower():
            raise CodeOrgError("dup_student", "student '%s' pehle se hai" % name)
    stu = _student_default(name)
    students[stu["id"]] = stu
    save_state(state)
    return {"ok": True, "student": stu}


def op_student_list(state: Dict[str, Any]) -> Dict[str, Any]:
    students = state.setdefault("students", {})
    return {"ok": True, "students": list(students.values()),
            "count": len(students)}


def op_student_show(state: Dict[str, Any], sid: str) -> Dict[str, Any]:
    students = state.setdefault("students", {})
    if sid not in students:
        raise CodeOrgError("no_student", "student '%s' nahi mila" % sid)
    return {"ok": True, "student": students[sid]}


def op_progress(state: Dict[str, Any], sid: str, course: str, lesson: str,
                puzzle: str, status: str) -> Dict[str, Any]:
    students = state.setdefault("students", {})
    if sid not in students:
        raise CodeOrgError("no_student", "student '%s' nahi mila" % sid)
    progress = state.setdefault("progress", {})
    key = "{s}|{c}|{l}|{p}".format(s=sid, c=course, l=lesson, p=puzzle)
    progress[key] = {"student": sid, "course": course, "lesson": lesson,
                     "puzzle": puzzle, "status": status, "ts": _now()}
    students[sid].setdefault("courses", {}).setdefault(course, {})[lesson] = puzzle
    save_state(state)
    return {"ok": True, "student": sid, "puzzle": puzzle, "status": status}


def op_run_puzzle(state: Dict[str, Any], puzzle_id: str,
                  blocks_json: str = "[]") -> Dict[str, Any]:
    if puzzle_id not in _PUZZLES:
        raise CodeOrgError("no_puzzle", "puzzle '%s' nahi mila" % puzzle_id)
    try:
        blocks = json.loads(blocks_json) if blocks_json else []
    except Exception as exc:
        raise CodeOrgError("bad_json", "blocks_json parse fail: %s" % exc)
    if not isinstance(blocks, list):
        raise CodeOrgError("bad_json", "blocks ek list hona chahiye")
    puzzle = _PUZZLES[puzzle_id]
    solution = puzzle.get("solution_blocks", [])
    # simple check: does user's block list match solution (order matters)
    user_types = [b if isinstance(b, str) else b.get("type", "") for b in blocks]
    correct = user_types == solution
    result = {"ok": True, "puzzle": puzzle_id, "correct": correct,
              "expected": solution, "got": user_types,
              "hint": puzzle.get("hint", "")}
    state.setdefault("runs", []).append({"op": "run_puzzle", "puzzle": puzzle_id,
                                         "correct": correct, "ts": _now()})
    save_state(state)
    return result


def op_concept_list(state: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "concepts": list(_CONCEPTS.values()),
            "count": len(_CONCEPTS)}


def op_concept_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if name not in _CONCEPTS:
        raise CodeOrgError("no_concept", "concept '%s' nahi mila" % name)
    return {"ok": True, "concept": _CONCEPTS[name]}


def op_hint(state: Dict[str, Any], puzzle_id: str) -> Dict[str, Any]:
    if puzzle_id not in _PUZZLES:
        raise CodeOrgError("no_puzzle", "puzzle '%s' nahi mila" % puzzle_id)
    return {"ok": True, "puzzle": puzzle_id,
            "hint": _PUZZLES[puzzle_id].get("hint", "")}


def op_env_list(state: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "envs": list(_ENVS.values()), "count": len(_ENVS)}


def op_env_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if name not in _ENVS:
        raise CodeOrgError("no_env", "environment '%s' nahi mila" % name)
    return {"ok": True, "env": _ENVS[name]}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_codeorg_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "course_list":
            return op_course_list(state)
        if op == "course_show":
            return op_course_show(state, kwargs.get("id", ""))
        if op == "lesson_list":
            return op_lesson_list(state, kwargs.get("course", ""))
        if op == "lesson_show":
            return op_lesson_show(state, kwargs.get("course", ""),
                                  kwargs.get("lesson", ""))
        if op == "puzzle_list":
            return op_puzzle_list(state, kwargs.get("lesson", ""))
        if op == "puzzle_show":
            return op_puzzle_show(state, kwargs.get("lesson", ""),
                                  kwargs.get("puzzle", ""))
        if op == "student_add":
            return op_student_add(state, kwargs.get("name", ""))
        if op == "student_list":
            return op_student_list(state)
        if op == "student_show":
            return op_student_show(state, kwargs.get("id", ""))
        if op == "progress":
            return op_progress(state, kwargs.get("student_id", ""),
                               kwargs.get("course", ""),
                               kwargs.get("lesson", ""),
                               kwargs.get("puzzle", ""),
                               kwargs.get("status", "completed"))
        if op == "run_puzzle":
            return op_run_puzzle(state, kwargs.get("puzzle_id", ""),
                                 kwargs.get("blocks_json", "[]"))
        if op == "concept_list":
            return op_concept_list(state)
        if op == "concept_show":
            return op_concept_show(state, kwargs.get("name", ""))
        if op == "hint":
            return op_hint(state, kwargs.get("puzzle_id", ""))
        if op == "env_list":
            return op_env_list(state)
        if op == "env_show":
            return op_env_show(state, kwargs.get("name", ""))
        if op == "report":
            return {"ok": True,
                    "courses": len(_COURSES),
                    "lessons": sum(len(v) for v in _LESSONS.values()),
                    "puzzles": len(_PUZZLES),
                    "students": len(state.get("students", {})),
                    "progress_records": len(state.get("progress", {})),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "courses": len(_COURSES),
                    "concepts": len(_CONCEPTS),
                    "envs": len(_ENVS),
                    "students": len(state.get("students", {})),
                    "progress": len(state.get("progress", {}))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["course_list", "course_show", "lesson_list",
                        "lesson_show", "puzzle_list", "puzzle_show",
                        "student_add", "student_list", "student_show",
                        "progress", "run_puzzle", "concept_list",
                        "concept_show", "hint", "env_list", "env_show",
                        "report", "stats", "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_codeorg(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_codeorg_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ Code.org: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ Code.org error: {err}".format(err=result.get("error", result))
    except CodeOrgError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ Code.org error: {code} — {msg}".format(code=exc.code,
                                                          msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ Code.org error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def codeorg_command(text: str) -> str:
    """master_brain route: 'codeorg <op> ...'"""
    parts = text.strip().split(None, 1)
    op = parts[0] if parts else "check"
    rest = parts[1] if len(parts) > 1 else ""
    kwargs: Dict[str, str] = {}
    for token in rest.split():
        if "=" in token:
            k, _, v = token.partition("=")
            kwargs[k] = v
        else:
            kwargs.setdefault("name", token)
    return tool_codeorg(op, **kwargs)
