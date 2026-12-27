"""Ollama Bridge — brain/ollama_bridge.py

Feature adopted: ollama/ollama (MIT) — local LLM runtime.
Pattern: HTTP API on localhost:11434. OKTIMAS universal_llm provider
extension — offline brain (internet ke bagair bhi agent chalе).

Commands (via handle_ollama_command, `ollama ...`):
    ollama status            — server running? models list
    ollama models            — installed models
    ollama pull <model>      — model download (approval-gated by user)
    ollama ask <model> <q>   — direct ask
    ollama wire <model>      — universal_llm provider add (offline mode)
"""

from __future__ import annotations

import json
import os
import urllib.request
import urllib.error

HOST = "http://localhost:11434"
TIMEOUT = 60


def _get(path: str, timeout: int = 5):
    req = urllib.request.Request(HOST + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _post(path: str, payload: dict, timeout: int = TIMEOUT, stream: bool = False):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(HOST + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def server_status() -> str:
    try:
        tags = _get("/api/tags", timeout=3)
        models = tags.get("models", [])
        lines = [f"🦙 Ollama RUNNING — {len(models)} models:"]
        for m in models:
            size_gb = m.get("size", 0) / (1024**3)
            lines.append(f"  • {m.get('name', '?')} ({size_gb:.1f} GB)")
        if not models:
            lines.append("  (koi model nahi — 'ollama pull llama3.2:3b' chalao)")
        return "\n".join(lines)
    except (urllib.error.URLError, ConnectionError, OSError):
        return ("❌ Ollama server nahi chal raha (localhost:11434).\n"
                "   Install: https://ollama.com/download\n"
                "   Start: 'ollama serve' ya Ollama app kholo")


def models_list() -> str:
    try:
        tags = _get("/api/tags")
    except Exception as exc:
        return f"❌ {server_status()}"
    models = tags.get("models", [])
    if not models:
        return "Koi model installed nahi."
    lines = [f"📦 {len(models)} models:"]
    for m in sorted(models, key=lambda x: x.get("name", "")):
        size_gb = m.get("size", 0) / (1024**3)
        modified = (m.get("modified_at", "") or "")[:10]
        lines.append(f"  {m.get('name'):30} {size_gb:5.1f} GB  {modified}")
    return "\n".join(lines)


def pull_model(model: str) -> str:
    """Model download — stream progress (Ollama pull)."""
    model = str(model or "").strip()
    if not model:
        return "❌ Model naam do — 'ollama pull llama3.2:3b'"
    # streaming pull — chunks read karke final status
    data = json.dumps({"name": model, "stream": False}).encode("utf-8")
    req = urllib.request.Request(HOST + "/api/pull", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=1800) as r:  # 30 min
            raw = r.read().decode("utf-8")
        final = json.loads(raw)
        status = final.get("status", "done")
        return f"✅ Pull complete: {model} — {status}"
    except urllib.error.HTTPError as exc:
        return f"❌ Pull fail (HTTP {exc.code}): model exist karta hai? '{model}'"
    except (ValueError, TypeError) as exc:
        return f"❌ Pull fail (bad response): {str(exc)[:150]}"
    except Exception as exc:
        return f"❌ Pull fail ({type(exc).__name__}): {str(exc)[:150]}"


def ask(model: str, question: str, system: str = "") -> str:
    """Direct ask — generate endpoint."""
    model = str(model or "").strip()
    question = str(question or "").strip()
    if not model or not question:
        return "❌ Format: ollama ask <model> <question>"
    payload = {"model": model, "prompt": question, "stream": False}
    if system:
        payload["system"] = system[:2000]
    try:
        result = _post("/api/generate", payload, timeout=300)
        answer = (result.get("response") or "").strip()
        eval_count = result.get("eval_count", 0)
        return (f"🦙 {model}:\n{answer[:2000]}"
                + (f"\n   ({eval_count} tokens)" if eval_count else ""))
    except Exception as exc:
        return f"❌ Ask fail ({type(exc).__name__}): {str(exc)[:150]}"


def wire_provider(model: str) -> str:
    """universal_llm mein Ollama provider register (offline brain)."""
    model = str(model or "").strip()
    if not model:
        return "❌ Model naam do — pehle 'ollama models' dekho"
    try:
        # smoke test
        result = _post("/api/generate",
                       {"model": model, "prompt": "hi", "stream": False},
                       timeout=60)
        if not result.get("response"):
            return "❌ Model responded empty — sahi naam?"
    except Exception as exc:
        return f"❌ Wire fail — Ollama chal raha hai? ({str(exc)[:100]})"
    # env var set (universal_llm provider chain reads this)
    os.environ["OKTIMAS_LOCAL_LLM"] = f"ollama:{model}"
    return (f"🔗 WIRED: OKTIMAS_LOCAL_LLM=ollama:{model}\n"
            "   Ab universal_llm offline fallback isi model se karega.\n"
            "   (Session-level — permanent ke liye .env mein daalo)")


def handle_ollama_command(text: str, raw: str = ""):
    """`ollama ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "ollama":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "status":
        return server_status()
    if sub in ("models", "list"):
        return models_list()
    if sub == "pull":
        return pull_model(rest)
    if sub == "ask":
        model, _, q = rest.partition(" ")
        return ask(model, q)
    if sub == "wire":
        return wire_provider(rest)
    return ("❌ ollama commands: status | models | pull <model> | "
            "ask <model> <q> | wire <model>")
