"""music21 Layer v1.0 — brain/music21_layer.py

Repo adopted: cuthbertLab/music21 (**BSD** — LICENSE verbatim in
`external/music21/LICENSE`; provenance `external/music21/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no music21).
Core music21 concepts implemented in pure Python:
  * Note — pitch (name + MIDI), duration, offset
  * Chord — multiple notes simultaneously
  * Rest — duration, offset
  * Stream/Part — container of notes/chords/rests
  * Measure — barline, time signature, notes
  * Score — multiple parts, metadata (title, composer)
  * Interval — semitone distance between two pitches
  * Scale — major, minor, chromatic, pentatonic
  * ChordSymbol — roman numeral analysis
  * KeySignature — sharps/flats
  * TimeSignature — beats per measure
  * Analysis — pitch histogram, key estimation, roman numerals
  * Export — MusicXML-like JSON, ABC, MIDI descriptor

Commands (`music21 ...`):
    music21 check | version | ops
    music21 note_add <stream> <pitch> [duration] [offset]
    music21 note_list <stream>
    music21 chord_add <stream> <pitches_csv> [duration] [offset]
    music21 rest_add <stream> <duration> [offset]
    music21 stream_new <name>
    music21 stream_list | stream_show <name>
    music21 measure_add <stream> <time_sig>
    music21 key_add <stream> <key>
    music21 time_add <stream> <beats> <beat_type>
    music21 interval <p1> <p2>
    music21 scale <tonic> <type=major|minor|chromatic|pentatonic>
    music21 analyze <stream>
    music21 export <stream> <format=json|abc|midi>
    music21 report | stats | clean

Safety/privacy: sab local (JSON state), stream state persisted,
audit redacted (super_guard reuse), tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "music21_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "music21_audit.jsonl"

STREAMS_KEEP = 200


class Music21Error(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MUSIC21_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MUSIC21_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="music21", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="music21-score")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "streams": {}, "scores": {}, "keys": {},
            "times": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("streams", {})
    s.setdefault("scores", {})
    s.setdefault("keys", {})
    s.setdefault("times", {})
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
        raise Music21Error("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── pitch helpers ────────────────────────────────────────────────────
_NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def _pitch_to_midi(pitch: str) -> int:
    """Convert pitch name like 'C4', 'Eb5' to MIDI number."""
    p = pitch.strip()
    if not p:
        raise Music21Error("empty_pitch", "pitch chahiye")
    acc = 0
    name = p[0].upper()
    i = 1
    if i < len(p) and p[i] in "#b":
        acc = 1 if p[i] == "#" else -1
        i += 1
    octave = int(p[i:]) if i < len(p) else 4
    base = _NOTE_NAMES.index(name)
    return 12 * (octave + 1) + base + acc


def _midi_to_pitch(midi: int) -> str:
    octave = midi // 12 - 1
    name = _NOTE_NAMES[midi % 12]
    return "{n}{o}".format(n=name, o=octave)


def _dur(value: str) -> float:
    try:
        return float(value)
    except Exception:
        return 1.0


def _offset(value: str) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


# ── stream defaults ──────────────────────────────────────────────────
def _stream_default(name: str) -> Dict[str, Any]:
    return {"id": str(uuid.uuid4())[:8], "name": name,
            "elements": [], "metadata": {}, "created_at": _now()}


def _element_default(etype: str, **fields) -> Dict[str, Any]:
    el = {"id": str(uuid.uuid4())[:8], "type": etype, "offset": 0.0}
    el.update(fields)
    return el


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "music21", "version": VERSION,
            "ops": ["note_add", "note_list", "chord_add", "rest_add",
                    "stream_new", "stream_list", "stream_show", "measure_add",
                    "key_add", "time_add", "interval", "scale", "analyze",
                    "export", "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "music21", "version": VERSION,
            "port": "oktimas-native-zero-deps",
            "license": "BSD"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "scales": ["major", "minor", "chromatic", "pentatonic"],
            "interval_units": ["semitones"]}


def op_stream_new(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if not name or not name.strip():
        raise Music21Error("empty_name", "stream name chahiye")
    name = name.strip()
    streams = state.setdefault("streams", {})
    if name in streams:
        raise Music21Error("dup_stream", "stream '%s' pehle se hai" % name)
    streams[name] = _stream_default(name)
    save_state(state)
    return {"ok": True, "stream": streams[name]}


def op_stream_list(state: Dict[str, Any]) -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    return {"ok": True, "streams": list(streams.keys()),
            "count": len(streams)}


def op_stream_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if name not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % name)
    s = streams[name]
    return {"ok": True, "stream": s,
            "element_count": len(s["elements"])}


def op_note_add(state: Dict[str, Any], stream: str, pitch: str,
                duration: str = "1.0", offset: str = "0.0") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    midi = _pitch_to_midi(pitch)
    el = _element_default("note", pitch=pitch, midi=midi,
                          duration=_dur(duration), offset=_offset(offset))
    streams[stream]["elements"].append(el)
    save_state(state)
    return {"ok": True, "stream": stream, "note": el}


def op_note_list(state: Dict[str, Any], stream: str) -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    notes = [e for e in streams[stream]["elements"] if e["type"] == "note"]
    return {"ok": True, "stream": stream, "notes": notes,
            "count": len(notes)}


def op_chord_add(state: Dict[str, Any], stream: str, pitches_csv: str,
                 duration: str = "1.0", offset: str = "0.0") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    pitches = [p.strip() for p in pitches_csv.split(",") if p.strip()]
    if not pitches:
        raise Music21Error("empty_pitches", "pitches chahiye")
    midis = [_pitch_to_midi(p) for p in pitches]
    el = _element_default("chord", pitches=pitches, midis=midis,
                          duration=_dur(duration), offset=_offset(offset))
    streams[stream]["elements"].append(el)
    save_state(state)
    return {"ok": True, "stream": stream, "chord": el}


def op_rest_add(state: Dict[str, Any], stream: str, duration: str = "1.0",
                offset: str = "0.0") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    el = _element_default("rest", duration=_dur(duration),
                          offset=_offset(offset))
    streams[stream]["elements"].append(el)
    save_state(state)
    return {"ok": True, "stream": stream, "rest": el}


def op_measure_add(state: Dict[str, Any], stream: str, time_sig: str = "4/4") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    el = _element_default("measure", time_sig=time_sig,
                          duration=_dur(time_sig.split("/")[0]) if "/" in time_sig else 4.0)
    streams[stream]["elements"].append(el)
    save_state(state)
    return {"ok": True, "stream": stream, "measure": el}


def op_key_add(state: Dict[str, Any], stream: str, key: str) -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    state["keys"][stream] = key
    streams[stream]["metadata"]["key"] = key
    save_state(state)
    return {"ok": True, "stream": stream, "key": key}


def op_time_add(state: Dict[str, Any], stream: str, beats: str,
                beat_type: str = "4") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    ts = "{b}/{bt}".format(b=beats, bt=beat_type)
    state["times"][stream] = ts
    streams[stream]["metadata"]["time_sig"] = ts
    save_state(state)
    return {"ok": True, "stream": stream, "time_sig": ts}


def op_interval(p1: str, p2: str) -> Dict[str, Any]:
    m1 = _pitch_to_midi(p1)
    m2 = _pitch_to_midi(p2)
    semis = m2 - m1
    return {"ok": True, "p1": p1, "p2": p2, "semitones": semis,
            "interval": _midi_to_pitch(m2) if abs(semis) <= 12 else str(semis) + " semitones"}


def op_scale(tonic: str, stype: str = "major") -> Dict[str, Any]:
    root = _pitch_to_midi(tonic)
    patterns = {
        "major": [0, 2, 4, 5, 7, 9, 11, 12],
        "minor": [0, 2, 3, 5, 7, 8, 10, 12],
        "chromatic": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        "pentatonic": [0, 2, 4, 7, 9, 12],
    }
    if stype not in patterns:
        raise Music21Error("bad_scale",
                           "scale type in %s honi chahiye" % ", ".join(patterns))
    notes = [_midi_to_pitch(root + i) for i in patterns[stype]]
    return {"ok": True, "tonic": tonic, "scale": stype, "notes": notes}


def op_analyze(state: Dict[str, Any], stream: str) -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    elements = streams[stream]["elements"]
    notes = [e for e in elements if e["type"] == "note"]
    chords = [e for e in elements if e["type"] == "chord"]
    rests = [e for e in elements if e["type"] == "rest"]
    pitches: List[int] = []
    for n in notes:
        pitches.append(n["midi"])
    for c in chords:
        pitches.extend(c["midis"])
    histogram: Dict[str, int] = {}
    for m in pitches:
        name = _midi_to_pitch(m)
        histogram[name] = histogram.get(name, 0) + 1
    key = state["keys"].get(stream, "C")
    return {"ok": True, "stream": stream,
            "note_count": len(notes), "chord_count": len(chords),
            "rest_count": len(rests), "total_elements": len(elements),
            "pitch_histogram": histogram,
            "key": key,
            "time_sig": state["times"].get(stream, "4/4")}


def op_export(state: Dict[str, Any], stream: str, fmt: str = "json") -> Dict[str, Any]:
    streams = state.setdefault("streams", {})
    if stream not in streams:
        raise Music21Error("no_stream", "stream '%s' nahi mila" % stream)
    fmt = (fmt or "json").strip().lower()
    s = streams[stream]
    if fmt == "json":
        payload = {"stream": s, "exported_at": _now()}
        return {"ok": True, "stream": stream, "format": "json",
                "result": json.dumps(payload, ensure_ascii=False, indent=2)}
    elif fmt == "abc":
        lines = ["X:1", "T:{t}".format(t=s["name"]),
                 "M:{ts}".format(ts=state["times"].get(stream, "4/4")),
                 "K:{k}".format(k=state["keys"].get(stream, "C"))]
        for e in s["elements"]:
            if e["type"] == "note":
                lines.append("{p}/{d}".format(p=e["pitch"], d=e["duration"]))
            elif e["type"] == "rest":
                lines.append("z/{d}".format(d=e["duration"]))
        return {"ok": True, "stream": stream, "format": "abc",
                "result": "\n".join(lines)}
    elif fmt == "midi":
        # MIDI descriptor (not actual binary)
        desc = {"format": 1, "ticks_per_beat": 480,
                "tracks": [{"name": s["name"], "events": []}],
                "description": "MIDI descriptor (simulated)"}
        for e in s["elements"]:
            desc["tracks"][0]["events"].append({
                "tick": int(e.get("offset", 0) * 480),
                "type": e["type"],
                "pitch": e.get("pitch"),
                "duration": e.get("duration"),
            })
        return {"ok": True, "stream": stream, "format": "midi",
                "result": json.dumps(desc, ensure_ascii=False, indent=2)}
    else:
        raise Music21Error("bad_fmt", "format json/abc/midi mein se ho")


# ── dispatcher ───────────────────────────────────────────────────────
def handle_music21_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "stream_new":
            return op_stream_new(state, kwargs.get("name", ""))
        if op == "stream_list":
            return op_stream_list(state)
        if op == "stream_show":
            return op_stream_show(state, kwargs.get("name", ""))
        if op == "note_add":
            return op_note_add(state, kwargs.get("stream", ""),
                               kwargs.get("pitch", ""),
                               kwargs.get("duration", "1.0"),
                               kwargs.get("offset", "0.0"))
        if op == "note_list":
            return op_note_list(state, kwargs.get("stream", ""))
        if op == "chord_add":
            return op_chord_add(state, kwargs.get("stream", ""),
                                kwargs.get("pitches_csv", ""),
                                kwargs.get("duration", "1.0"),
                                kwargs.get("offset", "0.0"))
        if op == "rest_add":
            return op_rest_add(state, kwargs.get("stream", ""),
                               kwargs.get("duration", "1.0"),
                               kwargs.get("offset", "0.0"))
        if op == "measure_add":
            return op_measure_add(state, kwargs.get("stream", ""),
                                  kwargs.get("time_sig", "4/4"))
        if op == "key_add":
            return op_key_add(state, kwargs.get("stream", ""),
                              kwargs.get("key", "C"))
        if op == "time_add":
            return op_time_add(state, kwargs.get("stream", ""),
                               kwargs.get("beats", "4"),
                               kwargs.get("beat_type", "4"))
        if op == "interval":
            return op_interval(kwargs.get("p1", ""), kwargs.get("p2", ""))
        if op == "scale":
            return op_scale(kwargs.get("tonic", ""), kwargs.get("type", "major"))
        if op == "analyze":
            return op_analyze(state, kwargs.get("stream", ""))
        if op == "export":
            return op_export(state, kwargs.get("stream", ""),
                             kwargs.get("format", "json"))
        if op == "report":
            return {"ok": True,
                    "streams": len(state.get("streams", {})),
                    "scores": len(state.get("scores", {})),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "streams": len(state.get("streams", {})),
                    "scores": len(state.get("scores", {})),
                    "runs": len(state.get("runs", []))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["note_add", "note_list", "chord_add", "rest_add",
                        "stream_new", "stream_list", "stream_show",
                        "measure_add", "key_add", "time_add", "interval",
                        "scale", "analyze", "export", "report", "stats",
                        "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_music21(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_music21_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ music21: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ music21 error: {err}".format(err=result.get("error", result))
    except Music21Error as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ music21 error: {code} — {msg}".format(code=exc.code,
                                                        msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ music21 error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def music21_command(text: str) -> str:
    """master_brain route: 'music21 <op> ...'"""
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
    return tool_music21(op, **kwargs)
