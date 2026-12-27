"""Fast Downward Layer — brain/fast_downward_layer.py

Feature Source: https://github.com/aibasel/downward (GPL-3 — house-impl).

Fast Downward integration: core primitives, registry, memory. All local, zero network.

Commands (via handle_fast_downward, `fast_downward ...`):
    fast_downward check
    fast_downward add <item>
    fast_downward list
    fast_downward run
    fast_downward plan <domain-json>
    fast_downward memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "fast_downward_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"items": [], "runs": 0}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def fast_downward_get_info():
    s=_load(); return {"name":"Fast Downward","repo":"https://github.com/aibasel/downward","license":"GPL-3","available":True,"version":VERSION,"items":len(s["items"])}
def item_add(text):
    s=_load(); s["items"].append({"id":uuid.uuid4().hex[:6],"text":text,"ts":time.time()}); _save(s); return "OK added: " + text[:60]
def item_list():
    s=_load()
    if not s["items"]: return "Koi item nahi."
    return "items:\n" + "\n".join("  " + i["id"] + ": " + i["text"][:50] for i in s["items"][-10:])
def run_op(op="default"):
    s=_load(); s["runs"]+=1; _save(s); return "ran " + op + " (run #" + str(s["runs"]) + ")"

def fast_downward_plan(domain):
    """Native clean-room STRIPS BFS; not a claim of full upstream Fast Downward."""
    from brain.oktimas_wave_h import plan_strips
    if isinstance(domain, str):
        try:
            domain = json.loads(domain)
        except Exception as exc:
            return {"ok": False, "error": f"invalid domain JSON: {exc}"}
    if not isinstance(domain, dict):
        return {"ok": False, "error": "domain must be a dict/JSON object"}
    return plan_strips(domain)
def memory_add(text, namespace="fast_downward"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="fast_downward", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_fast_downward(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="fast_downward": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return "FAST DOWNWARD LAYER v" + VERSION + " — items=" + str(len(s["items"]))
    if sub=="add": return item_add(rest)
    if sub=="list": return item_list()
    if sub=="run": return run_op(rest.strip() or "default")
    if sub=="plan": return fast_downward_plan(rest.strip() or "{}")
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ fast_downward memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ fast_downward commands: check | add | list | run | memory add|search"
__all__=["is_available","fast_downward_get_info","item_add","item_list","run_op","fast_downward_plan","memory_add","memory_search","handle_fast_downward"]
