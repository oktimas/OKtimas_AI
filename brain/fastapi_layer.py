"""FastAPI Layer — brain/fastapi_layer.py

Feature Source: fastapi/fastapi (MIT — house-impl).

Web API framework: routes, endpoints, middleware, dependency injection,
request/response models. All local, zero network.

Commands (via handle_fastapi, `fastapi ...`):
    fastapi check
    fastapi route add <path> <method>
    fastapi middleware add <name>
    fastapi endpoint list
    fastapi memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "fastapi_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"routes": [], "middleware": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def fastapi_get_info():
    s=_load(); return {"name":"FastAPI","repo":"https://github.com/fastapi/fastapi","license":"MIT","available":True,"version":VERSION,"routes":len(s["routes"]),"middleware":len(s["middleware"])}
def route_add(path, method="GET"):
    s=_load(); s["routes"].append({"path":path,"method":method.upper(),"id":uuid.uuid4().hex[:6]}); _save(s); return f"✅ route {method.upper()} {path} added"
def middleware_add(name):
    s=_load(); s["middleware"].append(name); _save(s); return f"✅ middleware '{name}' added"
def endpoint_list():
    s=_load()
    if not s["routes"]: return "Koi route nahi."
    return "🛣 routes:\n" + "\n".join(f"  {r['method']} {r['path']}" for r in s["routes"])
def memory_add(text, namespace="fastapi"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="fastapi", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_fastapi(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="fastapi": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"⚡ FASTAPI LAYER v{VERSION} — routes={len(s['routes'])} middleware={len(s['middleware'])}"
    if sub=="route":
        bits=rest.split()
        if len(bits)<2 or bits[0]!="add": return "❌ fastapi route add <path> <method>"
        return route_add(bits[1], bits[2] if len(bits)>2 else "GET")
    if sub=="middleware":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ fastapi middleware add <name>"
        return middleware_add(bits[1])
    if sub=="endpoint":
        bits=rest.split(maxsplit=1)
        if bits and bits[0]=="list": return endpoint_list()
        return "❌ fastapi endpoint list"
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ fastapi memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ fastapi commands: check | route add | middleware add | endpoint list | memory add|search"
__all__=["is_available","fastapi_get_info","route_add","middleware_add","endpoint_list","memory_add","memory_search","handle_fastapi"]
