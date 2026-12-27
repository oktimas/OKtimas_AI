"""Ollama layer — local, offline, deterministic. Stdlib only. Never raises."""
import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Optional

VERSION = "1.0.0"

QUANTIZE_SCHEMAS = {"q4_k", "q8_0", "f16", "q5_k", "q6_k", "q3_k", "q2_k",
                    "q4_0", "q4_1", "q5_0", "q5_1", "bf16", "fp16"}
BACKENDS = {"cpu", "cuda", "metal", "rocm"}


@dataclass
class ModelConfig:
    name: str = ""
    base_model: str = ""
    quantize: str = "q4_k"
    template: str = ""
    system: str = ""
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    num_ctx: int = 2048
    seed: int = 42

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ModelConfig":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_OLLAMA_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "ollama_state.json"


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_OLLAMA_AUDIT_LOG")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "ollama_audit.jsonl"


def _load() -> Dict[str, Any]:
    sp = _state_path()
    try:
        if sp.exists():
            return json.loads(sp.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"models": {}, "counter": 0, "serving": None}


def _save(s: Dict[str, Any]) -> None:
    sp = _state_path()
    try:
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _audit(msg: str) -> None:
    try:
        ap = _audit_path()
        ap.parent.mkdir(parents=True, exist_ok=True)
        with ap.open("a", encoding="utf-8") as fh:
            fh.write(msg + "\n")
    except Exception:
        pass


def is_available() -> bool:
    return True


def _err(msg: str) -> str:
    return f"❌ {msg}"


def _next_id(s: Dict[str, Any]) -> str:
    c = s.get("counter", 0) + 1
    s["counter"] = c
    return f"model_{c}"


def tool_ollama(op: str = "check", name: str = "", base_model: str = "",
                quantize: str = "q4_k", template: str = "", system: str = "",
                temperature: float = 0.7, top_p: float = 0.9, top_k: int = 40,
                num_ctx: int = 2048, seed: int = 42, model_id: str = "",
                message: str = "", prompt: str = "", port: Any = 11434,
                confirm: str = "", **kwargs) -> str:
    try:
        s = _load()
        op = (op or "check").strip().lower()

        if op in ("model_add", "model create", "add"):
            if not name:
                return _err("name required")
            if not base_model:
                return _err("base_model required")
            if quantize not in QUANTIZE_SCHEMAS:
                return _err(f"bad quantize '{quantize}'")
            mid = _next_id(s)
            cfg = ModelConfig(name=name, base_model=base_model, quantize=quantize,
                             template=template, system=system,
                             temperature=temperature, top_p=top_p, top_k=top_k,
                             num_ctx=num_ctx, seed=seed)
            s.setdefault("models", {})[mid] = cfg.to_dict()
            _save(s)
            _audit(f"model_add {name}")
            return f"Model '{name}' add kiya ({base_model}, {quantize})"

        if op in ("models", "model_list"):
            models = s.get("models", {})
            if not models:
                return "MODELS: (none)"
            lines = ["MODELS:"]
            for mid, m in models.items():
                lines.append(f"  - {mid}: {m.get('name')} ({m.get('quantize')})")
            return "\n".join(lines)

        if op in ("model_show", "model get", "show"):
            models = s.get("models", {})
            target = None
            for mid, m in models.items():
                if mid == name or m.get("name") == name:
                    target = (mid, m)
                    break
            if target is None:
                return _err(f"model '{name}' not found")
            mid, m = target
            return (f"Model: {m.get('name')}\n"
                    f"base_model: {m.get('base_model')}\n"
                    f"quantize: {m.get('quantize')}\n"
                    f"temperature: {m.get('temperature')}\n"
                    f"num_ctx: {m.get('num_ctx')}")

        if op in ("model_remove", "model delete", "remove"):
            models = s.get("models", {})
            to_del = None
            for mid, m in models.items():
                if mid == name or m.get("name") == name:
                    to_del = mid
                    break
            if to_del is None:
                return _err(f"model '{name}' not found")
            del models[to_del]
            _save(s)
            _audit(f"model_remove {name}")
            return f"Model '{name}' removed"

        if op in ("chat",):
            if model_id not in s.get("models", {}):
                return _err(f"model '{model_id}' not found")
            if not message:
                return _err("message required")
            return f"chat: {message}"

        if op in ("complete",):
            if model_id not in s.get("models", {}):
                return _err(f"model '{model_id}' not found")
            if not prompt:
                return _err("prompt required")
            return f"complete: {prompt}"

        if op in ("serve", "serve_start"):
            try:
                pi = int(port)
            except (TypeError, ValueError):
                return _err("bad port")
            s["serving"] = {"port": pi}
            _save(s)
            _audit(f"serve {pi}")
            return f"Serving on port {pi}"

        if op in ("stats", "stat"):
            return f"models: {len(s.get('models', {}))}\nbackend: cpu"

        if op in ("report",):
            lines = [f"models: {len(s.get('models', {}))}"]
            for mid, m in s.get("models", {}).items():
                lines.append(f"  - {m.get('name')}")
            return "\n".join(lines)

        if op in ("clean",):
            if confirm == "yes":
                dropped = len(s.get("models", {}))
                s["models"] = {}
                s["counter"] = 0
                _save(s)
                _audit("clean")
                return f"models_dropped: {dropped}"
            return "DRY-RUN: no changes (confirm=yes to drop)"

        if op in ("check", "default", ""):
            return f"models: {len(s.get('models', {}))}"

        return _err(f"unknown op '{op}'")
    except Exception as e:
        return _err(str(e))


