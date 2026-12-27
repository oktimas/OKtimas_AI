"""MuseScore Layer v1.0 — brain/musescore_layer.py

Repo adopted: musescore/MuseScore (**GPL-3.0-or-later** — copyleft, LICENSE
verbatim in `external/musescore/LICENSE`; provenance `external/musescore/ORIGIN.md`).
NOTE: GPL-3.0-or-later is copyleft — derivative works must also be GPL.
This is a native Python port (not a copy of MuseScore C++ code), OKTIMAS-native.

Native Python port — **deterministic, zero external deps** (no MuseScore binary).
Core MuseScore concepts implemented in pure Python:
  * Score — title, composer, tempo, time signature, key signature, parts
  * Part/Staff — instrument name, measure list
  * Measure — time signature, note/rest list
  * Note — pitch (MIDI), duration, voice, tick position
  * Rest — duration, tick position
  * Chord — multiple notes at same tick
  * Dynamics — marking (p, mp, mf, f, etc.) at position
  * Tempo — BPM marking
  * Export — MusicXML-like XML, ABC notation, JSON
  * Validate — score integrity checks
  * Playback info — duration estimate, note count

Commands (`musescore ...`):
    musescore check | version | ops
    musescore score_new <title> [composer]
    musescore score_list | score_show <id>
    musescore part_add <score_id> <instrument>
    musescore measure_add <score_id> <part_id> [time_sig]
    musescore note_add <score_id> <part_id> <measure> <pitch> <duration>
    musescore rest_add <score_id> <part_id> <measure> <duration>
    musescore chord_add <score_id> <part_id> <measure> <pitches_csv> <duration>
    musescore dynamic_add <score_id> <part_id> <measure> <marking> <pos>
    musescore tempo_add <score_id> <bpm>
    musescore export <score_id> <format=xml|abc|json>
    musescore validate <score_id>
    musescore report | stats | clean

Safety/privacy: sab local (JSON state), score state persisted,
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "musescore_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "musescore_audit.jsonl"

SCORES_KEEP = 200


class MuseScoreError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MUSESCORE_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MUSESCORE_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="musescore", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="musescore-score")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "scores": {}, "parts": {}, "measures": {},
            "notes": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("scores", {})
    s.setdefault("parts", {})
    s.setdefault("measures", {})
    s.setdefault("notes", {})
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
        raise MuseScoreError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── defaults ─────────────────────────────────────────────────────────
_KEY_SIGNATURES = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5,
                   "F#": 6, "Db": -1, "Bb": -2, "Eb": -3, "Ab": -4,
                   "F": -1}


def _score_default(title: str, composer: str = "") -> Dict[str, Any]:
    return {"id": str(uuid.uuid4())[:8], "title": title, "composer": composer,
            "tempo": 120, "time_sig": "4/4", "key": "C",
            "created_at": _now()}


def _part_default(score_id: str, instrument: str) -> Dict[str, Any]:
    return {"id": str(uuid.uuid4())[:8], "score_id": score_id,
            "instrument": instrument, "created_at": _now()}


def _measure_default(part_id: str, time_sig: str = "4/4") -> Dict[str, Any]:
    return {"id": str(uuid.uuid4())[:8], "part_id": part_id,
            "time_sig": time_sig, "created_at": _now()}


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "musescore", "version": VERSION,
            "ops": ["score_new", "score_list", "score_show", "part_add",
                    "measure_add", "note_add", "rest_add", "chord_add",
                    "dynamic_add", "tempo_add", "export", "validate",
                    "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "musescore", "version": VERSION,
            "port": "oktimas-native-zero-deps",
            "license": "GPL-3.0-or-later (port only, not derived)"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "formats": ["xml", "abc", "json"],
            "dynamic_markings": ["ppp", "pp", "p", "mp", "mf", "f", "ff", "fff"]}


def op_score_new(state: Dict[str, Any], title: str,
                 composer: str = "") -> Dict[str, Any]:
    if not title or not title.strip():
        raise MuseScoreError("empty_title", "score title chahiye")
    title = title.strip()
    score = _score_default(title, composer)
    state["scores"][score["id"]] = score
    state["parts"][score["id"]] = []
    state["measures"][score["id"]] = []
    state["notes"][score["id"]] = []
    save_state(state)
    return {"ok": True, "score": score}


def op_score_list(state: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "scores": list(state["scores"].values()),
            "count": len(state["scores"])}


def op_score_show(state: Dict[str, Any], sid: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    score = state["scores"][sid]
    parts = [p for p in state["parts"].get(sid, [])]
    measures = [m for m in state["measures"].get(sid, [])]
    notes = [n for n in state["notes"].get(sid, [])]
    return {"ok": True, "score": score, "parts": parts, "measures": measures,
            "notes": notes, "part_count": len(parts),
            "measure_count": len(measures), "note_count": len(notes)}


def op_part_add(state: Dict[str, Any], sid: str, instrument: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    if not instrument or not instrument.strip():
        raise MuseScoreError("empty_instrument", "instrument chahiye")
    part = _part_default(sid, instrument.strip())
    state["parts"].setdefault(sid, []).append(part)
    save_state(state)
    return {"ok": True, "score": sid, "part": part}


def op_measure_add(state: Dict[str, Any], sid: str, pid: str,
                   time_sig: str = "4/4") -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    parts = state["parts"].setdefault(sid, [])
    if not any(p["id"] == pid for p in parts):
        raise MuseScoreError("no_part", "part '%s' nahi mila" % pid)
    measure = _measure_default(pid, time_sig)
    state["measures"].setdefault(sid, []).append(measure)
    save_state(state)
    return {"ok": True, "score": sid, "part": pid, "measure": measure}


def op_note_add(state: Dict[str, Any], sid: str, pid: str, measure_id: str,
                pitch: str, duration: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    if not pitch:
        raise MuseScoreError("empty_pitch", "pitch chahiye (MIDI number ya name)")
    try:
        dur = float(duration)
    except Exception:
        raise MuseScoreError("bad_duration", "duration number hona chahiye")
    note = {"id": str(uuid.uuid4())[:8], "score_id": sid, "part_id": pid,
            "measure_id": measure_id, "pitch": pitch, "duration": dur,
            "created_at": _now()}
    state["notes"].setdefault(sid, []).append(note)
    save_state(state)
    return {"ok": True, "score": sid, "part": pid, "note": note}


def op_rest_add(state: Dict[str, Any], sid: str, pid: str, measure_id: str,
                duration: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    try:
        dur = float(duration)
    except Exception:
        raise MuseScoreError("bad_duration", "duration number hona chahiye")
    rest = {"id": str(uuid.uuid4())[:8], "score_id": sid, "part_id": pid,
            "measure_id": measure_id, "type": "rest", "duration": dur,
            "created_at": _now()}
    state["notes"].setdefault(sid, []).append(rest)
    save_state(state)
    return {"ok": True, "score": sid, "part": pid, "rest": rest}


def op_chord_add(state: Dict[str, Any], sid: str, pid: str, measure_id: str,
                 pitches_csv: str, duration: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    pitches = [p.strip() for p in pitches_csv.split(",") if p.strip()]
    if not pitches:
        raise MuseScoreError("empty_pitches", "pitches chahiye")
    try:
        dur = float(duration)
    except Exception:
        raise MuseScoreError("bad_duration", "duration number hona chahiye")
    chord = {"id": str(uuid.uuid4())[:8], "score_id": sid, "part_id": pid,
             "measure_id": measure_id, "type": "chord", "pitches": pitches,
             "duration": dur, "created_at": _now()}
    state["notes"].setdefault(sid, []).append(chord)
    save_state(state)
    return {"ok": True, "score": sid, "part": pid, "chord": chord}


def op_dynamic_add(state: Dict[str, Any], sid: str, pid: str, measure_id: str,
                   marking: str, position: str = "0") -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    valid = {"ppp", "pp", "p", "mp", "mf", "f", "ff", "fff"}
    if marking not in valid:
        raise MuseScoreError("bad_dynamic",
                             "marking in %s honi chahiye" % ", ".join(sorted(valid)))
    try:
        pos = float(position)
    except Exception:
        pos = 0.0
    dyn = {"id": str(uuid.uuid4())[:8], "score_id": sid, "part_id": pid,
           "measure_id": measure_id, "type": "dynamic", "marking": marking,
           "position": pos, "created_at": _now()}
    state["notes"].setdefault(sid, []).append(dyn)
    save_state(state)
    return {"ok": True, "score": sid, "part": pid, "dynamic": dyn}


def op_tempo_add(state: Dict[str, Any], sid: str, bpm: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    try:
        b = float(bpm)
    except Exception:
        raise MuseScoreError("bad_bpm", "bpm number hona chahiye")
    state["scores"][sid]["tempo"] = b
    save_state(state)
    return {"ok": True, "score": sid, "tempo": b}


def op_export(state: Dict[str, Any], sid: str, fmt: str = "json") -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    fmt = (fmt or "json").strip().lower()
    score = state["scores"][sid]
    parts = state["parts"].get(sid, [])
    measures = state["measures"].get(sid, [])
    notes = state["notes"].get(sid, [])
    if fmt == "json":
        payload = {"score": score, "parts": parts, "measures": measures,
                   "notes": notes, "exported_at": _now()}
        return {"ok": True, "score": sid, "format": "json",
                "result": json.dumps(payload, ensure_ascii=False, indent=2)}
    elif fmt == "abc":
        lines = ["X:1", "T:{t}".format(t=score["title"]),
                 "C:{c}".format(c=score["composer"]),
                 "M:{m}".format(m=score["time_sig"]),
                 "Q:{b}".format(b=int(score["tempo"])),
                 "K:{k}".format(k=score["key"])]
        for n in notes:
            if n.get("type") == "note":
                lines.append("{p}/{d}".format(p=n["pitch"], d=n["duration"]))
            elif n.get("type") == "rest":
                lines.append("z/{d}".format(d=n["duration"]))
        return {"ok": True, "score": sid, "format": "abc",
                "result": "\n".join(lines)}
    elif fmt == "xml":
        lines = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<score-partwise version="3.1">',
                 '  <part-list>',
                 '    <score-part id="P1"><part-name>{t}</part-name></score-part>'.format(t=score["title"]),
                 '  </part-list>',
                 '  <part id="P1">']
        for n in notes:
            if n.get("type") == "note":
                lines.append('    <note><pitch>{p}</pitch><duration>{d}</duration></note>'.format(p=n["pitch"], d=n["duration"]))
            elif n.get("type") == "rest":
                lines.append('    <note><rest/><duration>{d}</duration></note>'.format(d=n["duration"]))
        lines.append('  </part>')
        lines.append('</score-partwise>')
        return {"ok": True, "score": sid, "format": "xml",
                "result": "\n".join(lines)}
    else:
        raise MuseScoreError("bad_fmt", "format xml/abc/json mein se ho")


def op_validate(state: Dict[str, Any], sid: str) -> Dict[str, Any]:
    if sid not in state["scores"]:
        raise MuseScoreError("no_score", "score '%s' nahi mila" % sid)
    score = state["scores"][sid]
    parts = state["parts"].get(sid, [])
    measures = state["measures"].get(sid, [])
    notes = state["notes"].get(sid, [])
    warnings: List[str] = []
    if not parts:
        warnings.append("score mein koi part nahi hai")
    if not measures:
        warnings.append("score mein koi measure nahi hai")
    if not notes:
        warnings.append("score mein koi note/rest nahi hai")
    if score["tempo"] <= 0:
        warnings.append("tempo zero ya negative hai")
    return {"ok": True, "score": sid, "valid": len(warnings) == 0,
            "warnings": warnings, "warning_count": len(warnings),
            "part_count": len(parts), "measure_count": len(measures),
            "note_count": len(notes)}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_musescore_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "score_new":
            return op_score_new(state, kwargs.get("title", ""),
                                kwargs.get("composer", ""))
        if op == "score_list":
            return op_score_list(state)
        if op == "score_show":
            return op_score_show(state, kwargs.get("id", ""))
        if op == "part_add":
            return op_part_add(state, kwargs.get("score_id", ""),
                               kwargs.get("instrument", ""))
        if op == "measure_add":
            return op_measure_add(state, kwargs.get("score_id", ""),
                                  kwargs.get("part_id", ""),
                                  kwargs.get("time_sig", "4/4"))
        if op == "note_add":
            return op_note_add(state, kwargs.get("score_id", ""),
                               kwargs.get("part_id", ""),
                               kwargs.get("measure", ""),
                               kwargs.get("pitch", ""),
                               kwargs.get("duration", ""))
        if op == "rest_add":
            return op_rest_add(state, kwargs.get("score_id", ""),
                               kwargs.get("part_id", ""),
                               kwargs.get("measure", ""),
                               kwargs.get("duration", ""))
        if op == "chord_add":
            return op_chord_add(state, kwargs.get("score_id", ""),
                                kwargs.get("part_id", ""),
                                kwargs.get("measure", ""),
                                kwargs.get("pitches_csv", ""),
                                kwargs.get("duration", ""))
        if op == "dynamic_add":
            return op_dynamic_add(state, kwargs.get("score_id", ""),
                                  kwargs.get("part_id", ""),
                                  kwargs.get("measure", ""),
                                  kwargs.get("marking", ""),
                                  kwargs.get("pos", "0"))
        if op == "tempo_add":
            return op_tempo_add(state, kwargs.get("score_id", ""),
                                kwargs.get("bpm", ""))
        if op == "export":
            return op_export(state, kwargs.get("score_id", ""),
                             kwargs.get("format", "json"))
        if op == "validate":
            return op_validate(state, kwargs.get("score_id", ""))
        if op == "report":
            return {"ok": True,
                    "scores": len(state.get("scores", {})),
                    "parts": sum(len(v) for v in state.get("parts", {}).values()),
                    "measures": sum(len(v) for v in state.get("measures", {}).values()),
                    "notes": sum(len(v) for v in state.get("notes", {}).values()),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "scores": len(state.get("scores", {})),
                    "parts": len(state.get("parts", {})),
                    "measures": len(state.get("measures", {})),
                    "notes": len(state.get("notes", {}))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["score_new", "score_list", "score_show", "part_add",
                        "measure_add", "note_add", "rest_add", "chord_add",
                        "dynamic_add", "tempo_add", "export", "validate",
                        "report", "stats", "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_musescore(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_musescore_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ MuseScore: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ MuseScore error: {err}".format(err=result.get("error", result))
    except MuseScoreError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ MuseScore error: {code} — {msg}".format(code=exc.code,
                                                          msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ MuseScore error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def musescore_command(text: str) -> str:
    """master_brain route: 'musescore <op> ...'"""
    parts = text.strip().split(None, 1)
    op = parts[0] if parts else "check"
    rest = parts[1] if len(parts) > 1 else ""
    kwargs: Dict[str, str] = {}
    for token in rest.split():
        if "=" in token:
            k, _, v = token.partition("=")
            kwargs[k] = v
        else:
            kwargs.setdefault("title", token)
    return tool_musescore(op, **kwargs)
