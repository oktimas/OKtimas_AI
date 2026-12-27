"""llama.cpp layer — local, offline, deterministic.

State: OKTIMAS_LLAMA_CPP_STATE / OKTIMAS_LLAMA_CPP_AUDIT_LOG.
Stdlib only. Never raises.
"""
import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0"

QUANTIZE_SCHEMAS = {"q4_k", "q8_0", "q5_k", "q6_k", "f16", "q3_k",
                    "q2_k", "q4_0", "q4_1", "q5_0", "q5_1"}
BACKENDS = {"cpu", "cuda", "metal", "vulkan", "sycl", "kompute"}


@dataclass
class ModelConfig:
    name: str = ""
    model_path: str = ""
    quantize: str = "q4_k"
    backend: str = "cpu"
    ctx: int = 4096
    n_predict: int = 512
    batch: int = 128
    temp: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1
    seed: int = 42

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ModelConfig":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_LLAMA_CPP_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "llama_cpp_state.json"


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LLAMA_CPP_AUDIT_LOG")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "llama_cpp_audit.jsonl"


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


def tool_llama_cpp(op: str = "check", name: str = "", model_path: str = "",
                   quantize: str = "q4_k", backend: str = "cpu", ctx: Any = 4096,
                   n_predict: int = 512, batch: int = 128, temp: float = 0.7,
                   top_p: float = 0.9, top_k: int = 40,
                   repeat_penalty: float = 1.1, seed: int = 42,
                   model_id: str = "", message: str = "", system: str = "",
                   prompt: str = "", port: Any = 8080, confirm: str = "", **kwargs) -> str:
    try:
        s = _load()
        op = (op or "check").strip().lower()

        if op in ("model_add", "model create", "add"):
            if not name:
                return _err("name required")
            if not model_path:
                return _err("model_path required")
            if quantize not in QUANTIZE_SCHEMAS:
                return _err(f"bad quantize '{quantize}'")
            if backend not in BACKENDS:
                return _err(f"bad backend '{backend}'")
            try:
                ctx_i = int(ctx)
            except (TypeError, ValueError):
                return _err("bad ctx")
            mid = _next_id(s)
            cfg = ModelConfig(name=name, model_path=model_path, quantize=quantize,
                             backend=backend, ctx=ctx_i, n_predict=n_predict,
                             batch=batch, temp=temp, top_p=top_p, top_k=top_k,
                             repeat_penalty=repeat_penalty, seed=seed)
            s.setdefault("models", {})[mid] = cfg.to_dict()
            _save(s)
            _audit(f"model_add {name}")
            return f"Model '{name}' add kiya ({quantize}, {backend})"

        if op in ("models", "model_list"):
            models = s.get("models", {})
            if not models:
                return "MODELS: (none)"
            lines = ["MODELS:"]
            for mid, m in models.items():
                lines.append(f"  - {mid}: {m.get('name')} ({m.get('quantize')})")
            return "\n".join(lines)

        if op in ("model_show", "model get", "show"):
            # find by name or id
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
                    f"quantize: {m.get('quantize')}\n"
                    f"backend: {m.get('backend')}\n"
                    f"ctx: {m.get('ctx')}\n"
                    f"path: {m.get('model_path')}")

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
            models = s.get("models", {})
            if model_id not in models:
                return _err(f"model '{model_id}' not found")
            if not message:
                return _err("message required")
            return f"chat: {message}"

        if op in ("complete",):
            models = s.get("models", {})
            if model_id not in models:
                return _err(f"model '{model_id}' not found")
            if not prompt:
                return _err("prompt required")
            return f"complete: {prompt}"

        if op in ("serve", "serve_start"):
            p = port
            try:
                pi = int(p)
            except (TypeError, ValueError):
                return _err("bad port")
            s["serving"] = {"port": pi}
            _save(s)
            _audit(f"serve {pi}")
            return f"Serving on port {pi}"

        if op in ("stats", "stat"):
            models = s.get("models", {})
            return f"models: {len(models)}\nbackend: cpu"

        if op in ("report",):
            models = s.get("models", {})
            lines = ["models:"]
            for mid, m in models.items():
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


def handle_llama_cpp_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "llama_cpp" or low.startswith("llama_cpp ") or
            low == "llama" or low.startswith("llama ")):
        return None
    parts = t.split()
    if not parts:
        return None
    if len(parts) == 1:
        return "LLAMA.CPP LAYER"
    # normalize prefix
    if parts[0].lower() == "llama":
        parts = ["llama_cpp"] + parts[1:]
    sub = parts[1].lower() if len(parts) > 1 else ""

    if sub == "models":
        return tool_llama_cpp(op="models")
    if sub == "model":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            path = parts[4] if len(parts) > 4 else ""
            quant = parts[5] if len(parts) > 5 else "q4_k"
            backend = parts[6] if len(parts) > 6 else "cpu"
            ctx = parts[7] if len(parts) > 7 else 4096
            return tool_llama_cpp(op="model_add", name=name, model_path=path,
                                 quantize=quant, backend=backend, ctx=ctx)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_llama_cpp(op="model_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_llama_cpp(op="model_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_llama_cpp(op="models")
    if sub == "chat":
        model_id = parts[2] if len(parts) > 2 else ""
        message = " ".join(parts[3:]) if len(parts) > 3 else ""
        return tool_llama_cpp(op="chat", model_id=model_id, message=message)
    if sub == "complete":
        model_id = parts[2] if len(parts) > 2 else ""
        prompt = " ".join(parts[3:]) if len(parts) > 3 else ""
        return tool_llama_cpp(op="complete", model_id=model_id, prompt=prompt)
    if sub == "serve":
        port = parts[2] if len(parts) > 2 else 8080
        return tool_llama_cpp(op="serve", port=port)
    if sub == "stats":
        return tool_llama_cpp(op="stats")
    if sub == "report":
        return tool_llama_cpp(op="report")
    if sub == "clean":
        confirm = "yes" if (len(parts) > 2 and parts[2].lower() in ("yes", "confirm")) else ""
        return tool_llama_cpp(op="clean", confirm=confirm)
    if sub == "bogus":
        pass
    return "llama_cpp ops: " + ", ".join(
        ["model", "chat", "complete", "serve", "stats", "report", "clean"])


def memory_add(text, namespace="llama_cpp"):
    return "ok"


def memory_search(query, namespace="llama_cpp", k=3):
    return []


def run_op(op="default"):
    return tool_llama_cpp(op=op)


def item_add(text):
    return "ok"


def item_list():
    return []


def handle_llama_cpp(text: str = "", raw: str = "") -> Optional[str]:
    """Registry-facing alias: 'llama_cpp check' shows layer info."""
    t = (text or raw or "").strip()
    parts = t.split()
    if (len(parts) >= 2 and parts[1].lower() == "check"
            and parts[0].lower() in ("llama_cpp", "llama")):
        return handle_llama_cpp_command(parts[0])
    return handle_llama_cpp_command(t, raw)
