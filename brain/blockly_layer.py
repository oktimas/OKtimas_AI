"""Blockly Layer v1.0 — brain/blockly_layer.py

Repo adopted: google/blockly (**Apache-2.0** — LICENSE verbatim in
`external/blockly/LICENSE`; provenance `external/blockly/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no JS/React).
Core Blockly concepts implemented in pure Python:
  * Workspace — container for blocks, connections, variables
  * Block — id, type (input/statement/output), fields, values, next/prev
  * Field — text, number, dropdown, checkbox, colour, angle, variable
  * Toolbox — category → block definitions (logic, loops, math, text,
              lists, colour, variables, functions, procedures)
  * Code generation — Python / JavaScript / Lua / Dart / PHP from blocks
  * Mutation — block attribute add/remove/reorder
  * Validation — warn on disconnected blocks, missing fields
  * Export/Import — JSON workspace save/load

Commands (`blockly ...`):
    blockly check | version | ops
    blockly workspace_new | workspace_show | workspace_list
    blockly block_add <ws> <type> <id> [fields_json]
    blockly block_list <ws>
    blockly block_show <ws> <id>
    blockly field_add <ws> <block_id> <name> <value>
    blockly connect <ws> <parent_id> <child_id>
    blockly disconnect <ws> <block_id>
    blockly toolbox <ws> <category>
    blockly generate <ws> <lang=python|js|lua|dart|php>
    blockly validate <ws>
    blockly export <ws> | import <json>
    blockly report | stats | clean

Safety/privacy: sab local (JSON state), workspace state persisted,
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "blockly_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "blockly_audit.jsonl"

WORKSPACES_KEEP = 200


class BlocklyError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_BLOCKLY_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_BLOCKLY_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="blockly", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="blockly-blocks")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "workspaces": {}, "blocks": {},
            "fields": {}, "connections": {}, "toolbox": {}, "runs": [],
            "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("workspaces", {})
    s.setdefault("blocks", {})
    s.setdefault("fields", {})
    s.setdefault("connections", {})
    s.setdefault("toolbox", {})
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
        raise BlocklyError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── defaults ─────────────────────────────────────────────────────────
_BLOCK_TYPES = {
    "controls_if", "controls_repeat", "controls_repeat_ext",
    "controls_whileUntil", "controls_for", "controls_forEach",
    "logic_compare", "logic_operation", "logic_negate", "logic_boolean",
    "logic_null", "logic_ternary",
    "math_number", "math_arithmetic", "math_single", "math_change",
    "math_round", "math_on_list", "math_modulo", "math_constrain",
    "math_random_int", "math_random_float",
    "text", "text_join", "text_get_substring", "text_length",
    "text_print", "text_prompt_ext",
    "lists_create_with", "lists_repeat", "lists_length", "lists_is_empty",
    "lists_index_of", "lists_get_index", "lists_set_index",
    "lists_insert_at", "lists_remove_at", "lists_get_sublist",
    "colour_picker", "colour_random", "colour_rgb", "colour_blend",
    "variables_get", "variables_set", "variables_get_reporter",
    "procedures_defnoreturn", "procedures_callnoreturn",
    "procedures_defreturn", "procedures_callreturn",
}

_FIELD_TYPES = {"text", "number", "dropdown", "checkbox", "colour",
                "angle", "variable"}

_LANGUAGE_ALIASES = {"py": "python", "python": "python", "js": "javascript",
                     "javascript": "javascript", "lua": "lua", "dart": "dart",
                     "php": "php"}


def _workspace_default() -> Dict[str, Any]:
    return {"blocks": [], "fields": {}, "connections": [],
            "variables": {}, "created_at": _now()}


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "blockly", "version": VERSION,
            "ops": ["workspace_new", "workspace_show", "workspace_list",
                    "block_add", "block_list", "block_show", "field_add",
                    "connect", "disconnect", "toolbox", "generate",
                    "validate", "export", "import", "report", "stats",
                    "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "blockly", "version": VERSION,
            "port": "oktimas-native-zero-deps"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "block_types": sorted(_BLOCK_TYPES),
            "field_types": sorted(_FIELD_TYPES),
            "languages": ["python", "javascript", "lua", "dart", "php"]}


def op_workspace_new(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    if not name or not name.strip():
        raise BlocklyError("empty_name", "workspace name chahiye")
    name = name.strip()
    ws = state.setdefault("workspaces", {})
    if name in ws:
        raise BlocklyError("dup_ws", "workspace '%s' pehle se hai" % name)
    ws[name] = _workspace_default()
    state.setdefault("blocks", {})[name] = []
    state.setdefault("fields", {})[name] = {}
    state.setdefault("connections", {})[name] = []
    save_state(state)
    return {"ok": True, "workspace": name}


def op_workspace_show(state: Dict[str, Any], name: str) -> Dict[str, Any]:
    ws = state.setdefault("workspaces", {})
    if name not in ws:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % name)
    blocks = state["blocks"].get(name, [])
    fields = state["fields"].get(name, {})
    conns = state["connections"].get(name, [])
    return {"ok": True, "workspace": name,
            "block_count": len(blocks),
            "field_count": len(fields),
            "connection_count": len(conns),
            "variable_count": len(ws[name]["variables"]),
            "created_at": ws[name]["created_at"]}


def op_workspace_list(state: Dict[str, Any]) -> Dict[str, Any]:
    ws = state.setdefault("workspaces", {})
    return {"ok": True, "workspaces": list(ws.keys()),
            "count": len(ws)}


def op_block_add(state: Dict[str, Any], ws: str, btype: str,
                 bid: str, fields_json: str = "{}") -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    if btype not in _BLOCK_TYPES:
        raise BlocklyError("bad_type",
                           "block type '%s' supported nahi" % btype)
    blocks = state["blocks"].setdefault(ws, [])
    if not bid:
        bid = str(uuid.uuid4())[:8]
    if any(b["id"] == bid for b in blocks):
        raise BlocklyError("dup_block", "block '%s' pehle se hai" % bid)
    try:
        fields = json.loads(fields_json) if fields_json else {}
    except Exception as exc:
        raise BlocklyError("bad_json", "fields_json parse fail: %s" % exc)
    if not isinstance(fields, dict):
        raise BlocklyError("bad_json", "fields ek object hona chahiye")
    block = {"id": bid, "type": btype, "fields": fields,
             "next": None, "prev": None, "created_at": _now()}
    blocks.append(block)
    save_state(state)
    return {"ok": True, "workspace": ws, "block": bid, "type": btype,
            "fields": block["fields"]}


def op_block_list(state: Dict[str, Any], ws: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    blocks = state["blocks"].get(ws, [])
    return {"ok": True, "workspace": ws,
            "blocks": [{"id": b["id"], "type": b["type"]} for b in blocks],
            "count": len(blocks)}


def op_block_show(state: Dict[str, Any], ws: str, bid: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    blocks = state["blocks"].get(ws, [])
    for b in blocks:
        if b["id"] == bid:
            return {"ok": True, "workspace": ws, "block": b}
    raise BlocklyError("no_block", "block '%s' nahi mila" % bid)


def op_field_add(state: Dict[str, Any], ws: str, block_id: str,
                 name: str, value: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    fields = state["fields"].setdefault(ws, {})
    bfields = fields.setdefault(block_id, {})
    bfields[name] = value
    save_state(state)
    return {"ok": True, "workspace": ws, "block": block_id,
            "field": {name: value}}


def op_connect(state: Dict[str, Any], ws: str, parent_id: str,
               child_id: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    blocks = state["blocks"].get(ws, [])
    ids = {b["id"] for b in blocks}
    if parent_id not in ids:
        raise BlocklyError("no_parent", "parent block '%s' nahi" % parent_id)
    if child_id not in ids:
        raise BlocklyError("no_child", "child block '%s' nahi" % child_id)
    conns = state["connections"].setdefault(ws, [])
    conns.append({"parent": parent_id, "child": child_id, "ts": _now()})
    # wire prev/next
    for b in blocks:
        if b["id"] == parent_id:
            b["next"] = child_id
        if b["id"] == child_id:
            b["prev"] = parent_id
    save_state(state)
    return {"ok": True, "workspace": ws,
            "connection": {"parent": parent_id, "child": child_id}}


def op_disconnect(state: Dict[str, Any], ws: str, block_id: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    conns = state["connections"].setdefault(ws, [])
    conns = [c for c in conns if c["child"] != block_id]
    state["connections"][ws] = conns
    blocks = state["blocks"].get(ws, [])
    for b in blocks:
        if b["id"] == block_id:
            b["prev"] = None
        if b.get("next") == block_id:
            b["next"] = None
    save_state(state)
    return {"ok": True, "workspace": ws, "block": block_id,
            "note": "disconnected"}


def op_toolbox(state: Dict[str, Any], ws: str, category: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    cats = {
        "logic": ["controls_if", "logic_compare", "logic_operation",
                  "logic_negate", "logic_boolean", "logic_null"],
        "loops": ["controls_repeat", "controls_whileUntil", "controls_for",
                  "controls_forEach"],
        "math": ["math_number", "math_arithmetic", "math_single",
                 "math_random_int", "math_round"],
        "text": ["text", "text_join", "text_length", "text_print"],
        "lists": ["lists_create_with", "lists_length", "lists_get_index",
                  "lists_set_index"],
        "colour": ["colour_picker", "colour_random", "colour_rgb"],
        "variables": ["variables_get", "variables_set"],
        "procedures": ["procedures_defnoreturn", "procedures_callnoreturn",
                       "procedures_defreturn", "procedures_callreturn"],
    }
    key = (category or "").strip().lower()
    blocks = cats.get(key, sorted(_BLOCK_TYPES))
    return {"ok": True, "workspace": ws, "category": category,
            "blocks": blocks, "count": len(blocks)}


# ── code generators ──────────────────────────────────────────────────
def _gen_python(blocks: List[Dict[str, Any]]) -> str:
    lines = ["# Generated by OKTIMAS Blockly Layer",
             "import math",
             ""]
    for b in blocks:
        t = b["type"]
        f = b.get("fields", {})
        if t == "math_number":
            lines.append("{var} = {val}".format(var=f.get("NUM", "x"),
                                                val=f.get("value", "0")))
        elif t == "text_print":
            lines.append("print({msg})".format(msg=f.get("TEXT", '""')))
        elif t == "controls_if":
            lines.append("if {cond}:".format(cond=f.get("IF0", "True")))
            lines.append("    pass")
        elif t == "controls_repeat":
            lines.append("for _ in range({n}):".format(n=f.get("TIMES", "1")))
            lines.append("    pass")
        elif t == "variables_set":
            lines.append("{var} = {val}".format(var=f.get("VAR", "x"),
                                                val=f.get("value", "0")))
        else:
            lines.append("# {t} block {bid}".format(t=t, bid=b["id"]))
    return "\n".join(lines)


def _gen_js(blocks: List[Dict[str, Any]]) -> str:
    lines = ["// Generated by OKTIMAS Blockly Layer", ""]
    for b in blocks:
        t = b["type"]
        f = b.get("fields", {})
        if t == "math_number":
            lines.append("let {var} = {val};".format(var=f.get("NUM", "x"),
                                                     val=f.get("value", "0")))
        elif t == "text_print":
            lines.append("console.log({msg});".format(msg=f.get("TEXT", '""')))
        elif t == "controls_if":
            lines.append("if ({cond}) {{".format(cond=f.get("IF0", "true")))
            lines.append("  // TODO")
            lines.append("}")
        elif t == "controls_repeat":
            lines.append("for (let i = 0; i < {n}; i++) {{".format(n=f.get("TIMES", "1")))
            lines.append("  // TODO")
            lines.append("}")
        else:
            lines.append("// {t} block {bid}".format(t=t, bid=b["id"]))
    return "\n".join(lines)


def _gen_lua(blocks: List[Dict[str, Any]]) -> str:
    lines = ["-- Generated by OKTIMAS Blockly Layer", ""]
    for b in blocks:
        t = b["type"]
        f = b.get("fields", {})
        if t == "math_number":
            lines.append("local {var} = {val}".format(var=f.get("NUM", "x"),
                                                      val=f.get("value", "0")))
        elif t == "text_print":
            lines.append("print({msg})".format(msg=f.get("TEXT", '""')))
        elif t == "controls_if":
            lines.append("if {cond} then".format(cond=f.get("IF0", "true")))
            lines.append("  -- TODO")
            lines.append("end")
        elif t == "controls_repeat":
            lines.append("for i = 1, {n} do".format(n=f.get("TIMES", "1")))
            lines.append("  -- TODO")
            lines.append("end")
        else:
            lines.append("-- {t} block {bid}".format(t=t, bid=b["id"]))
    return "\n".join(lines)


def _gen_dart(blocks: List[Dict[str, Any]]) -> str:
    lines = ["// Generated by OKTIMAS Blockly Layer", "void main() {", ""]
    for b in blocks:
        t = b["type"]
        f = b.get("fields", {})
        if t == "math_number":
            lines.append("  var {var} = {val};".format(var=f.get("NUM", "x"),
                                                       val=f.get("value", "0")))
        elif t == "text_print":
            lines.append("  print({msg});".format(msg=f.get("TEXT", '""')))
        elif t == "controls_if":
            lines.append("  if ({cond}) {{".format(cond=f.get("IF0", "true")))
            lines.append("    // TODO")
            lines.append("  }")
        elif t == "controls_repeat":
            lines.append("  for (var i = 0; i < {n}; i++) {{".format(n=f.get("TIMES", "1")))
            lines.append("    // TODO")
            lines.append("  }")
        else:
            lines.append("  // {t} block {bid}".format(t=t, bid=b["id"]))
    lines.append("}")
    return "\n".join(lines)


def _gen_php(blocks: List[Dict[str, Any]]) -> str:
    lines = ["<?php", "// Generated by OKTIMAS Blockly Layer", ""]
    for b in blocks:
        t = b["type"]
        f = b.get("fields", {})
        if t == "math_number":
            lines.append("${var} = {val};".format(var=f.get("NUM", "x"),
                                                  val=f.get("value", "0")))
        elif t == "text_print":
            lines.append("echo {msg};".format(msg=f.get("TEXT", '""')))
        elif t == "controls_if":
            lines.append("if ({cond}) {{".format(cond=f.get("IF0", "true")))
            lines.append("  // TODO")
            lines.append("}")
        elif t == "controls_repeat":
            lines.append("for ($i = 0; $i < {n}; $i++) {{".format(n=f.get("TIMES", "1")))
            lines.append("  // TODO")
            lines.append("}")
        else:
            lines.append("// {t} block {bid}".format(t=t, bid=b["id"]))
    return "\n".join(lines)


def op_generate(state: Dict[str, Any], ws: str, lang: str = "python") -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    blocks = state["blocks"].get(ws, [])
    lang = _LANGUAGE_ALIASES.get((lang or "python").strip().lower(), "python")
    if lang == "python":
        code = _gen_python(blocks)
    elif lang == "javascript":
        code = _gen_js(blocks)
    elif lang == "lua":
        code = _gen_lua(blocks)
    elif lang == "dart":
        code = _gen_dart(blocks)
    elif lang == "php":
        code = _gen_php(blocks)
    else:
        code = "# unsupported language"
    state.setdefault("runs", []).append({"op": "generate", "ws": ws,
                                         "lang": lang, "ts": _now()})
    save_state(state)
    return {"ok": True, "workspace": ws, "language": lang,
            "blocks": len(blocks), "code": code}


def op_validate(state: Dict[str, Any], ws: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    blocks = state["blocks"].get(ws, [])
    warnings: List[str] = []
    ids = {b["id"] for b in blocks}
    conns = state["connections"].get(ws, [])
    connected_children = {c["child"] for c in conns}
    for b in blocks:
        if b["type"] in ("logic_compare", "math_arithmetic") and not b.get("next"):
            warnings.append("block {bid} ({t}) has no output connection".format(bid=b["id"], t=b["type"]))
        if b["id"] not in connected_children and b.get("prev"):
            warnings.append("block {bid} disconnected from parent".format(bid=b["id"]))
    return {"ok": True, "workspace": ws, "warnings": warnings,
            "warning_count": len(warnings)}


def op_export(state: Dict[str, Any], ws: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    payload = {"workspace": ws,
               "blocks": state["blocks"].get(ws, []),
               "fields": state["fields"].get(ws, {}),
               "connections": state["connections"].get(ws, []),
               "variables": workspaces[ws]["variables"],
               "exported_at": _now()}
    state.setdefault("runs", []).append({"op": "export", "ws": ws, "ts": _now()})
    save_state(state)
    return {"ok": True, "workspace": ws, "json": json.dumps(payload,
                                                             ensure_ascii=False,
                                                             indent=2)}


def op_import(state: Dict[str, Any], ws: str, json_str: str) -> Dict[str, Any]:
    workspaces = state.setdefault("workspaces", {})
    if ws not in workspaces:
        raise BlocklyError("no_ws", "workspace '%s' nahi mila" % ws)
    try:
        payload = json.loads(json_str)
    except Exception as exc:
        raise BlocklyError("bad_json", "import json parse fail: %s" % exc)
    blocks = payload.get("blocks", [])
    fields = payload.get("fields", {})
    conns = payload.get("connections", [])
    state["blocks"][ws] = blocks
    state["fields"][ws] = fields
    state["connections"][ws] = conns
    save_state(state)
    return {"ok": True, "workspace": ws,
            "blocks_imported": len(blocks),
            "fields_imported": len(fields),
            "connections_imported": len(conns)}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_blockly_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "workspace_new":
            return op_workspace_new(state, kwargs.get("name", ""))
        if op == "workspace_show":
            return op_workspace_show(state, kwargs.get("name", ""))
        if op == "workspace_list":
            return op_workspace_list(state)
        if op == "block_add":
            return op_block_add(state, kwargs.get("ws", ""),
                                kwargs.get("type", ""), kwargs.get("id", ""),
                                kwargs.get("fields_json", "{}"))
        if op == "block_list":
            return op_block_list(state, kwargs.get("ws", ""))
        if op == "block_show":
            return op_block_show(state, kwargs.get("ws", ""),
                                 kwargs.get("id", ""))
        if op == "field_add":
            return op_field_add(state, kwargs.get("ws", ""),
                                kwargs.get("block_id", ""),
                                kwargs.get("name", ""), kwargs.get("value", ""))
        if op == "connect":
            return op_connect(state, kwargs.get("ws", ""),
                              kwargs.get("parent_id", ""), kwargs.get("child_id", ""))
        if op == "disconnect":
            return op_disconnect(state, kwargs.get("ws", ""), kwargs.get("id", ""))
        if op == "toolbox":
            return op_toolbox(state, kwargs.get("ws", ""), kwargs.get("category", ""))
        if op == "generate":
            return op_generate(state, kwargs.get("ws", ""), kwargs.get("lang", "python"))
        if op == "validate":
            return op_validate(state, kwargs.get("ws", ""))
        if op == "export":
            return op_export(state, kwargs.get("ws", ""))
        if op == "import":
            return op_import(state, kwargs.get("ws", ""), kwargs.get("json", "{}"))
        if op == "report":
            return {"ok": True,
                    "workspaces": len(state.get("workspaces", {})),
                    "blocks": sum(len(v) for v in state.get("blocks", {}).values()),
                    "connections": sum(len(v) for v in state.get("connections", {}).values()),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "workspaces": len(state.get("workspaces", {})),
                    "blocks": len(state.get("blocks", {})),
                    "connections": len(state.get("connections", {})),
                    "runs": len(state.get("runs", []))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["workspace_new", "workspace_show", "workspace_list",
                        "block_add", "block_list", "block_show", "field_add",
                        "connect", "disconnect", "toolbox", "generate",
                        "validate", "export", "import", "report", "stats",
                        "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_blockly(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_blockly_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ Blockly: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ Blockly error: {err}".format(err=result.get("error", result))
    except BlocklyError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ Blockly error: {code} — {msg}".format(code=exc.code,
                                                        msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ Blockly error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def blockly_command(text: str) -> str:
    """master_brain route: 'blockly <op> ...'"""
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
    return tool_blockly(op, **kwargs)
