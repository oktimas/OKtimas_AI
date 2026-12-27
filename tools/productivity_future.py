# File: tools/productivity_future.py
"""OKTIMAS Wave-4 finale (WorldScan items 14, 49-51, 59-62) — Tier 1.

FINE-TUNE DATASET BUILDER (14): JSONL export (prompt/response pairs from
memory), train/val split, dedupe — OpenAI/HF-format compatible.
PRODUCTIVITY (49-51): smart scheduler (conflict-free slots), email triage
(rules + priority lanes, draft-only), document converter (txt/md/json
transforms, pdf/office hooks optional).
FUTURE-TECH WATCHTOWER (59-62): readiness tracker + learning roadmap for
robotics / edge-AI / quantum / BCI (what to learn now vs later).
"""
from __future__ import annotations

import json
import os
import re
import time

from brain import memory_layer as ml

_NS = "productivity"


# ------------------------------------------------- 14: fine-tune datasets

def dataset_collect(source_ns: str, min_len: int = 20) -> str:
    """Collect memory rows into a JSONL fine-tune draft (prompt/response)."""
    try:
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:  # noqa: BLE001
        return "❌ memory store unavailable"
    items = state.get("memories") or state.get("items") or []
    pairs, seen = [], set()
    for m in items:
        if m.get("ns") != source_ns:
            continue
        text = str(m.get("text", "")).strip()
        if len(text) < min_len or text in seen:
            continue
        seen.add(text)
        pairs.append({"messages": [
            {"role": "system", "content": "You are OKTIMAS, a helpful, safe AI agent."},
            {"role": "user", "content": text[:180]},
            {"role": "assistant", "content": text[:500]},
        ]})
    if not pairs:
        return f"📭 ns '{source_ns}' mein {min_len}+ char rows nahi"
    n_val = max(1, len(pairs) // 10)
    val, train = pairs[:n_val], pairs[n_val:]
    out_dir = os.path.join("data", "datasets")
    os.makedirs(out_dir, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    tp, vp = (os.path.join(out_dir, f"train_{stamp}.jsonl"),
              os.path.join(out_dir, f"val_{stamp}.jsonl"))
    for path, data in ((tp, train), (vp, val)):
        with open(path, "w", encoding="utf-8") as f:
            for row in data:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    ml.mem_add(f"dataset {source_ns}: {len(train)} train / {len(val)} val",
               ns=_NS)
    return (f"🧠 DATASET READY ({source_ns}):\n"
            f"  train: {tp} ({len(train)} pairs)\n"
            f"  val:   {vp} ({len(val)} pairs)\n"
            f"  format: chat-JSONL (OpenAI/HF compatible)\n"
            f"  note: fine-tuning GPU-heavy — hosted run needs approval")


# ------------------------------------------------- 49: smart scheduler

def schedule_smart(tasks: list[str], busy: list[tuple[int, int]] = None,
                   day_start: int = 9, day_end: int = 21,
                   slot_min: int = 45) -> str:
    """Greedy conflict-free schedule (energy-aware ordering)."""
    busy = busy or []
    slots, t = [], day_start
    while t + slot_min / 60 <= day_end:
        if not any(bs < t + slot_min / 60 and t < be for bs, be in busy):
            slots.append(round(t, 2))
        t += slot_min / 60
    if not slots:
        return "📅 din bhar booked — kal try karo"
    # energy heuristic: hard tasks in morning slots
    out = [f"📅 SMART SCHEDULE ({day_start}:00–{day_end}:00):"]
    for task, slot in zip(sorted(tasks, key=len, reverse=True), slots[:len(tasks)]):
        hh = int(slot)
        mm = int((slot - hh) * 60)
        out.append(f"  {hh:02d}:{mm:02d} — {task}")
    ml.mem_add(f"schedule {len(tasks)} tasks", ns=_NS)
    return "\n".join(out)


# ------------------------------------------------- 50: email triage

_TRIAGE_RULES = [
    ("invoice", 2, "💳 billing lane"),
    ("meeting|call|zoom", 2, "🗓️ calendar lane"),
    ("urgent|asap|deadline", 1, "🔥 URGENT"),
    ("newsletter|digest|promo", 4, "📰 newsletter bucket"),
    ("application|proposal", 3, "📨 proposals"),
]


def email_triage(subject: str, sender: str = "") -> str:
    low = (subject + " " + sender).lower()
    prio, lane = 3, "📥 general inbox"
    for pat, p, ln in _TRIAGE_RULES:
        if re.search(pat, low):
            prio, lane = p, ln
            break
    reply = "DRAFT later" if prio >= 3 else "DRAFT now (needs approval to send)"
    ml.mem_add(f"triage[{prio}]: {subject[:60]}", ns=_NS)
    return (f"📬 P{prio} {lane}\n  subject: {subject[:80]}\n"
            f"  action: {reply} — kabhi auto-send nahi")


# ------------------------------------------------- 51: doc converter

def doc_convert(input_path: str, out_format: str = "md") -> str:
    """txt/md/json transforms; heavier formats (pdf/docx) pluggable."""
    if not os.path.exists(input_path):
        return f"❌ file nahi mili: {input_path}"
    ext = os.path.splitext(input_path)[1].lower()
    fmt_map = {".txt": "text", ".md": "text", ".json": "json"}
    if ext == ".json":
        with open(input_path, encoding="utf-8") as f:
            data = json.load(f)
    else:
        with open(input_path, encoding="utf-8") as f:
            data = f.read()
    out_dir = os.path.join("data", "converted")
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(input_path))[0]
    out = os.path.join(out_dir, f"{stem}.{out_format}")
    if out_format == "json":
        payload = {"source": input_path, "chars": len(str(data)),
                   "lines": str(data).count("\n") + 1}
        with open(out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
    elif out_format == "html":
        html = ("<html><head><meta charset='utf-8'></head><body><pre>" +
                str(data).replace("<", "&lt;") + "</pre></body></html>")
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    else:
        with open(out, "w", encoding="utf-8") as f:
            f.write(str(data))
    ml.mem_add(f"convert {os.path.basename(input_path)} → {out_format}",
               ns=_NS)
    return f"📄 converted → {out}"


# ------------------------------------------------- 59-62: future watchtower

_FUTURE = {
    "robotics": {"readiness": "high-activity",
                 "learn-now": "PyBullet sim basics, sensor APIs",
                 "why": " embodied agents 2027+ ka frontier",
                 "for-us": "OKTIMAS OS-control layer → sim transfer"},
    "edge_ai": {"readiness": "shipping-now",
                "learn-now": "ONNX export, quantization, tiny models",
                "why": "no-cloud privacy + speed",
                "for-us": "Whisper tiny CPU already edge-pattern ✅"},
    "quantum": {"readiness": "research",
                "learn-now": "concepts only (superposition, qubits)",
                "why": "crypto/post-quantum security impact",
                "for-us": "watch NIST PQC migrations, no build yet"},
    "bci": {"readiness": "early",
            "learn-now": "EEG data literacy (read papers)",
            "why": "accessibility breakthrough potential",
            "for-us": "watch-only; ethics-first"},
}


def future_scan(area: str = "") -> str:
    if area and area.lower() in _FUTURE:
        d = _FUTURE[area.lower()]
        return (f"🔮 {area.upper()}:\n" +
                "\n".join(f"  {k}: {v}" for k, v in d.items()))
    out = ["🔮 FUTURE-TECH WATCHTOWER:"]
    for k, d in _FUTURE.items():
        out.append(f"  {k:<9} [{d['readiness']}] → learn: {d['learn-now']}")
    out.append("  rule: safety-first, no hype-chasing; kanon area, wo deep")
    return "\n".join(out)


def prod_future_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("dataset "):
        return dataset_collect(t[8:])
    if t.startswith("schedule "):
        m = re.fullmatch(r"schedule\s+(.+)", t)
        tasks = [s.strip() for s in m.group(1).split("|")]
        return schedule_smart(tasks)
    if t.startswith("triage-email "):
        m = re.fullmatch(r"triage-email\s+([^|]+?)(?:\s*\|\s*(.*))?", t)
        return email_triage(m.group(1).strip(), (m.group(2) or "").strip())
    if t.startswith("convert "):
        m = re.fullmatch(r"convert\s+(\S+)\s+(\w+)?", t)
        return doc_convert(m.group(1), m.group(2) or "md")
    if t.startswith("future"):
        m = re.fullmatch(r"future(?:\s+(\w+))?", t)
        return future_scan((m.group(1) or "") if m else "")
    return ("⚡ PRODUCTIVITY + FUTURE\n"
            " dataset <ns>            — fine-tune JSONL export\n"
            " schedule <t1|t2|t3>     — smart scheduler\n"
            " triage-email <subj> [| sender]\n"
            " convert <file> [fmt]    — md/html/json\n"
            " future [area]           — watchtower")


__all__ = ["dataset_collect", "schedule_smart", "email_triage",
           "doc_convert", "future_scan", "prod_future_command"]
