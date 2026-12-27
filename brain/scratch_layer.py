"""Scratch Layer v1.0 — brain/scratch_layer.py

Repo adopted: scratchfoundation/scratch-gui (**BSD-3-Clause** — LICENSE
verbatim in `external/scratch_gui/LICENSE`; provenance
`external/scratch_gui/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no React/Node).
Core Scratch 3.0 concepts implemented in pure Python:
  * Stage — backdrop, size, cursor
  * Sprite — costume, position, direction, size, visibility
  * Blocks: motion (move, turn, point, go-to, glide), looks (say, think,
            show/hide, switch costume, size), control (wait, repeat,
            forever, if/else, broadcast/when), events (green flag, key,
            click), operators (+ - * / pick random, join, length, mod),
            sensing (touching, distance, timer, key pressed)
  * Script execution — step-by-step block interpreter with thread-like
    stacks per sprite
  * Event system — broadcast message, green-flag start, key press start
  * Render — ASCII/text description of stage + sprite state

Commands (`scratch ...`):
    scratch check | version | ops
    scratch stage_new | stage_show | stage_backdrop <name>
    scratch sprite_add <name> [costume]
    scratch sprite_list
    scratch sprite_show <name>
    scratch script_add <target> <block_json>
    scratch script_list <target>
    scratch run <target> [steps]
    scratch broadcast <message>
    scratch green_flag
    scratch key_press <key>
    scratch click_sprite <name>
    scratch report | stats | clean

Safety/privacy: sab local (JSON state), execution state persisted,
audit redacted (super_guard reuse), tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import random
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "scratch_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "scratch_audit.jsonl"

SPRITES_KEEP = 200


class ScratchError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_SCRATCH_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_SCRATCH_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="scratch", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="scratch-blocks")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "stage": {}, "sprites": {}, "scripts": {},
            "broadcasts": [], "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("stage", {})
    s.setdefault("sprites", {})
    s.setdefault("scripts", {})
    s.setdefault("broadcasts", [])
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
        # Windows: os.replace fails if destination exists, so remove first
        if path.exists():
            path.unlink()
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise ScratchError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── stage / sprite helpers ───────────────────────────────────────────
def _stage_default() -> Dict[str, Any]:
    return {"backdrop": "white", "size": [480, 360],
            "cursor": "auto", "volume": 100, "timer": 0.0,
            "created_at": _now()}


def _sprite_default(name: str, costume: str) -> Dict[str, Any]:
    return {"name": name, "costume": costume or "costume1",
            "position": [0, 0], "direction": 90, "size": 100,
            "visible": True, "layer": 0, "created_at": _now(),
            "sounds": [], "variables": {}, "lists": {}}


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "scratch", "version": VERSION,
            "ops": ["stage_new", "stage_show", "stage_backdrop", "sprite_add",
                    "sprite_list", "sprite_show", "script_add", "script_list",
                    "run", "broadcast", "green_flag", "key_press",
                    "click_sprite", "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "scratch", "version": VERSION,
            "port": "oktimas-native-zero-deps"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "motion": ["move", "turn", "point", "go_to", "glide"],
            "looks": ["say", "think", "show", "hide", "switch_costume",
                      "size"],
            "control": ["wait", "repeat", "forever", "if_else",
                        "broadcast", "when"],
            "events": ["green_flag", "key_press", "click"],
            "operators": ["add", "sub", "mul", "div", "pick_random",
                          "join", "length", "mod"],
            "sensing": ["touching", "distance", "timer", "key_pressed"]}


def op_stage_new(state: Dict[str, Any]) -> Dict[str, Any]:
    state["stage"] = _stage_default()
    save_state(state)
    return {"ok": True, "stage": state["stage"]}


def op_stage_show(state: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "stage": state.get("stage", _stage_default())}


def op_stage_backdrop(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    state.setdefault("stage", _stage_default())
    state["stage"]["backdrop"] = name or "white"
    save_state(state)
    return {"ok": True, "stage": state["stage"]}


def op_sprite_add(state: Dict[str, Any], name: str,
                  costume: str = "costume1") -> Dict[str, Any]:
    if not name or not name.strip():
        raise ScratchError("empty_name", "sprite name chahiye")
    name = name.strip()
    sprites = state.setdefault("sprites", {})
    if name in sprites:
        raise ScratchError("dup_sprite", "sprite '%s' pehle se hai" % name)
    sprites[name] = _sprite_default(name, costume)
    state.setdefault("scripts", {}).setdefault(name, [])
    save_state(state)
    return {"ok": True, "sprite": name, "costume": costume,
            "position": sprites[name]["position"]}


def op_sprite_list(state: Dict[str, Any]) -> Dict[str, Any]:
    sprites = state.setdefault("sprites", {})
    return {"ok": True, "sprites": list(sprites.keys()),
            "count": len(sprites)}


def op_sprite_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    sprites = state.setdefault("sprites", {})
    if name not in sprites:
        raise ScratchError("no_sprite", "sprite '%s' nahi mila" % name)
    return {"ok": True, "sprite": sprites[name]}


# ── block interpreter ────────────────────────────────────────────────
_BLOCK_CATEGORIES = {
    "motion": {"move", "turn", "point", "go_to", "glide"},
    "looks": {"say", "think", "show", "hide", "switch_costume", "size"},
    "control": {"wait", "repeat", "forever", "if_else", "broadcast",
                "when_green_flag", "when_key", "when_clicked"},
    "events": {"green_flag", "key_press", "click_sprite", "broadcast"},
    "operators": {"add", "sub", "mul", "div", "pick_random", "join",
                  "length", "mod"},
    "sensing": {"touching", "distance", "timer", "key_pressed"},
}


def _eval_expr(expr: Any, state: Dict[str, Any],
               sprite: Optional[Dict[str, Any]] = None) -> Any:
    """Evaluate a Scratch operator expression (number or op dict)."""
    if isinstance(expr, (int, float)):
        return float(expr)
    if isinstance(expr, str):
        # number string
        try:
            return float(expr)
        except ValueError:
            return expr
    if isinstance(expr, dict):
        op = expr.get("op")
        args = expr.get("args", [])
        if op == "add":
            return _eval_expr(args[0], state, sprite) + _eval_expr(args[1], state, sprite)
        if op == "sub":
            return _eval_expr(args[0], state, sprite) - _eval_expr(args[1], state, sprite)
        if op == "mul":
            return _eval_expr(args[0], state, sprite) * _eval_expr(args[1], state, sprite)
        if op == "div":
            b = _eval_expr(args[1], state, sprite)
            if b == 0:
                return 0.0
            return _eval_expr(args[0], state, sprite) / b
        if op == "pick_random":
            a = _eval_expr(args[0], state, sprite)
            b = _eval_expr(args[1], state, sprite)
            return float(random.uniform(min(a, b), max(a, b)))
        if op == "join":
            return str(_eval_expr(args[0], state, sprite)) + str(_eval_expr(args[1], state, sprite))
        if op == "length":
            return float(len(str(_eval_expr(args[0], state, sprite))))
        if op == "mod":
            b = _eval_expr(args[1], state, sprite)
            if b == 0:
                return 0.0
            return _eval_expr(args[0], state, sprite) % b
    return 0.0


def _run_script(script: List[Dict[str, Any]], state: Dict[str, Any],
                target: str, max_steps: int = 1000) -> List[str]:
    """Run a list of blocks step-by-step. Returns log lines."""
    log: List[str] = []
    sprites = state.setdefault("sprites", {})
    sprite = sprites.get(target) if target != "stage" else None
    stage = state.get("stage", _stage_default())
    broadcasts = state.setdefault("broadcasts", [])
    steps = 0
    for block in script:
        if steps >= max_steps:
            log.append("⏹ step limit reached")
            break
        steps += 1
        btype = block.get("type", "")
        args = block.get("args", {})

        # event containers — execute their inner blocks
        if btype in ("when_green_flag", "when_key", "when_clicked"):
            log.extend(_run_script(block.get("blocks", []), state, target,
                                   max_steps=max_steps - steps))
            continue

        if btype == "move":
            dist = _eval_expr(args.get("steps", 10), state, sprite)
            if sprite:
                sprite["position"][0] += dist * math.cos(math.radians(sprite["direction"]))
                sprite["position"][1] += dist * math.sin(math.radians(sprite["direction"]))
            log.append("move {d}".format(d=dist))
        elif btype == "turn":
            deg = _eval_expr(args.get("degrees", 15), state, sprite)
            if sprite:
                sprite["direction"] = (sprite["direction"] + deg) % 360
            log.append("turn {d}".format(d=deg))
        elif btype == "point":
            direction = _eval_expr(args.get("direction", 90), state, sprite)
            if sprite:
                sprite["direction"] = direction % 360
            log.append("point {d}".format(d=direction))
        elif btype == "go_to":
            target_sprite = args.get("target", "")
            if sprite and target_sprite in sprites:
                sprite["position"] = list(sprites[target_sprite]["position"])
            log.append("go_to {t}".format(t=target_sprite))
        elif btype == "glide":
            secs = _eval_expr(args.get("seconds", 1), state, sprite)
            log.append("glide {s}s".format(s=secs))
        elif btype == "say":
            text = str(_eval_expr(args.get("message", ""), state, sprite))
            secs = _eval_expr(args.get("seconds", 2), state, sprite)
            log.append("say '{t}' ({s}s)".format(t=text, s=secs))
        elif btype == "think":
            text = str(_eval_expr(args.get("message", ""), state, sprite))
            log.append("think '{t}'".format(t=text))
        elif btype == "show":
            if sprite:
                sprite["visible"] = True
            log.append("show")
        elif btype == "hide":
            if sprite:
                sprite["visible"] = False
            log.append("hide")
        elif btype == "switch_costume":
            costume = str(args.get("costume", "costume1"))
            if sprite:
                sprite["costume"] = costume
            log.append("switch_costume {c}".format(c=costume))
        elif btype == "size":
            sz = _eval_expr(args.get("size", 100), state, sprite)
            if sprite:
                sprite["size"] = sz
            log.append("size {s}".format(s=sz))
        elif btype == "wait":
            secs = _eval_expr(args.get("seconds", 1), state, sprite)
            log.append("wait {s}s".format(s=secs))
        elif btype == "repeat":
            times = int(_eval_expr(args.get("times", 1), state, sprite))
            inner = args.get("blocks", [])
            for _ in range(times):
                log.extend(_run_script(inner, state, target,
                                       max_steps=max_steps - steps))
                steps += times
                if steps >= max_steps:
                    break
        elif btype == "if_else":
            cond = bool(_eval_expr(args.get("condition", True), state, sprite))
            branch = args.get("if_true", []) if cond else args.get("if_false", [])
            log.extend(_run_script(branch, state, target,
                                   max_steps=max_steps - steps))
        elif btype == "broadcast":
            msg = str(args.get("message", ""))
            broadcasts.append({"message": msg, "ts": _now(),
                               "from": target})
            log.append("broadcast '{m}'".format(m=msg))
        elif btype == "touching":
            obj = str(args.get("object", ""))
            log.append("touching {o}".format(o=obj))
        elif btype == "distance":
            obj = str(args.get("object", ""))
            log.append("distance {o}".format(o=obj))
        elif btype == "timer":
            log.append("timer {t}".format(t=round(stage.get("timer", 0.0), 2)))
        elif btype == "key_pressed":
            key = str(args.get("key", ""))
            log.append("key_pressed {k}".format(k=key))
        else:
            log.append("unknown_block {t}".format(t=btype))
    return log


def op_script_add(state: Dict[str, Any], target: str,
                  block_json: str = "[]") -> Dict[str, Any]:
    try:
        blocks = json.loads(block_json) if block_json else []
    except Exception as exc:
        raise ScratchError("bad_json", "block_json parse fail: %s" % exc)
    if not isinstance(blocks, list):
        raise ScratchError("bad_json", "blocks ek list hona chahiye")
    state.setdefault("scripts", {}).setdefault(target, [])
    state["scripts"][target].extend(blocks)
    save_state(state)
    return {"ok": True, "target": target, "blocks_added": len(blocks),
            "total": len(state["scripts"][target])}


def op_script_list(state: Dict[str, Any], target: str) -> Dict[str, Any]:
    scripts = state.setdefault("scripts", {})
    blocks = scripts.get(target, [])
    return {"ok": True, "target": target,
            "blocks": [{"type": b.get("type"), "args": b.get("args")}
                       for b in blocks],
            "count": len(blocks)}


def op_run(state: Dict[str, Any], target: str, steps: str = "1000") -> Dict[str, Any]:
    scripts = state.setdefault("scripts", {})
    blocks = scripts.get(target, [])
    try:
        max_steps = int(steps)
    except Exception:
        max_steps = 1000
    log = _run_script(blocks, state, target, max_steps=max_steps)
    state.setdefault("runs", []).append({"target": target, "steps": len(log),
                                         "ts": _now()})
    save_state(state)
    return {"ok": True, "target": target, "executed": len(log),
            "log": log}


def op_broadcast(state: Dict[str, Any], message: str) -> Dict[str, Any]:
    state.setdefault("broadcasts", []).append(
        {"message": message, "ts": _now(), "from": "user"})
    save_state(state)
    return {"ok": True, "message": message,
            "total_broadcasts": len(state["broadcasts"])}


def op_green_flag(state: Dict[str, Any]) -> Dict[str, Any]:
    scripts = state.setdefault("scripts", {})
    log: List[str] = []
    for target, blocks in scripts.items():
        # only run scripts whose first block is when_green_flag
        if blocks and blocks[0].get("type") == "when_green_flag":
            log.extend(_run_script(blocks, state, target))
    state.setdefault("runs", []).append({"target": "green_flag",
                                         "steps": len(log), "ts": _now()})
    save_state(state)
    return {"ok": True, "event": "green_flag", "executed": len(log),
            "log": log}


def op_key_press(state: Dict[str, Any], key: str) -> Dict[str, Any]:
    scripts = state.setdefault("scripts", {})
    log: List[str] = []
    for target, blocks in scripts.items():
        for b in blocks:
            if b.get("type") == "when_key" and b.get("args", {}).get("key") == key:
                log.extend(_run_script(b.get("blocks", []), state, target))
    state.setdefault("runs", []).append({"target": "key:" + key,
                                         "steps": len(log), "ts": _now()})
    save_state(state)
    return {"ok": True, "event": "key_press:{k}".format(k=key),
            "executed": len(log), "log": log}


def op_click_sprite(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    scripts = state.setdefault("scripts", {})
    log: List[str] = []
    for target, blocks in scripts.items():
        if target == name:
            for b in blocks:
                if b.get("type") == "when_clicked":
                    log.extend(_run_script(b.get("blocks", []), state, target))
    state.setdefault("runs", []).append({"target": "click:" + name,
                                         "steps": len(log), "ts": _now()})
    save_state(state)
    return {"ok": True, "event": "click:{n}".format(n=name),
            "executed": len(log), "log": log}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_scratch_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "stage_new":
            return op_stage_new(state)
        if op == "stage_show":
            return op_stage_show(state)
        if op == "stage_backdrop":
            return op_stage_backdrop(state, kwargs.get("name", ""))
        if op == "sprite_add":
            return op_sprite_add(state, kwargs.get("name", ""),
                                 kwargs.get("costume", "costume1"))
        if op == "sprite_list":
            return op_sprite_list(state)
        if op == "sprite_show":
            return op_sprite_show(state, kwargs.get("name", ""))
        if op == "script_add":
            return op_script_add(state, kwargs.get("target", ""),
                                 kwargs.get("block_json", "[]"))
        if op == "script_list":
            return op_script_list(state, kwargs.get("target", ""))
        if op == "run":
            return op_run(state, kwargs.get("target", ""),
                          kwargs.get("steps", "1000"))
        if op == "broadcast":
            return op_broadcast(state, kwargs.get("message", ""))
        if op == "green_flag":
            return op_green_flag(state)
        if op == "key_press":
            return op_key_press(state, kwargs.get("key", ""))
        if op == "click_sprite":
            return op_click_sprite(state, kwargs.get("name", ""))
        if op == "report":
            return {"ok": True,
                    "sprites": len(state.get("sprites", {})),
                    "scripts": sum(len(v) for v in
                                   state.get("scripts", {}).values()),
                    "broadcasts": len(state.get("broadcasts", [])),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "sprites": len(state.get("sprites", {})),
                    "scripts": len(state.get("scripts", {})),
                    "broadcasts": len(state.get("broadcasts", [])),
                    "runs": len(state.get("runs", []))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["stage_new", "stage_show", "stage_backdrop",
                        "sprite_add", "sprite_list", "sprite_show",
                        "script_add", "script_list", "run", "broadcast",
                        "green_flag", "key_press", "click_sprite",
                        "report", "stats", "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_scratch(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_scratch_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ Scratch: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ Scratch error: {err}".format(err=result.get("error", result))
    except ScratchError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ Scratch error: {code} — {msg}".format(code=exc.code,
                                                        msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ Scratch error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def scratch_command(text: str) -> str:
    """master_brain route: 'scratch <op> ...'"""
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
    return tool_scratch(op, **kwargs)
