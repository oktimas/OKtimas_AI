# -*- coding: utf-8 -*-
"""Skill Spec — modular skill registry ka formal contract.

Har nayi skill ek SkillSpec ke sath aati hai:
    name, description, input_schema, output_schema, permissions,
    tests_path, docs_path, handler (op-style function)

PERMISSION MODEL (least-privilege, minor-owner safe):
    "read"    — read-only, koi state change nahi
    "write"   — repo ke andar files banayi/badal sakti hai
    "confirm" — destructive/sensitive op ke liye user-confirmation zaroori
    "network" — external network call (default OFF)
    FORBIDDEN skills spec mein kabhi nahi: payments, account-creation,
    public deploy, autonomous messaging (Trust Core Tier-3).

VALIDATION: validate_spec() — schema shapes + forbidden perms + tests/docs
mojood hona. Registry: brain/data/skill_specs.json (atomic writes).

Contract fail ho to skill register NAHI hoti — "add skills one at a time,
safely" ka matlab yahi hai.
"""
import importlib
import json
import os
import re
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS_FILE = os.environ.get(
    "OKTIMAS_SKILL_SPECS",
    os.path.join(BASE_DIR, "brain", "data", "skill_specs.json"))

VALID_PERMISSIONS = ("read", "write", "confirm", "network")
FORBIDDEN_PATTERNS = re.compile(
    r"payment|purchase|checkout|billing|account[-_ ]?create|signup|"
    r"deploy[-_ ]?public|publish|email[-_ ]?send|sms|phone[-_ ]?call",
    re.IGNORECASE)
_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{2,40}$")
MAX_DESC = 600


# ------------------------------------------------- schema shape checks
def _check_schema(schema, where):
    """Simple input/output schema: {"type": "object", "properties": {...},
    "required": [...]} — depth-1 validation (kaafi, simple rakhna goal)."""
    errors = []
    if not isinstance(schema, dict):
        return ["%s: schema dict hona chahiye" % where]
    if schema.get("type") != "object":
        errors.append("%s: type 'object' hona chahiye" % where)
    props = schema.get("properties")
    if not isinstance(props, dict) or not props:
        errors.append("%s: properties (dict, khali nahi) chahiye" % where)
    else:
        for pname, pdef in props.items():
            if not re.match(r"^[a-z][a-z0-9_]{0,40}$", str(pname)):
                errors.append("%s: param naam invalid: %s" % (where, pname))
            if not isinstance(pdef, dict) or "type" not in pdef:
                errors.append("%s.%s: type nahi hai" % (where, pname))
    req = schema.get("required", [])
    if not isinstance(req, list) or any(
            r not in props for r in req if isinstance(r, str)):
        errors.append("%s: required properties mein hon chahiye" % where)
    return errors


def validate_spec(spec):
    """SkillSpec validate karo. Returns (ok, errors[list])."""
    errors = []
    if not isinstance(spec, dict):
        return False, ["spec dict hona chahiye"]
    name = str(spec.get("name", ""))
    if not _NAME_RE.match(name):
        errors.append("name: [a-z][a-z0-9_-]{2,40} chahiye")
    desc = str(spec.get("description", "")).strip()
    if not (10 <= len(desc) <= MAX_DESC):
        errors.append("description: 10-%d chars" % MAX_DESC)
    errors += _check_schema(spec.get("input_schema"), "input_schema")
    errors += _check_schema(spec.get("output_schema"), "output_schema")
    perms = spec.get("permissions")
    if not isinstance(perms, list) or not perms:
        errors.append("permissions: kam-az-kam ek (least-privilege)")
    else:
        for p in perms:
            if p not in VALID_PERMISSIONS:
                errors.append("permission invalid: %s (allowed: %s)"
                              % (p, VALID_PERMISSIONS))
    # forbidden capability perms se AZAD check (sms/payments khud hi
    # Tier-3 hain — kisi bhi permission ke sath register nahi hoti)
    if FORBIDDEN_PATTERNS.search(
            name + " " + desc + " " + " ".join(
                str(p) for p in (perms if isinstance(perms, list)
                                 else []))):
        errors.append("forbidden capability naam/description/perms mein "
                      "(payments/accounts/calls — parent review ke bina "
                      "nahi)")
    # tests + docs files mojood hon
    tp = spec.get("tests_path") or ""
    dp = spec.get("docs_path") or ""
    if tp and not os.path.isfile(os.path.join(BASE_DIR, tp)):
        errors.append("tests_path mojood nahi: %s" % tp)
    else:
        pass
    if not tp:
        errors.append("tests_path zaroori (har skill ke tests)")
    if dp and not os.path.isfile(os.path.join(BASE_DIR, dp)):
        errors.append("docs_path mojood nahi: %s" % dp)
    if not dp:
        errors.append("docs_path zaroori (documentation)")
    # handler: importable "module:function"
    handler = str(spec.get("handler", ""))
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_.]*:[a-zA-Z_][a-zA-Z0-9_]*$",
                    handler):
        errors.append("handler: 'module:function' format chahiye")
    return (not errors), errors


