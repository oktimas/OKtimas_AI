"""Open Contracting Data Standard (OCDS) adapter layer v1.0
Source repo: https://github.com/open-contracting/standard (Apache-2.0).
No upstream source code copied; OKTIMAS native helper.
Provides OCDS release package template/build/check helpers.

Commands: ocds check|template <ocid>|validate <json>|info|audit [n]
"""
from __future__ import annotations
import json, os, time
from pathlib import Path
from typing import Any, Dict

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/open-contracting/standard"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"open_contracting_audit.jsonl"
_USAGE="ocds: check | template <ocid> | validate <json> | info | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_OCDS_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("ocds",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def info()->Dict[str,Any]:
    return {"ok":True,"name":"Open Contracting Data Standard","source":SOURCE,"license":LICENSE,
            "docs":"https://standard.open-contracting.org/","version_note":"Adapter builds basic OCDS release-package shape; full schema validation requires schema/jsonschema."}

def template(ocid:str="ocds-example-001")->Dict[str,Any]:
    ocid=(ocid or "ocds-example-001").strip()
    pkg={
        "version":"1.1",
        "uri":f"https://example.com/releases/{ocid}",
        "publishedDate":time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "releases":[{
            "ocid":ocid,
            "id":f"{ocid}-01",
            "date":time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tag":["tender"],
            "initiationType":"tender",
            "parties":[],
            "tender":{"id":"tender-001","title":"Example tender","status":"active"}
        }]
    }
    _audit("template",{"ocid":ocid})
    return {"ok":True,"package":pkg}

def validate_release_package(obj:Any)->Dict[str,Any]:
    # lightweight structural validation (no upstream schema copied)
    errors=[]
    if not isinstance(obj, dict): return {"ok":False,"valid":False,"errors":["root must be object"]}
    for k in ("releases",):
        if k not in obj: errors.append(f"missing:{k}")
    if "version" not in obj: errors.append("missing:version")
    rel=obj.get("releases")
    if rel is not None and not isinstance(rel, list): errors.append("releases must be list")
    if isinstance(rel, list):
        for i,r in enumerate(rel[:20]):
            if not isinstance(r, dict): errors.append(f"release[{i}] must be object"); continue
            for k in ("ocid","id","date","tag","initiationType"):
                if k not in r: errors.append(f"release[{i}] missing:{k}")
    # optional jsonschema if installed and schema path provided by env
    schema_path=os.environ.get("OKTIMAS_OCDS_SCHEMA")
    schema_used=False
    if schema_path and not errors:
        try:
            import jsonschema  # type: ignore
            schema=json.loads(Path(schema_path).read_text(encoding="utf-8"))
            jsonschema.validate(instance=obj, schema=schema)
            schema_used=True
        except Exception as e:
            errors.append(f"jsonschema:{e}")
    _audit("validate",{"ok":len(errors)==0,"schema":schema_used})
    return {"ok":len(errors)==0,"valid":len(errors)==0,"errors":errors,"schema_used":schema_used}

def check_view():
    return f"OCDS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | structural validation + template builder"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "ocds audit khali hai."
    return "ocds audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_ocds_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("ocds","opencontracting"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template":
        r=template(rest.strip() or "ocds-example-001"); return json.dumps(r["package"], indent=2, ensure_ascii=False)
    if sub=="validate":
        try: obj=json.loads(rest)
        except Exception as e: return f"❌ invalid json: {e}"
        r=validate_release_package(obj); return json.dumps(r, indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_ocds(op="check", ocid="ocds-example-001", json_text=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(ocid), ensure_ascii=False)
        if op=="validate": return json.dumps(validate_release_package(json.loads(json_text or "{}")), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ ocds error: {e}"

__all__=["VERSION","SOURCE","LICENSE","info","template","validate_release_package","check_view","handle_ocds_command","tool_ocds"]
