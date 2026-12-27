"""Karabiner-Elements adapter layer v1.0
Source repo: https://github.com/pqrs-org/Karabiner-Elements (Public Domain / Unlicense).
No upstream source code copied; OKTIMAS native config/helper adapter.
Karabiner-Elements is a macOS keyboard customizer.

Commands: karabiner check|info|profile <name>|rule <from_key> <to_key>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/pqrs-org/Karabiner-Elements"
LICENSE="Public Domain (Unlicense)"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"karabiner_audit.jsonl"
_USAGE="karabiner: check | info | profile <name> | rule <from_key> <to_key> | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_KARABINER_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("karabiner",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def info():
    return {"ok":True,"name":"Karabiner-Elements","source":SOURCE,"license":LICENSE,
            "platform":"macOS","summary":"Powerful keyboard customizer for macOS (key remap, complex modifications)."}

def profile_template(name:str="Default profile"):
    name=(name or "Default profile").strip()
    return {"ok":True,"profile":{"name":name,"selected":True,"simple_modifications":[],"complex_modifications":{"rules":[]}}}

def rule_template(from_key:str="caps_lock", to_key:str="escape"):
    rule={"description":f"Map {from_key} to {to_key}",
          "manipulators":[{"type":"basic","from":{"key_code":from_key},"to":[{"key_code":to_key}]}]}
    _audit("rule",{"from":from_key,"to":to_key})
    return {"ok":True,"rule":rule}

def check_view():
    exe=shutil.which("karabiner_cli")
    return f"KARABINER LAYER v{VERSION} — {SOURCE} ({LICENSE}) | karabiner_cli={'yes' if exe else 'no'} (macOS tool)"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "karabiner audit khali hai."
    return "karabiner audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_karabiner_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=3)
    if not parts or parts[0].lower()!="karabiner": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; a=parts[2] if len(parts)>2 else ""; b=parts[3] if len(parts)>3 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(a or "20")
        except Exception:n=20
        return audit_view(n)
    if sub=="profile": return json.dumps(profile_template(a or "Default profile"), indent=2, ensure_ascii=False)
    if sub=="rule": return json.dumps(rule_template(a or "caps_lock", b or "escape"), indent=2, ensure_ascii=False)
    return f"❌ {_USAGE}"

def tool_karabiner(op="check", name="Default profile", from_key="caps_lock", to_key="escape"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="profile": return json.dumps(profile_template(name), ensure_ascii=False)
        if op=="rule": return json.dumps(rule_template(from_key,to_key), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ karabiner error: {e}"
