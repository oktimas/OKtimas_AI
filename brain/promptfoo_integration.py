"""promptfoo integration for OKTIMAS — dual mode (engine + real CLI).

Dual strategy:
1. Engine mode (always): brain.promptfoo_layer v2.0 — zero-network,
   builtin providers (MIT port of promptfoo/promptfoo patterns).
2. CLI mode (optional): real promptfoo Node CLI (0.125.1) via npm install —
   used only when explicitly requested (``run_cli``), no network by default.

Historical note: original shim sat over the engine only. Now the real
Node CLI is detected and exposed too.
"""
from __future__ import annotations

import os
import shutil
import subprocess

from brain.promptfoo_layer import (
    VERSION as _ENGINE_VERSION,
    tool_promptfoo,
    check_view,
    register_provider,
    set_judge,
)


def is_promptfoo_available() -> bool:
    """Engine hamesha available (builtin providers, zero-network)."""
    return True


def find_promptfoo_cli() -> str | None:
    """Locate real promptfoo Node CLI if installed (npm global or PATH)."""
    exe = shutil.which("promptfoo")
    if exe:
        return exe
    pf = os.path.join(
        os.environ.get("APPDATA", ""), "npm", "node_modules",
        "promptfoo", "dist", "src", "entrypoint.js",
    )
    if os.path.exists(pf):
        return pf
    return None


def run_cli(args: list[str], timeout: int = 60) -> dict:
    """Run real promptfoo CLI (opt-in, local eval only)."""
    import sys
    exe = shutil.which("promptfoo")
    cmd = [exe] if exe else None
    if not cmd:
        entry = os.path.join(
            os.environ.get("APPDATA", ""), "npm", "node_modules",
            "promptfoo", "dist", "src", "entrypoint.js",
        )
        if os.path.exists(entry):
            node = shutil.which("node") or "node"
            cmd = [node, entry]
    if not cmd:
        return {"ok": False, "error": "promptfoo CLI not installed"}
    try:
        out = subprocess.run(
            cmd + list(args), capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        return {"ok": out.returncode == 0, "stdout": out.stdout[-4000:],
                "stderr": out.stderr[-2000:]}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)[:200]}


def cli_version() -> str | None:
    """Real CLI version string, if CLI present."""
    r = run_cli(["--version"])
    return r["stdout"].strip() if r.get("ok") else None


def create_promptfoo_session(**kwargs):
    """Legacy shape: session config dict (engine v2 semantics)."""
    return {"mode": "promptfoo_eval_v2", "engine_version":
            _ENGINE_VERSION, "config": kwargs, "status": "ready",
            "network": "none"}


def promptfoo_memory_add(text: str, namespace: str = "promptfoo") -> str:
    """Memory layer reuse (legacy helper)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptfoo_memory_search(query: str, namespace: str = "promptfoo",
                            k: int = 3) -> list:
    """Memory search (legacy helper) — engine-side rows list."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = ["is_promptfoo_available", "create_promptfoo_session",
           "promptfoo_memory_add", "promptfoo_memory_search",
           "tool_promptfoo", "check_view", "register_provider",
           "set_judge", "find_promptfoo_cli", "run_cli", "cli_version"]


def promptfoo_get_info() -> dict:
    """Return promptfoo integration info for discovery/registry."""
    return {
        "name": "Promptfoo",
        "url": "https://github.com/promptfoo/promptfoo",
        "available": is_promptfoo_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("promptfoo_") and callable(globals()[n])
        ),
    }
