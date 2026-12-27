"""AUTOMATIC1111 WebUI integration for OKTIMAS.

Native (not copied) adapter for AUTOMATIC1111/stable-diffusion-webui: a
Gradio-based web UI for Stable Diffusion image generation. AGPL-3.0 upstream
is NOT copied; only a metadata/memory adapter is provided.

License: AGPL-3.0 (upstream); OKTIMAS ships native adapter only, no code copy.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _A1111_VERSION = version("automatic1111")
except PackageNotFoundError:
    _A1111_VERSION = None


def is_automatic1111_available() -> bool:
    return _A1111_VERSION is not None


def automatic1111_get_info() -> dict:
    return {
        "name": "AUTOMATIC1111 WebUI",
        "repo": "https://github.com/AUTOMATIC1111/stable-diffusion-webui",
        "license": "AGPL-3.0",
        "available": is_automatic1111_available(),
        "version": _A1111_VERSION,
        "capabilities": ["sd_txt2img", "sd_img2img", "inpaint", "controlnet"],
        "note": "AGPL-3.0 upstream not copied; native adapter only.",
    }


def automatic1111_add_memory(text: str, namespace: str = "automatic1111") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[automatic1111] {text}", ns=namespace)


def automatic1111_search_memory(query: str, namespace: str = "automatic1111", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def automatic1111_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "automatic1111", k: int = 3):
    if op == "info":
        return automatic1111_get_info()
    if op == "add":
        return automatic1111_add_memory(text, namespace)
    if op == "search":
        return automatic1111_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_automatic1111_available", "automatic1111_get_info", "automatic1111_add_memory",
           "automatic1111_search_memory", "automatic1111_tool"]