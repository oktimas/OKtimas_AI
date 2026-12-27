"""DeepSeek-V3 model-family adapter over OKTIMAS's local vLLM integration."""

from __future__ import annotations

from typing import Any


_UPSTREAM = "https://github.com/deepseek-ai/DeepSeek-V3"
_MODEL_ID = "deepseek-ai/DeepSeek-V3"
_DEFAULT_BASE_URL = "http://localhost:8000"


def deepseek_v3_get_info() -> dict[str, Any]:
    """Return model, license, and runtime requirements without contacting a server."""
    return {
        "name": "DeepSeek-V3",
        "upstream": _UPSTREAM,
        "code_license": "MIT",
        "code_license_url": f"{_UPSTREAM}/blob/main/LICENSE-CODE",
        "model_license": "DeepSeek License Agreement",
        "model_license_url": f"{_UPSTREAM}/blob/main/LICENSE-MODEL",
        "model_id": _MODEL_ID,
        "parameters": 671_000_000_000,
        "activated_parameters_per_token": 37_000_000_000,
        "context_length": 128_000,
        "runtime": "Existing OKTIMAS vLLM OpenAI-compatible local API",
        "default_base_url": _DEFAULT_BASE_URL,
        "model_weights_downloaded": False,
        "network_scope": "loopback-only through brain.vllm_integration",
        "license_note": (
            "Model weights have separate use-based restrictions; review the "
            "model license and model card before use or redistribution."
        ),
    }


def deepseek_v3_runtime_status(
    base_url: str = _DEFAULT_BASE_URL,
    timeout: float = 10.0,
    model_id: str = "",
) -> dict[str, Any]:
    """Check a local vLLM endpoint and optionally whether it serves this model ID."""
    from brain.vllm_integration import vllm_runtime_status

    status = vllm_runtime_status(base_url=base_url, timeout=timeout)
    requested_model = str(model_id or "").strip()
    result = {
        "model_family": "DeepSeek-V3",
        "upstream": _UPSTREAM,
        **status,
    }
    if requested_model:
        result["requested_model_id"] = requested_model
        result["model_served"] = requested_model in status["models"]
    return result


def deepseek_v3_chat(
    model_id: str = _MODEL_ID,
    message: str = "",
    system: str = "",
    base_url: str = _DEFAULT_BASE_URL,
    timeout: float = 60.0,
    max_tokens: int = 512,
) -> dict[str, Any]:
    """Send a chat request to the selected model on the local vLLM server."""
    model_id = str(model_id or "").strip()
    if not model_id:
        raise ValueError("model_id must identify the DeepSeek-V3 model served locally")
    from brain.vllm_integration import vllm_chat

    result = vllm_chat(
        model=model_id,
        message=message,
        system=system,
        base_url=base_url,
        timeout=timeout,
        max_tokens=max_tokens,
    )
    return {"model_family": "DeepSeek-V3", **result}


def deepseek_v3_dispatch(
    op: str = "info",
    model_id: str = _MODEL_ID,
    message: str = "",
    system: str = "",
    base_url: str = _DEFAULT_BASE_URL,
    timeout: float = 60.0,
    max_tokens: int = 512,
) -> dict[str, Any]:
    """Dispatch DeepSeek-V3 info, local status, or local chat operations."""
    operation = str(op or "info").strip().casefold()
    if operation in ("info", "get_info"):
        return deepseek_v3_get_info()
    if operation in ("status", "runtime_status"):
        return deepseek_v3_runtime_status(base_url, timeout, model_id)
    if operation == "chat":
        return deepseek_v3_chat(
            model_id=model_id,
            message=message,
            system=system,
            base_url=base_url,
            timeout=timeout,
            max_tokens=max_tokens,
        )
    raise ValueError("op must be info, status, or chat")


__all__ = [
    "deepseek_v3_get_info",
    "deepseek_v3_runtime_status",
    "deepseek_v3_chat",
    "deepseek_v3_dispatch",
]
