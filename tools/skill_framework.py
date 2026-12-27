# File: tools/skill_framework.py
"""OKTIMAS Skill Framework (Wave-5 repos #45/#50 patterns) — Tier 1.

mattpocock/skills-inspired behavioral skill loader: markdown skill files
from skills/<name>/ with structured extraction (headings/density).
Zero deps, deterministic; extends existing medsci/legal/marketing packs.

Also: supervision-inspired CHECK-RESULT schema for agent outputs
(detected/detections/confidence/failreason) — uniform across tools.
"""
from __future__ import annotations

import json
import os
import re

from brain import memory_layer as ml

_SKILLS_DIR = os.path.normpath(os.path.join(os.path.dirname(ml.__file__),
                                            "..", "skills"))


def skill_list() -> list:
    out = []
    for name in sorted(os.listdir(_SKILLS_DIR)):
        p = os.path.join(_SKILLS_DIR, name)
        if not os.path.isdir(p):
            continue
        md = next((f for f in os.listdir(p)
                   if f.lower() in ("skill.md", "readme.md")), None)
        if md:
            try:
                head = open(os.path.join(p, md), encoding="utf-8").read(400)
                desc = re.sub(r"#|\n", " ",
                              head.split("\n")[1 if head.startswith("#") else 0])[:80]
            except Exception:  # noqa: BLE001
                desc = ""
            out.append({"skill": name, "file": md, "desc": desc.strip()})
    return out


def skill_load(name: str) -> str:
    p = os.path.join(_SKILLS_DIR, name)
    if not os.path.isdir(p):
        avail = ", ".join(s["skill"] for s in skill_list())
        return "❌ skill '%s' nahi — available: %s" % (name, avail)
    md = next((f for f in os.listdir(p)
               if f.lower() in ("skill.md", "readme.md")), None)
    if not md:
        return "⚠️ '%s' folder hai lekin skill.md/readme missing" % name
    body = open(os.path.join(p, md), encoding="utf-8", errors="replace").read()
    headings = re.findall(r"^#{1,3}\s+(.+)$", body, flags=re.M)[:12]
    ml.mem_add("skill load: %s (%d chars)" % (name, len(body)), ns="skills")
    return ("📖 SKILL '%s' (%s, %d chars):\n  structure: %d sections\n%s"
            % (name, md, len(body), len(headings),
               "\n".join("  • " + h for h in headings[:8])))


def check_result(detected: bool, detections=None, failreason: str = "") -> dict:
    """supervision-style uniform result schema."""
    return {"detected": bool(detected),
            "detections": detections or [],
            "confidence": 0.9 if detected else 0.0,
            "failreason": failreason or (None if detected else "not detected")}


def skill_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("list"):
        rows = skill_list()
        return ("🧩 %d skills:\n  " % len(rows) +
                "\n  ".join("%s — %s" % (s["skill"], s["desc"][:40])
                            for s in rows))
    if t.startswith("load "):
        return skill_load(t[5:])
    if t.startswith("check "):
        return json.dumps(check_result(True, [{"label": "demo"}]), indent=1)
    return "🧩 SKILL FRAMEWORK\n list | load <name> | check (schema demo)"


__all__ = ["skill_list", "skill_load", "check_result", "skill_command"]