# ------------------------------------------------- registry (JSON file)
def _load_specs():
    if not os.path.isfile(SPECS_FILE):
        return {}
    try:
        with open(SPECS_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError, ValueError):
        return {}


def _save_specs(specs):
    os.makedirs(os.path.dirname(SPECS_FILE) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="specs_", suffix=".json",
                               dir=os.path.dirname(SPECS_FILE) or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(specs, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, SPECS_FILE)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def register_skill(spec, overwrite=False):
    """Skill register karo (validate pehle). Fail -> register NAHI."""
    ok, errors = validate_spec(spec)
    if not ok:
        return {"ok": False, "errors": errors}
    specs = _load_specs()
    name = spec["name"]
    if name in specs and not overwrite:
        return {"ok": False,
                "errors": ["skill pehle se registered — overwrite=True "
                           "chahiye"]}
    store = {k: v for k, v in spec.items() if k != "handler"}
    store["handler"] = spec["handler"]
    specs[name] = store
    _save_specs(specs)
    return {"ok": True, "name": name, "permissions": spec["permissions"]}


def list_skills():
    return [{"name": n, "description": s.get("description", "")[:100],
             "permissions": s.get("permissions", [])}
            for n, s in sorted(_load_specs().items())]


def get_skill(name):
    if not _NAME_RE.match(str(name or "")):
        return None
    return _load_specs().get(name)


def call_skill(name, args=None):
    """Registered skill ka handler chalao — validate + guard ke sath."""
    spec = get_skill(name)
    if not spec:
        return {"ok": False, "error": "skill registered nahi: %s" % name}
    args = args if isinstance(args, dict) else {}
    # input validation: required + unknown-reject (depth-1)
    req = (spec.get("input_schema") or {}).get("required") or []
    props = (spec.get("input_schema") or {}).get("properties") or {}
    for r in req:
        v = args.get(r)
        if v is None or (isinstance(v, str) and not v.strip()):
            return {"ok": False, "error": "required param missing: %s" % r}
    for k in args:
        if k not in props:
            return {"ok": False, "error": "unknown param: %s" % k}
    try:
        mod_name, fn_name = spec["handler"].split(":")
        mod = importlib.import_module(mod_name)
        fn = getattr(mod, fn_name)
        out = fn(**args)
    except Exception as e:                     # noqa: BLE001
        return {"ok": False, "error": "handler fail: %s" % str(e)[:150]}
    if not isinstance(out, dict):
        return {"ok": False, "error": "handler dict return kare "
                                      "(output_schema ke mutabiq)"}
    return {"ok": True, "skill": name, "result": out}


# ------------------------------------------------- example skill (misal)
def _example_note_add(note=""):
    """Misal skill handler: ek note add karta hai (write permission)."""
    note = str(note or "").strip()[:500]
    if not note:
        return {"added": False, "error": "note khali"}
    path = os.path.join(BASE_DIR, "brain", "data", "example_notes.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(note + "\n")
    return {"added": True, "note": note}


EXAMPLE_SPEC = {
    "name": "example-note-add",
    "description": "Misal skill: ek chhota note example_notes.txt mein "
                   "add karta hai. Nayi skill ke liye template.",
    "input_schema": {
        "type": "object",
        "properties": {"note": {"type": "string",
                                "description": "ek line note"}},
        "required": ["note"],
    },
    "output_schema": {
        "type": "object",
        "properties": {"added": {"type": "boolean"},
                       "note": {"type": "string"}},
        "required": ["added"],
    },
    "permissions": ["write"],
    "tests_path": "tests/test_skill_spec.py",
    "docs_path": "docs/OKTIMAS_ASSISTANT_MVP.md",
    "handler": "brain.skill_spec:_example_note_add",
}
