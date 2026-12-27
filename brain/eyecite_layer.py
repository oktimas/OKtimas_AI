"""eyecite adapter layer v1.0
Source repo: https://github.com/freelawproject/eyecite (BSD-2-Clause).
No upstream source code copied; OKTIMAS adapter/wrapper.
Uses optional `eyecite` package when installed; fallback limited regex citation detector.

Commands: eyecite check|find <text>|clean <text>|audit [n]
"""
from __future__ import annotations
import json, os, re
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/freelawproject/eyecite"
LICENSE="BSD-2-Clause"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"eyecite_audit.jsonl"
_USAGE="eyecite: check | find <text> | clean <text> | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_EYECITE_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("eyecite",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _pkg():
    try:
        import eyecite  # type: ignore
        return eyecite
    except Exception:
        return None

_CIT_RE = re.compile(r"\b\d+\s+[A-Z][A-Za-z\.\d]+\s+\d+\b(?:\s*\([^)]+\))?")

def clean_text(text:str)->Dict[str,Any]:
    t=str(text or "")
    if not t.strip(): return {"ok":False,"error":"text required"}
    try:
        from eyecite.clean import clean_text as ct  # type: ignore
        out=ct(t, [])
        _audit("clean",{"backend":"pkg"})
        return {"ok":True,"backend":"pkg:eyecite","text":str(out)[:10000]}
    except Exception:
        pass
    out=re.sub(r"\s+"," ", t).strip()
    _audit("clean",{"backend":"fallback"})
    return {"ok":True,"backend":"fallback","text":out[:10000]}

def find_citations(text:str)->Dict[str,Any]:
    t=str(text or "")
    if not t.strip(): return {"ok":False,"error":"text required"}
    try:
        from eyecite import get_citations  # type: ignore
        cites=get_citations(t)
        items=[]
        for c in cites[:100]:
            items.append({"type":type(c).__name__, "text":str(getattr(c,"matched_text",lambda: str(c))() if callable(getattr(c,"matched_text",None)) else getattr(c,"matched_text",str(c)))[:300]})
        _audit("find",{"backend":"pkg","n":len(items)})
        return {"ok":True,"backend":"pkg:eyecite","count":len(items),"citations":items}
    except Exception:
        pass
    items=[{"type":"regex","text":m.group(0)[:300]} for m in _CIT_RE.finditer(t)]
    # dedupe preserve order
    seen=set(); out=[]
    for it in items:
        k=it["text"]
        if k in seen: continue
        seen.add(k); out.append(it)
    _audit("find",{"backend":"fallback","n":len(out)})
    return {"ok":True,"backend":"regex-fallback-limited","count":len(out),"citations":out[:100]}

def check_view():
    pkg=_pkg(); backend="pkg:eyecite" if pkg else "regex-fallback-limited"
    return f"EYECITE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | backend={backend}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "eyecite audit khali hai."
    return "eyecite audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_eyecite_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="eyecite": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="find":
        r=find_citations(rest); 
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"EYECITE FIND ({r['backend']}) count={r['count']}:"]
        for c in r["citations"][:30]: lines.append(f"  - [{c['type']}] {c['text']}")
        return "\n".join(lines) if r["count"] else "EYECITE FIND: no citations detected"
    if sub=="clean":
        r=clean_text(rest); return f"❌ {r.get('error')}" if not r.get("ok") else f"EYECITE CLEAN ({r['backend']}):\n{r['text'][:1500]}"
    return f"❌ {_USAGE}"

def tool_eyecite(op="check", text=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="find": return json.dumps(find_citations(text), ensure_ascii=False)
        if op=="clean": return json.dumps(clean_text(text), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ eyecite error: {e}"

__all__=["VERSION","SOURCE","LICENSE","find_citations","clean_text","check_view","handle_eyecite_command","tool_eyecite"]
