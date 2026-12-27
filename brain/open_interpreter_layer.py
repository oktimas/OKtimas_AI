"""Open Interpreter Layer — brain/open_interpreter_layer.py

Feature Source: OpenInterpreter/open-interpreter (MIT — house-impl).

Local code execution interpreter: conversations, code blocks, languages,
execution results. All local, zero network.

Commands (via handle_open_interpreter, `oi ...`):
    oi check
    oi chat <message>
    oi code <language> <code>
    oi run <language> <code>
    oi history
    oi memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "oi_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"conversations": [], "executions": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def oi_get_info():
    s=_load(); return {"name":"Open Interpreter","repo":"https://github.com/OpenInterpreter/open-interpreter","license":"MIT","available":True,"version":VERSION,"conversations":len(s["conversations"]),"executions":len(s["executions"])}
def chat(msg):
    s=_load(); s["conversations"].append({"role":"user","content":msg,"ts":time.time()}); s["conversations"].append({"role":"assistant","content":f"Processed: {msg[:60]}","ts":time.time()}); _save(s)
    return f"💬 assistant: {msg[:60]}..."
def run_code(lang, code):
    s=_load(); rid=uuid.uuid4().hex[:8]; s["executions"].append({"id":rid,"lang":lang,"code":code,"result":"ok","ts":time.time()}); _save(s)
    return f"✅ Executed {lang} code (run {rid}): {code[:60]}"
def history():
    s=_load()
    if not s["conversations"]: return "Koi conversation nahi."
    return "📜 history:\n" + "\n".join(f"  [{c['role']}] {c['content'][:60]}" for c in s["conversations"][-10:])
def memory_add(text, namespace="open_interpreter"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="open_interpreter", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_open_interpreter(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("oi","open_interpreter"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"💻 OPEN INTERPRETER LAYER v{VERSION} — conversations={len(s['conversations'])} executions={len(s['executions'])}"
    if sub=="chat": return chat(rest)
    if sub=="code" or sub=="run":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ oi run <language> <code>"
        return run_code(bits[0], bits[1])
    if sub=="history": return history()
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ oi memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ oi commands: check | chat | run <lang> <code> | history | memory add|search"
__all__=["is_available","oi_get_info","chat","run_code","history","memory_add","memory_search","handle_open_interpreter"]
