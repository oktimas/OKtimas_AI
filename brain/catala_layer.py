"""Catala adapter layer v1.0
Source repo: https://github.com/CatalaLang/catala (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/command helper.
Catala is a domain-specific programming language for law/policy logic.

Commands: catala check|info|plan <file.catala_en>|examples|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/CatalaLang/catala"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"catala_audit.jsonl"
_USAGE="catala: check | info | plan <file.catala_en> | examples | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_CATALA_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("catala",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def info():
    return {"ok":True,"name":"Catala","source":SOURCE,"license":LICENSE,
            "summary":"Programming language for law: turns legal text + logic into executable code.",
            "install":"opam install catala (or see repo docs)","docs":"https://catala-lang.org/"}

def build_plan(file_path:str, scope:str=""):
    f=(file_path or "").strip()
    if not f: return {"ok":False,"error":"file.catala_en path required"}
    cmd=["catala","interpret","--scope="+(scope or "Main"), f] if scope else ["catala","interpret", f]
    return {"ok":True,"file":f,"scope":scope or "(default)","command":" ".join(cmd),"argv":cmd,
            "notes":["No upstream code copied. Requires local Catala toolchain installed.","Use `catala --help` in local clone/install for full options."]}

def examples():
    return {"ok":True,"examples":[
        {"name":"interpret","command":"catala interpret --scope=IncomeTax file.catala_en"},
        {"name":"compile to python","command":"catala python --scope=IncomeTax file.catala_en"},
        {"name":"compile to ocaml","command":"catala ocaml --scope=IncomeTax file.catala_en"},
    ]}

def check_view():
    exe=shutil.which("catala")
    return f"CATALA LAYER v{VERSION} — {SOURCE} ({LICENSE}) | catala_installed={'yes' if exe else 'no'}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "catala audit khali hai."
    return "catala audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_catala_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="catala": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="examples": return json.dumps(examples(), indent=2, ensure_ascii=False)
    if sub=="plan":
        bits=rest.split()
        if not bits: return "❌ catala plan <file.catala_en> [scope]"
        return json.dumps(build_plan(bits[0], bits[1] if len(bits)>1 else ""), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_catala(op="check", file_path="", scope=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="examples": return json.dumps(examples(), ensure_ascii=False)
        if op=="plan": return json.dumps(build_plan(file_path, scope), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ catala error: {e}"

__all__=["VERSION","SOURCE","LICENSE","info","build_plan","examples","check_view","handle_catala_command","tool_catala"]