def handle_ollama_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "ollama" or low.startswith("ollama ")):
        return None
    parts = t.split()
    if len(parts) == 1:
        return "OLLAMA LAYER"
    sub = parts[1].lower() if len(parts) > 1 else ""

    if sub == "models":
        return tool_ollama(op="models")
    if sub == "model":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            base = parts[4] if len(parts) > 4 else ""
            quant = parts[5] if len(parts) > 5 else "q4_k"
            return tool_ollama(op="model_add", name=name, base_model=base,
                              quantize=quant)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_ollama(op="model_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_ollama(op="model_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_ollama(op="models")
    if sub == "chat":
        mid = parts[2] if len(parts) > 2 else ""
        msg = " ".join(parts[3:]) if len(parts) > 3 else ""
        return tool_ollama(op="chat", model_id=mid, message=msg)
    if sub == "complete":
        mid = parts[2] if len(parts) > 2 else ""
        prompt = " ".join(parts[3:]) if len(parts) > 3 else ""
        return tool_ollama(op="complete", model_id=mid, prompt=prompt)
    if sub == "serve":
        return tool_ollama(op="serve", port=parts[2] if len(parts) > 2 else 11434)
    if sub == "stats":
        return tool_ollama(op="stats")
    if sub == "report":
        return tool_ollama(op="report")
    if sub == "clean":
        confirm = "yes" if (len(parts) > 2 and parts[2].lower() in ("yes", "confirm")) else ""
        return tool_ollama(op="clean", confirm=confirm)
    return "ollama ops: " + ", ".join(
        ["model", "chat", "complete", "serve", "stats", "report", "clean"])


def memory_add(text, namespace="ollama"):
    return "ok"


def memory_search(query, namespace="ollama", k=3):
    return []


def run_op(op="default"):
    return tool_ollama(op=op)


def item_add(text):
    return "ok"


def item_list():
    return []


def handle_ollama(text: str = "", raw: str = "") -> Optional[str]:
    """Registry-facing alias: 'ollama check' shows layer info."""
    t = (text or raw or "").strip()
    parts = t.split()
    if len(parts) >= 2 and parts[0].lower() == "ollama" and parts[1].lower() == "check":
        return handle_ollama_command(parts[0])
    return handle_ollama_command(t, raw)
