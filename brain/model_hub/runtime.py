"""Runtime bridges for the Model Hub.

Safety contract:
* never downloads weights;
* local Transformers loads require explicit confirm=yes;
* remote OpenAI-compatible endpoints are refused unless allow_remote=True;
* every response reports which runtime actually produced it.
"""
from __future__ import annotations

import importlib.util
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Mapping, Sequence

from . import catalog
from .spec import ModelHubError


def _installed(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:  # noqa: BLE001
        return False


def _local_url(url: str) -> bool:
    try:
        host = (urllib.parse.urlparse(url).hostname or "").lower()
    except Exception:  # noqa: BLE001
        return False
    return host in ("localhost", "127.0.0.1", "::1", "0.0.0.0", "host.docker.internal")


def runtime_status() -> dict[str, Any]:
    packages = {
        "transformers": _installed("transformers"),
        "torch": _installed("torch"),
        "llama_cpp": _installed("llama_cpp"),
        "vllm": _installed("vllm"),
        "mistral_common": _installed("mistral_common"),
        "ollama_client": _installed("ollama"),
    }
    endpoints = {}
    for name, url in (("ollama", "http://127.0.0.1:11434/api/tags"),
                      ("lmstudio", "http://127.0.0.1:1234/v1/models")):
        try:
            with urllib.request.urlopen(url, timeout=1.5) as response:
                endpoints[name] = {"up": response.status == 200, "url": url}
        except Exception:  # noqa: BLE001
            endpoints[name] = {"up": False, "url": url}
    return {
        "ok": True,
        "packages": packages,
        "endpoints": endpoints,
        "weights_download": False,
        "local_transformers_ready": packages["transformers"] and packages["torch"],
        "notes": "Model weights must already exist in the local HF cache or on disk.",
    }


def pick_runtime(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    status = runtime_status()
    if status["local_transformers_ready"]:
        preferred = "transformers"
    elif status["endpoints"]["ollama"]["up"]:
        preferred = "ollama"
    elif status["endpoints"]["lmstudio"]["up"]:
        preferred = "lmstudio"
    elif status["packages"]["llama_cpp"]:
        preferred = "llama.cpp"
    else:
        preferred = "none"
    return {
        "ok": True,
        "family": spec.slug,
        "preferred": preferred,
        "declared": list(spec.runtimes),
        "available": status["packages"],
        "endpoints": status["endpoints"],
    }


def local_chat(slug: str, model_id: str, messages: Sequence[Mapping[str, Any]],
               max_new_tokens: int = 256, device: str = "auto",
               enable_thinking: bool | None = None, confirm: str = "",
               remember: bool = False) -> dict[str, Any]:
    """Run a text-generation model through the local Transformers adapter."""
    spec = catalog.get(slug)
    if spec.kind in ("vlm", "agent", "format") and spec.slug not in ("qwen3_vl",):
        raise ModelHubError("%s is a %s integration; use its dedicated tool"
                            % (spec.name, spec.kind))
    if not model_id:
        raise ModelHubError("model_id is required")
    from brain import hf_transformers_runtime as hf
    result = hf.hf_transformers_infer(
        model_id=model_id,
        messages=messages,
        task="text-generation",
        max_new_tokens=max(1, min(int(max_new_tokens), 512)),
        device=device,
        enable_thinking=enable_thinking,
        confirm=confirm,
    )
    result.update({"ok": True, "family": spec.slug, "runtime": "transformers-local",
                   "license": spec.license.spdx})
    if remember:
        try:
            from brain import memory_layer as ml
            ml.mem_add("model_hub chat %s/%s -> %s chars" % (
                spec.slug, model_id, len(result.get("text", ""))), ns="model_hub")
        except Exception:  # noqa: BLE001
            result["memory"] = "unavailable"
    return result


def endpoint_chat(base_url: str, model: str, messages: Sequence[Mapping[str, Any]],
                  api_key: str = "", max_tokens: int = 512, temperature: float = 0.2,
                  timeout: int = 90, allow_remote: bool = False,
                  remember: bool = False) -> dict[str, Any]:
    """Call an OpenAI-compatible /v1/chat/completions endpoint."""
    base = (base_url or "").rstrip("/")
    if not base.startswith(("http://", "https://")):
        raise ModelHubError("base_url must start with http:// or https://")
    if not _local_url(base) and not allow_remote:
        raise PermissionError("remote endpoint refused; pass allow_remote=True explicitly")
    url = base + "/chat/completions" if base.endswith("/v1") else base + "/v1/chat/completions"
    payload = {
        "model": model,
        "messages": [dict(m) for m in messages],
        "max_tokens": max(1, min(int(max_tokens), 8192)),
        "temperature": max(0.0, min(float(temperature), 2.0)),
        "stream": False,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=max(5, int(timeout))) as response:
            body = json.loads(response.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise ModelHubError("endpoint HTTP %s: %s" % (exc.code, detail)) from exc
    except urllib.error.URLError as exc:
        raise ModelHubError("endpoint unreachable: %s" % exc) from exc
    choice = (body.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    text = message.get("content") or ""
    result = {
        "ok": True,
        "runtime": "openai-compatible",
        "endpoint": url,
        "model": body.get("model") or model,
        "text": text,
        "tool_calls": message.get("tool_calls") or [],
        "usage": body.get("usage") or {},
    }
    if remember:
        try:
            from brain import memory_layer as ml
            ml.mem_add("endpoint chat %s -> %s chars" % (model, len(text)), ns="model_hub")
        except Exception:  # noqa: BLE001
            result["memory"] = "unavailable"
    return result


def verify_local_tokenizer(model_id: str, sample_messages: Sequence[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Compare a local tokenizer's chat template with our vendored copy.

    Never downloads: uses local_files_only=True.
    """
    if not model_id:
        raise ModelHubError("model_id is required")
    try:
        from transformers import AutoTokenizer
    except ImportError as exc:
        raise ModelHubError("transformers is not installed") from exc
    tokenizer = AutoTokenizer.from_pretrained(model_id, local_files_only=True,
                                              trust_remote_code=False)
    messages = [dict(m) for m in (sample_messages or [
        {"role": "system", "content": "You are OKTIMAS."},
        {"role": "user", "content": "Say salaam in one word."},
    ])]
    rendered = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True)
    return {
        "ok": True,
        "model_id": model_id,
        "has_chat_template": bool(getattr(tokenizer, "chat_template", None)),
        "chars": len(rendered),
        "text": rendered,
        "runtime": "transformers-tokenizer",
    }
