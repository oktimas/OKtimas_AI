"""Arize Phoenix Layer — brain/arize_phoenix_layer.py

Feature Source: Arize-ai/phoenix (Elastic-2.0 — pattern only, house-impl).

LLM observability: traces, spans, evaluations, datasets, experiments.
All local, zero network.

Commands (via handle_arize_phoenix, `phoenix ...`):
    phoenix check
    phoenix trace add <name>
    phoenix span add <trace> <name>
    phoenix eval add <trace> <metric> <score>
    phoenix dataset create <name>
    phoenix memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "phoenix_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"traces": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def arize_phoenix_get_info():
    s=_load(); return {"name":"Arize Phoenix","repo":"https://github.com/Arize-ai/phoenix","license":"Elastic-2.0 (pattern)","available":True,"version":VERSION,"traces":len(s["traces"])}
def trace_add(name):
    s=_load(); s["traces"][name]={"spans":[],"evals":[],"created":time.time()}; _save(s); return f"✅ trace '{name}' created"
def span_add(trace, sname):
    s=_load()
    if trace not in s["traces"]: return f"❌ trace '{trace}' not found"
    sid=uuid.uuid4().hex[:6]; s["traces"][trace]["spans"].append({"id":sid,"name":sname,"ts":time.time()}); _save(s)
    return f"📊 span {sid} ({sname}) added to '{trace}'"
def eval_add(trace, metric, score):
    s=_load()
    if trace not in s["traces"]: return f"❌ trace '{trace}' not found"
    s["traces"][trace]["evals"].append({"metric":metric,"score":float(score),"ts":time.time()}); _save(s)
    return f"⭐ eval: {metric}={score} on '{trace}'"
def dataset_create(name):
    s=_load(); s.setdefault("datasets",[]).append({"name":name,"rows":0,"ts":time.time()}); _save(s); return f"📚 dataset '{name}' created"
def memory_add(text, namespace="arize_phoenix"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="arize_phoenix", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_arize_phoenix(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("phoenix","arize_phoenix"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"📊 PHOENIX LAYER v{VERSION} — traces={len(s['traces'])}"
    if sub=="trace":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ phoenix trace add <name>"
        return trace_add(bits[1].strip())
    if sub=="span":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ phoenix span add <trace> <name>"
        return span_add(bits[1], bits[2])
    if sub=="eval":
        bits=rest.split(maxsplit=3)
        if len(bits)<4 or bits[0]!="add": return "❌ phoenix eval add <trace> <metric> <score>"
        return eval_add(bits[1], bits[2], bits[3])
    if sub=="dataset":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ phoenix dataset create <name>"
        return dataset_create(bits[1].strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ phoenix memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ phoenix commands: check | trace add | span add | eval add | dataset create | memory add|search"
__all__=["is_available","arize_phoenix_get_info","trace_add","span_add","eval_add","dataset_create","memory_add","memory_search","handle_arize_phoenix"]
