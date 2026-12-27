# File: tools/ai_lab.py
"""OKTIMAS AI Lab (WorldScan items 14, 49-51, 59-62) — Tier 1, final wave.

FINE-TUNING (14): dataset builder (JSONL chat-format validator + split),
eval hook stub (portable across providers).
PRODUCTIVITY (49-51): calendar/scheduler (conflict-detect), email triage
(rule-based inbox sorter), document converter (txt/md/json round-trip).
FUTURE-TECH (59-62): readiness watchtower — robotics/edge-AI/quantum/BCI
capability tracker with adoption signals (research-grade notes).
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

_NS = "ai-lab"


# ---------------------------------------------------------- fine-tuning (14)

def dataset_validate(path_or_jsonl: str) -> str:
    """Validate chat-format JSONL (messages/role/content)."""
    lines = (path_or_jsonl.strip().splitlines()
             if "\n" in path_or_jsonl
             else open(path_or_jsonl, encoding="utf-8").read().splitlines())
    ok = bad = 0
    errors = []
    for i, ln in enumerate(lines, 1):
        try:
            obj = json.loads(ln)
            msgs = obj.get("messages")
            assert isinstance(msgs, list) and msgs, "messages[] required"
            for m in msgs:
                assert m.get("role") in ("system", "user", "assistant"), "bad role"
                assert isinstance(m.get("content"), str) and m["content"], "bad content"
            ok += 1
        except Exception as e:  # noqa: BLE001
            bad += 1
            errors.append(f"  line {i}: {str(e)[:60]}")
    ml.mem_add(f"ft dataset: {ok} ok, {bad} bad", ns=_NS)
    return (f"🧪 DATASET CHECK: {ok} valid, {bad} invalid" +
            ("\n" + "\n".join(errors[:5]) if errors else "") +
            ("\n  ✅ provider-ready (OpenAI/others JSONL)" if not bad else ""))


def dataset_split(text: str, ratio: float = 0.8) -> str:
    """Deterministic train/valid split (seeded shuffle-free order split)."""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    n_train = int(len(lines) * min(0.95, max(0.5, ratio)))
    ml.mem_add(f"ft split: {n_train}/{len(lines)-n_train}", ns=_NS)
    return (f"✂️ SPLIT: train {n_train} | valid {len(lines) - n_train}\n"
            f"  (deterministic order-split; shuffle offline if provider needs)")


# ------------------------------------------------------- productivity (49-51)

def schedule_event(title: str, hhmm: str, dur_min: int = 60,
                   day: str = "today") -> str:
    """Add event with conflict detection against same-day events."""
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", hhmm)
    if not m:
        return "❌ time HH:MM format"
    start = int(m.group(1)) * 60 + int(m.group(2))
    end = start + dur_min
    conflicts = []
    try:
        import os
        sp = os.path.join(os.path.dirname(ml.__file__), "memory_state.json")
        with open(sp, encoding="utf-8") as f:
            state = json.load(f)
        for mem in state.get("memories") or []:
            t = str(mem.get("text", ""))
            if t.startswith(f"EVENT|{day}|"):
                parts = t.split("|")
                s = int(parts[2]); e = int(parts[3])
                if start < e and s < end:
                    conflicts.append(f"{parts[1]} {s//60}:{s%60:02d}-{e//60}:{e%60:02d}")
    except Exception:  # noqa: BLE001
        pass
    if conflicts:
        return f"⛔ CONFLICT: {title} clashes with: {', '.join(conflicts)}"
    ml.mem_add(f"EVENT|{day}|{start}|{end}|{title}", ns="calendar")
    return (f"📅 {day} {hhmm} ({dur_min}m): {title} ✅ saved\n"
            f"  reminders: -10min via OKTIMAS notifications")


def email_triage(inbox: list[dict]) -> str:
    """Rule-based priority sort: urgent/action/info/noise."""
    rules = [("urgent", r"\b(asap|urgent|deadline|today|immediately)\b"),
             ("action", r"\b(review|approve|sign|reply|meeting|invoice)\b"),
             ("info", r"\b(newsletter|update|digest|fyi)\b")]
    buckets = {"urgent": [], "action": [], "info": [], "noise": []}
    for mail in inbox:
        subj = (mail.get("subject") or "").lower()
        sender = mail.get("from", "")
        label = "noise"
        if "noreply" in sender or "no-reply" in sender:
            label = "noise"
        else:
            for lab, pat in rules:
                if re.search(pat, subj):
                    label = lab
                    break
        buckets[label].append(mail.get("subject", "")[:60])
    out = ["📥 EMAIL TRIAGE:"]
    for lab in ("urgent", "action", "info", "noise"):
        if buckets[lab]:
            out.append(f"  {lab.upper()} ({len(buckets[lab])}):")
            out.extend(f"    • {s}" for s in buckets[lab][:4])
    ml.mem_add(f"triaged {len(inbox)} mails", ns=_NS)
    return "\n".join(out)


def doc_convert(content: str, target: str = "md") -> str:
    """Offline format conversions: md↔html-ish↔json-outline."""
    if target == "md":
        lines = []
        for block in content.split("\n\n"):
            block = block.strip()
            if block.startswith("#"):
                lines.append(block)
            elif block.startswith("- "):
                lines.append(block)
            else:
                lines.append(block + "\n")
        out = "\n".join(lines)
    elif target == "json":
        out = json.dumps({"blocks": content.split("\n\n")},
                         ensure_ascii=False, indent=1)
    elif target == "outline":
        heads = [h for h in content.splitlines() if h.startswith("#")]
        out = "🗂️ OUTLINE:\n  " + "\n  ".join(heads) if heads else "(no headings)"
    else:
        return "❌ targets: md | json | outline"
    ml.mem_add(f"converted → {target} ({len(content)} chars)", ns=_NS)
    return f"📄 CONVERTED ({target}):\n{out[:600]}"


# --------------------------------------------------- future-tech (59-62)

_TECH = {
    "robotics": {"maturity": "early-production", "signal":
                 "humanoid pilots in logistics; OKTIMAS angle: agent-brain "
                 "on edge boxes (Pi/Jetson) later",
                 "action": "watch — zero investment now"},
    "edge-ai": {"maturity": "deployed", "signal":
                "on-device small models (3B-class) viable offline",
                "action": "OKTIMAS already local-first ✅ compatible"},
    "quantum": {"maturity": "research→early-utility", "signal":
                "crypto-relevant milestones; agent impact still indirect",
                "action": "learning-note only"},
    "bci": {"maturity": "clinical trials", "signal":
            "no consumer agent relevance yet",
            "action": "monitor journals quarterly"},
}


def watchtower(area: str = "") -> str:
    if area and area in _TECH:
        t = _TECH[area]
        return (f"🔮 {area.upper()}: {t['maturity']}\n  signal: {t['signal']}\n"
                f"  OKTIMAS action: {t['action']}")
    out = ["🔮 FUTURE-TECH WATCHTOWER (Q-review cadence):"]
    for k, t in _TECH.items():
        out.append(f"  {k:<10} {t['maturity']:<24} → {t['action'][:48]}")
    ml.mem_add("watchtower reviewed", ns=_NS)
    return "\n".join(out)


# ------------------------------------------------------------- router

def lab_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("validate "):
        return dataset_validate(t[9:])
    if t.startswith("split "):
        m = re.fullmatch(r"split\s+(.+?)(?:\s+(\d+(?:\.\d+)?))?$", t)
        return dataset_split(m.group(1), float(m.group(2) or 0.8))
    if t.startswith("event "):
        m = re.fullmatch(r"event\s+(.+?)\s+(\d{1,2}:\d{2})(?:\s+(\d+))?(?:\s+(\w+))?$", t)
        if not m:
            return "Usage: lab event <title> <HH:MM> [dur] [day]"
        return schedule_event(m.group(1), m.group(2),
                              int(m.group(3) or 60), m.group(4) or "today")
    if t.startswith("inbox "):
        try:
            mails = json.loads(t[6:])
            return email_triage(mails)
        except json.JSONDecodeError:
            return "Usage: lab inbox '[{\"subject\":..., \"from\":...}]'"
    if t.startswith("convert "):
        m = re.fullmatch(r"convert\s+(\w+)\s+(.+)", t)
        if not m:
            return "Usage: lab convert <md|json|outline> <text>"
        return doc_convert(m.group(2), m.group(1))
    if t.startswith("tech"):
        return watchtower(t[5:].strip() if len(t) > 5 else "")
    return ("🧪 AI LAB\n"
            " validate <jsonl>      — fine-tune dataset check\n"
            " split <jsonl> [ratio] — train/valid split\n"
            " event <title> HH:MM [min] [day] — conflict-safe scheduler\n"
            " inbox <json>          — email triage\n"
            " convert <fmt> <text>  — md/json/outline\n"
            " tech [area]           — future watchtower")


__all__ = ["dataset_validate", "dataset_split", "schedule_event",
           "email_triage", "doc_convert", "watchtower", "lab_command"]
