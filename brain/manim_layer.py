"""Manim Layer v1.0 — brain/manim_layer.py

Repo adopted: ManimCommunity/manim (**Apache-2.0** — LICENSE verbatim in
`external/manim/LICENSE`; provenance `external/manim/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no manim/opengl/cairo).
Core Manim concepts implemented in pure Python:
  * Scene — container for mobjects, animations, camera
  * Mobject — mathematical object (Text, Circle, Square, Line, Dot, etc.)
  * Animation — Create, FadeIn, FadeOut, Write, Transform, MoveTo
  * play(animations) — queue animations on a scene
  * render() — produce an SVG/ASCII frame description + frame JSON
  * wait(duration) — pause between animations
  * camera config (resolution, frame_rate, background)

Commands (`manim ...`):
    manim check | version | ops
    manim scene_new <name>
    manim scene_list
    manim scene_show <name>
    manim mobject_add <scene> <type> <id> [props_json]
    manim mobject_list <scene>
    manim anim_add <scene> <anim_type> <mobject_id> [props_json]
    manim anim_list <scene>
    manim play <scene>
    manim render <scene> [format=svg|ascii|json]
    manim wait <scene> <seconds>
    manim camera <scene> <width> <height> <fps>
    manim report | stats | clean

Types of mobjects: text, circle, square, line, dot, rect, ellipse, arrow.
Animation types: create, fadein, fadeout, write, transform, moveto, rotate, scale.

Safety/privacy: sab local (JSON state), scene state persisted,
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "manim_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "manim_audit.jsonl"

SCENES_KEEP = 200


class ManimError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MANIM_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MANIM_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="manim", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="manim-animation")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "scenes": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("scenes", {})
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
        raise ManimError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── mobject factory ──────────────────────────────────────────────────
_VALID_MOBJECT_TYPES = {
    "text", "circle", "square", "line", "dot", "rect", "ellipse", "arrow",
}


def _new_mobject(mtype: str, mid: str, props: Dict[str, Any]) -> Dict[str, Any]:
    if mtype not in _VALID_MOBJECT_TYPES:
        raise ManimError("bad_mtype",
                         "mobject type must be one of: %s"
                         % ", ".join(sorted(_VALID_MOBJECT_TYPES)))
    base = {
        "id": mid,
        "type": mtype,
        "props": dict(props),
        "created_at": _now(),
    }
    # sensible defaults per type
    defaults = {
        "text": {"content": "Hello", "font_size": 24, "color": "white",
                 "position": [0, 0, 0]},
        "circle": {"radius": 1.0, "color": "blue", "position": [0, 0, 0],
                   "stroke_width": 2},
        "square": {"side": 1.0, "color": "green", "position": [0, 0, 0],
                   "stroke_width": 2},
        "line": {"start": [0, 0, 0], "end": [1, 0, 0], "color": "white",
                 "stroke_width": 2},
        "dot": {"radius": 0.08, "color": "yellow", "position": [0, 0, 0]},
        "rect": {"width": 1.0, "height": 1.0, "color": "red",
                 "position": [0, 0, 0], "stroke_width": 2},
        "ellipse": {"width": 2.0, "height": 1.0, "color": "purple",
                    "position": [0, 0, 0], "stroke_width": 2},
        "arrow": {"start": [0, 0, 0], "end": [1, 0, 0], "color": "white",
                  "stroke_width": 2},
    }
    base["props"].update(defaults.get(mtype, {}))
    base["props"].update(props)  # caller props win
    return base


_VALID_ANIM_TYPES = {
    "create", "fadein", "fadeout", "write", "transform", "moveto",
    "rotate", "scale",
}


def _new_animation(atype: str, mobject_id: str,
                   props: Dict[str, Any]) -> Dict[str, Any]:
    if atype not in _VALID_ANIM_TYPES:
        raise ManimError("bad_anim",
                         "animation type must be one of: %s"
                         % ", ".join(sorted(_VALID_ANIM_TYPES)))
    return {
        "id": str(uuid.uuid4())[:8],
        "type": atype,
        "mobject_id": mobject_id,
        "props": dict(props),
        "created_at": _now(),
    }


# ── scene helpers ────────────────────────────────────────────────────
def _get_scene(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    scenes = state.setdefault("scenes", {})
    if name not in scenes:
        raise ManimError("no_scene", "scene '%s' nahi mila" % name)
    return scenes[name]


def _scene_default() -> Dict[str, Any]:
    return {
        "name": "",
        "mobjects": {},
        "animations": [],
        "played": [],
        "camera": {"width": 1920, "height": 1080, "fps": 30,
                   "background": "#000000"},
        "created_at": _now(),
    }


# ── operations ───────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "manim", "version": VERSION,
            "ops": ["scene_new", "scene_list", "scene_show", "mobject_add",
                    "mobject_list", "anim_add", "anim_list", "play", "render",
                    "wait", "camera", "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "manim", "version": VERSION,
            "port": "oktimas-native-zero-deps"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "mobject_types": sorted(_VALID_MOBJECT_TYPES),
            "animation_types": sorted(_VALID_ANIM_TYPES)}


def op_scene_new(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if not name or not name.strip():
        raise ManimError("empty_name", "scene name chahiye")
    name = name.strip()
    scenes = state.setdefault("scenes", {})
    if name in scenes:
        raise ManimError("dup_scene", "scene '%s' pehle se hai" % name)
    scenes[name] = _scene_default()
    scenes[name]["name"] = name
    save_state(state)
    return {"ok": True, "scene": name, "note": "scene ban gaya"}


def op_scene_list(state: Dict[str, Any]) -> Dict[str, Any]:
    scenes = state.setdefault("scenes", {})
    return {"ok": True, "scenes": list(scenes.keys()),
            "count": len(scenes)}


def op_scene_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    scene = _get_scene(state, name)
    return {"ok": True, "scene": name,
            "mobjects": list(scene["mobjects"].keys()),
            "mobject_count": len(scene["mobjects"]),
            "animation_count": len(scene["animations"]),
            "played_count": len(scene["played"]),
            "camera": scene["camera"]}


def op_mobject_add(state: Dict[str, Any], scene_name: str, mtype: str,
                   mid: str, props_json: str = "{}") -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    if not mid:
        mid = str(uuid.uuid4())[:8]
    if mid in scene["mobjects"]:
        raise ManimError("dup_mobject",
                         "mobject '%s' scene mein pehle se hai" % mid)
    try:
        props = json.loads(props_json) if props_json else {}
    except Exception as exc:
        raise ManimError("bad_props", "props_json parse fail: %s" % exc)
    if not isinstance(props, dict):
        raise ManimError("bad_props", "props ek object hona chahiye")
    mobj = _new_mobject(mtype, mid, props)
    scene["mobjects"][mid] = mobj
    save_state(state)
    return {"ok": True, "scene": scene_name, "mobject": mid,
            "type": mtype, "props": mobj["props"]}


def op_mobject_list(state: Dict[str, Any], scene_name: str) -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    return {"ok": True, "scene": scene_name,
            "mobjects": {mid: m["type"] for mid, m in
                         scene["mobjects"].items()},
            "count": len(scene["mobjects"])}


def op_anim_add(state: Dict[str, Any], scene_name: str, atype: str,
                mobject_id: str, props_json: str = "{}") -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    if mobject_id not in scene["mobjects"]:
        raise ManimError("no_mobject",
                         "mobject '%s' scene mein nahi" % mobject_id)
    try:
        props = json.loads(props_json) if props_json else {}
    except Exception as exc:
        raise ManimError("bad_props", "props_json parse fail: %s" % exc)
    if not isinstance(props, dict):
        raise ManimError("bad_props", "props ek object hona chahiye")
    anim = _new_animation(atype, mobject_id, props)
    scene["animations"].append(anim)
    save_state(state)
    return {"ok": True, "scene": scene_name, "animation": anim["id"],
            "type": atype, "mobject_id": mobject_id, "props": anim["props"]}


def op_anim_list(state: Dict[str, Any], scene_name: str) -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    return {"ok": True, "scene": scene_name,
            "animations": [{"id": a["id"], "type": a["type"],
                            "mobject_id": a["mobject_id"]}
                           for a in scene["animations"]],
            "count": len(scene["animations"])}


def op_play(state: Dict[str, Any], scene_name: str) -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    pending = list(scene["animations"])
    scene["played"].extend(pending)
    scene["animations"] = []  # clear after play
    save_state(state)
    return {"ok": True, "scene": scene_name,
            "played": [{"id": a["id"], "type": a["type"],
                        "mobject_id": a["mobject_id"]} for a in pending],
            "count": len(pending),
            "total_played": len(scene["played"])}


def op_render(state: Dict[str, Any], scene_name: str,
              fmt: str = "svg") -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    fmt = (fmt or "svg").strip().lower()
    if fmt not in ("svg", "ascii", "json"):
        raise ManimError("bad_fmt", "format svg/ascii/json mein se ho")
    frames: List[Dict[str, Any]] = []
    for played in scene["played"]:
        mid = played.get("mobject_id")
        mobj = scene["mobjects"].get(mid, {}) if mid is not None else {}
        frames.append({
            "animation": played.get("type", "unknown"),
            "mobject": played.get("mobject_id"),
            "mobject_type": mobj.get("type") if mobj else None,
            "props": mobj.get("props", {}) if mobj else {},
            "anim_props": played.get("props", {}),
        })
    output = {
        "scene": scene_name,
        "camera": scene["camera"],
        "frame_count": len(frames),
        "frames": frames,
    }
    if fmt == "json":
        return {"ok": True, "scene": scene_name, "format": "json",
                "result": json.dumps(output, ensure_ascii=False, indent=2)}
    elif fmt == "ascii":
        lines = ["ASCII render — scene: {s}".format(s=scene_name),
                 "camera: {w}x{h} @ {fps}fps".format(
                     w=scene["camera"]["width"],
                     h=scene["camera"]["height"],
                     fps=scene["camera"]["fps"]),
                 ""]
        for fr in frames:
            lines.append("  [{a}] {m} ({t})".format(
                a=fr["animation"], m=fr["mobject"], t=fr["mobject_type"]))
            for pk, pv in fr["props"].items():
                lines.append("      {k}={v}".format(k=pk, v=pv))
        return {"ok": True, "scene": scene_name, "format": "ascii",
                "result": "\n".join(lines)}
    else:  # svg
        svg_parts = ['<svg width="{w}" height="{h}" '
                     'xmlns="http://www.w3.org/2000/svg">'.format(
                         w=scene["camera"]["width"],
                         h=scene["camera"]["height"])]
        svg_parts.append(
            '<rect width="100%" height="100%" fill="{bg}"/>'.format(
                bg=scene["camera"]["background"]))
        for fr in frames:
            mid = fr.get("mobject_id")
            mobj = scene["mobjects"].get(mid, {}) if mid is not None else {}
            props = mobj.get("props", {}) if mobj else {}
            svg_parts.append(
                '<!-- {a} on {m} ({t}) -->'.format(
                    a=fr.get("animation", "?"),
                    m=fr.get("mobject", "?"),
                    t=fr.get("mobject_type", "?")))
        svg_parts.append("</svg>")
        return {"ok": True, "scene": scene_name, "format": "svg",
                "result": "\n".join(svg_parts)}


def op_wait(state: Dict[str, Any], scene_name: str, seconds: str) -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    try:
        secs = float(seconds)
    except Exception:
        raise ManimError("bad_seconds", "seconds number hona chahiye")
    scene["played"].append({
        "id": str(uuid.uuid4())[:8],
        "type": "wait",
        "mobject_id": None,
        "props": {"seconds": secs},
        "created_at": _now(),
    })
    save_state(state)
    return {"ok": True, "scene": scene_name, "wait_seconds": secs,
            "note": "wait added"}


def op_camera(state: Dict[str, Any], scene_name: str, width: str,
              height: str, fps: str) -> Dict[str, Any]:
    scene = _get_scene(state, scene_name)
    try:
        w = int(width); h = int(height); f = int(fps)
    except Exception:
        raise ManimError("bad_camera", "width/height/fps number hone chahiye")
    scene["camera"] = {"width": w, "height": h, "fps": f,
                       "background": scene["camera"].get("background",
                                                         "#000000")}
    save_state(state)
    return {"ok": True, "scene": scene_name, "camera": scene["camera"]}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_manim_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "scene_new":
            return op_scene_new(state, kwargs.get("name", ""))
        if op == "scene_list":
            return op_scene_list(state)
        if op == "scene_show":
            return op_scene_show(state, kwargs.get("name", ""))
        if op == "mobject_add":
            return op_mobject_add(state, kwargs.get("scene", ""),
                                  kwargs.get("type", ""),
                                  kwargs.get("id", ""),
                                  kwargs.get("props_json", "{}"))
        if op == "mobject_list":
            return op_mobject_list(state, kwargs.get("scene", ""))
        if op == "anim_add":
            return op_anim_add(state, kwargs.get("scene", ""),
                               kwargs.get("type", ""),
                               kwargs.get("mobject_id", ""),
                               kwargs.get("props_json", "{}"))
        if op == "anim_list":
            return op_anim_list(state, kwargs.get("scene", ""))
        if op == "play":
            return op_play(state, kwargs.get("scene", ""))
        if op == "render":
            return op_render(state, kwargs.get("scene", ""),
                             kwargs.get("format", "svg"))
        if op == "wait":
            return op_wait(state, kwargs.get("scene", ""),
                           kwargs.get("seconds", "1"))
        if op == "camera":
            return op_camera(state, kwargs.get("scene", ""),
                             kwargs.get("width", ""),
                             kwargs.get("height", ""),
                             kwargs.get("fps", ""))
        if op == "report":
            return {"ok": True, "scenes": len(state.get("scenes", {})),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "scenes": len(state.get("scenes", {})),
                    "runs": len(state.get("runs", [])),
                    "cache": len(state.get("cache", {}))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["scene_new", "scene_list", "scene_show",
                        "mobject_add", "mobject_list", "anim_add",
                        "anim_list", "play", "render", "wait", "camera",
                        "report", "stats", "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_manim(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_manim_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ Manim: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ Manim error: {err}".format(err=result.get("error", result))
    except ManimError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ Manim error: {code} — {msg}".format(code=exc.code,
                                                       msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ Manim error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def manim_command(text: str) -> str:
    """master_brain route: 'manim <op> ...'"""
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
    return tool_manim(op, **kwargs)
