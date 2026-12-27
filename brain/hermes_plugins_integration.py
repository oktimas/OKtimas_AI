# -*- coding: utf-8 -*-
"""42-evey/hermes-plugins — native plugin bridge + skills integration.

Upstream : https://github.com/42-evey/hermes-plugins
License  : MIT (Copyright (c) 2026 Evey, https://evey.cc) — notice kept at
           ``integrations/hermes-plugins/LICENSE``.
Vendored : ``integrations/hermes-plugins/plugins/evey-*/`` (33 plugins,
           63 registered tools) + manifest ``integrations/hermes-plugins/
           manifest.json`` (built by ``scripts/build_hermes_plugins_manifest.py``).
Skills   : the 6 bundled workflow skills are installed in ``skills/``
           (verify-before-done, plan-before-building, review-feedback,
           delegation-brief, work-ledger, safe-cleanup) — auto-discovered by
           ``brain.skill_hub``.

How the bridge works
--------------------
* OKTIMAS supplies a Hermes-compatible host context (``register_tool`` +
  ``llm.complete``).  Plugins load lazily on first call (full load of all 33
  costs ~5.5 s; per-plugin is ~0.03 s, ``evey-mqtt`` ~1.4 s).
* ``llm.complete`` routes to OKTIMAS's ``brain.universal_llm`` by default, or
  to a backend installed via ``configure_llm()`` (tests / custom routers).
  Result shape matches Hermes: ``.text``, ``.model``, ``.usage.total_tokens``.
* State paths: ``HERMES_HOME`` defaults to ``data/hermes_home`` (project-local)
  and module-level ``~/.hermes`` constants in plugins are redirected there too
  (``_rewrite_hermes_paths``), so plugins don't write into the user's home.
  (evey-research's save_finding builds its knowledge path inline — documented
  limitation; it still uses ``~/.hermes/knowledge``.)
* A tiny compat shim supplies ``agent.plugin_llm.PluginLlmTrustError`` for
  evey-cache / evey-delegate-model (never raised by the OKTIMAS bridge).
* Safety: every plugin tool execution is Tier-2 approval-gated
  (``approved=True`` required) because plugins may read/write local state,
  call LLMs or external services.  Metadata ops on ``hermes_plugins`` are free.

Registry
--------
``registry_specs()`` returns 63 lazy wrapper tools named exactly as upstream
(verified 0 collisions with existing OKTIMAS tools on 2026-12-25) + the
``hermes_plugins`` gateway (ops: info | plugins | tools | tool | skills |
call | reload).
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import threading
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/42-evey/hermes-plugins"
LICENSE = "MIT"
INTEGRATION_DIR = ROOT / "integrations" / "hermes-plugins"
GATEWAY_OPS = ("info", "plugins", "tools", "tool", "skills", "call", "reload")

_LOAD_LOCK = threading.RLock()
_LOADED: Dict[str, Dict[str, Any]] = {}
_LLM_BACKEND: Optional[Callable[..., Any]] = None
_OLD_ROOTS: List[str] = []


# --------------------------------------------------------------------------
# paths / environment
# --------------------------------------------------------------------------
def manifest_path() -> Path:
    return Path(os.environ.get("OKTIMAS_HERMES_MANIFEST") or (INTEGRATION_DIR / "manifest.json"))


def plugins_dir() -> Path:
    return Path(os.environ.get("OKTIMAS_HERMES_PLUGINS_DIR") or (INTEGRATION_DIR / "plugins"))


def compat_dir() -> Path:
    return INTEGRATION_DIR / "compat_src"


def hermes_home() -> Path:
    override = os.environ.get("OKTIMAS_HERMES_HOME")
    if override:
        return Path(override)
    return Path(os.environ.get("HERMES_HOME") or (ROOT / "data" / "hermes_home"))


def _prepare_env() -> Path:
    home = hermes_home()
    home.mkdir(parents=True, exist_ok=True)
    os.environ["HERMES_HOME"] = str(home)
    return home


def _manifest() -> Dict[str, Any]:
    try:
        return json.loads(manifest_path().read_text(encoding="utf-8"))
    except Exception:
        return {"plugins": [], "tools": {}, "skills": [], "plugin_count": 0, "tool_count": 0}


def is_available() -> bool:
    return plugins_dir().is_dir() and manifest_path().is_file()


# --------------------------------------------------------------------------
# LLM bridge (Hermes ctx.llm.complete shape)
# --------------------------------------------------------------------------
class _LLMUsage:
    def __init__(self, total_tokens: int = 0):
        self.total_tokens = int(total_tokens)


class _LLMResult:
    def __init__(self, text: str, model: str, total_tokens: int = 0):
        self.text = text
        self.model = model
        self.usage = _LLMUsage(total_tokens)


def configure_llm(backend: Optional[Callable[..., Any]]) -> None:
    """Install a custom LLM backend (callable(**kwargs) -> str | dict | obj)."""
    global _LLM_BACKEND
    _LLM_BACKEND = backend


def _flatten_messages(messages: Any) -> str:
    if isinstance(messages, str):
        return messages
    if not isinstance(messages, list):
        return str(messages or "")
    parts = []
    for msg in messages:
        if isinstance(msg, dict):
            role = str(msg.get("role") or "user").upper()
            parts.append("%s:\n%s" % (role, msg.get("content") or ""))
        else:
            parts.append(str(msg))
    return "\n\n".join(parts)


def _default_llm_backend(messages: Any = None, max_tokens: Any = None,
                         temperature: Any = None, timeout: Any = None,
                         purpose: Any = None, model: Any = None,
                         **kwargs: Any) -> Dict[str, Any]:
    """Route to OKTIMAS's existing universal_llm router (no new keys)."""
    from brain import universal_llm as u

    prompt = _flatten_messages(messages)
    llm = u.universal_llm
    try:
        out = llm.ask(prompt, json_mode=False)
    except TypeError:
        out = llm.ask(prompt)
    if isinstance(out, dict):
        text = str(out.get("text") or out.get("answer") or out.get("content") or out)
    else:
        text = str(out)
    return {
        "text": text,
        "model": "oktimas-universal-llm",
        "total_tokens": max(1, (len(prompt) + len(text)) // 4),
    }


class CompatLLM:
    """Hermes-like ``ctx.llm``: ``.complete(messages=..., **kwargs)``."""

    def __init__(self, plugin: str = ""):
        self.plugin = plugin

    def complete(self, messages: Any = None, max_tokens: Any = None,
                 temperature: Any = None, timeout: Any = None,
                 purpose: Any = None, model: Any = None, **kwargs: Any) -> _LLMResult:
        backend = _LLM_BACKEND or _default_llm_backend
        call_kwargs = dict(messages=messages or [], max_tokens=max_tokens,
                           temperature=temperature, timeout=timeout,
                           purpose=purpose or self.plugin, model=model)
        try:
            out = backend(**call_kwargs)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError("hermes LLM backend failed (%s): %s" % (
                type(exc).__name__, exc))
        if isinstance(out, _LLMResult):
            return out
        if isinstance(out, str):
            return _LLMResult(out, model or "oktimas-universal-llm",
                              max(1, len(out) // 4))
        if isinstance(out, dict):
            text = str(out.get("text") or out.get("answer") or out.get("content") or "")
            model_name = str(out.get("model") or model or "oktimas-universal-llm")
            tokens = int(out.get("total_tokens") or out.get("tokens") or max(1, len(text) // 4))
            return _LLMResult(text, model_name, tokens)
        text = str(getattr(out, "text", out) or "")
        model_name = str(getattr(out, "model", None) or model or "oktimas-universal-llm")
        return _LLMResult(text, model_name, max(1, len(text) // 4))


# --------------------------------------------------------------------------
# host context
# --------------------------------------------------------------------------
class HermesCompatContext:
    """Minimal Hermes host context: register_tool + llm.complete."""

    def __init__(self, plugin: str = ""):
        self.plugin = plugin
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.llm = CompatLLM(plugin)

    def register_tool(self, name: Optional[str] = None, toolset: Optional[str] = None,
                      schema: Optional[Dict[str, Any]] = None,
                      handler: Optional[Callable[..., Any]] = None,
                      **kwargs: Any) -> None:
        schema = schema or {}
        tool_name = name or (schema.get("name") if isinstance(schema, dict) else "") or ""
        if not tool_name:
            return
        self.tools[tool_name] = {
            "name": tool_name,
            "toolset": toolset or "",
            "schema": schema,
            "handler": handler,
            "plugin": self.plugin,
        }


# --------------------------------------------------------------------------
# project-local path redirect for plugins that hardcode ~/.hermes
# --------------------------------------------------------------------------
def _old_hermes_roots() -> List[str]:
    global _OLD_ROOTS
    if _OLD_ROOTS:
        return _OLD_ROOTS
    cands = []
    try:
        cands.append(str(Path.home() / ".hermes"))
    except Exception:  # noqa: BLE001
        pass
    try:
        cands.append(os.path.expanduser("~/.hermes"))
    except Exception:  # noqa: BLE001
        pass
    seen: List[str] = []
    for cand in cands:
        norm = os.path.normpath(cand)
        if norm and norm not in seen:
            seen.append(norm)
    _OLD_ROOTS = seen
    return _OLD_ROOTS


def _rel_under_hermes(value: str) -> Optional[str]:
    s = str(value)
    if not s:
        return None
    if s.startswith("~/.hermes") or s.startswith("~\\.hermes"):
        return s[len("~/.hermes"):].lstrip("/\\")
    ns = os.path.normcase(os.path.normpath(s))
    for old in _old_hermes_roots():
        no = os.path.normcase(os.path.normpath(old))
        if ns == no:
            return ""
        if ns.startswith(no + os.sep):
            rel = s[len(old):].lstrip("/\\")
            return rel
    return None


def _rewrite_hermes_paths(mod: Any) -> int:
    """Repoint module-level ~/.hermes Path/str constants to the project home."""
    home = str(hermes_home())
    changed = 0
    for attr, val in list(vars(mod).items()):
        if isinstance(val, Path):
            rel = _rel_under_hermes(str(val))
            if rel is not None:
                try:
                    setattr(mod, attr, Path(home) / rel if rel else Path(home))
                    changed += 1
                except Exception:  # noqa: BLE001
                    pass
        elif isinstance(val, str):
            rel = _rel_under_hermes(val)
            if rel is not None:
                try:
                    setattr(mod, attr, os.path.join(home, rel) if rel else home)
                    changed += 1
                except Exception:  # noqa: BLE001
                    pass
    return changed


# --------------------------------------------------------------------------
# plugin loading
# --------------------------------------------------------------------------
def _load_plugin(plugin_dir: str) -> Dict[str, Dict[str, Any]]:
    """Import one vendored plugin and run its register(ctx) (cached)."""
    with _LOAD_LOCK:
        if plugin_dir in _LOADED:
            return _LOADED[plugin_dir]
        _prepare_env()
        base = plugins_dir()
        init = base / plugin_dir / "__init__.py"
        if not init.is_file():
            raise FileNotFoundError("hermes plugin not found: %s" % init)
        # Some plugins do import_module("evey-telemetry") — make sure they get
        # the path-rewritten instance loaded through this bridge, not a second
        # copy that writes to the real ~/.hermes.
        if plugin_dir != "evey-telemetry" and (base / "evey-telemetry" / "__init__.py").is_file():
            try:
                _load_plugin("evey-telemetry")
            except Exception:  # noqa: BLE001 - telemetry must never block a plugin
                pass
        module_name = "oktimas_hermes_" + plugin_dir.replace("-", "_")
        added_path = False
        if str(base) not in sys.path:
            sys.path.insert(0, str(base))
            added_path = True
        try:
            spec = importlib.util.spec_from_file_location(module_name, str(init))
            if spec is None or spec.loader is None:
                raise ImportError("cannot load %s" % init)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = mod
            spec.loader.exec_module(mod)
            # Cross-plugin imports (e.g. import_module("evey-telemetry")).
            sys.modules.setdefault(plugin_dir, mod)
            # Rewrite ~/.hermes paths BEFORE register(): some register() hooks
            # emit telemetry / touch state files immediately.
            _rewrite_hermes_paths(mod)
            ctx = HermesCompatContext(plugin_dir)
            register = getattr(mod, "register", None)
            if callable(register):
                register(ctx)
            _LOADED[plugin_dir] = ctx.tools
            return ctx.tools
        finally:
            if added_path:
                try:
                    sys.path.remove(str(base))
                except ValueError:
                    pass


def reset_cache() -> None:
    """Forget loaded plugins (used by tests / after updating vendored code)."""
    with _LOAD_LOCK:
        _LOADED.clear()
        for key in list(sys.modules):
            if key.startswith("oktimas_hermes_") or key.startswith("evey-"):
                sys.modules.pop(key, None)


# --------------------------------------------------------------------------
# tool execution
# --------------------------------------------------------------------------
def call_tool(tool_name: str, args: Optional[Dict[str, Any]] = None,
              approved: bool = False) -> Dict[str, Any]:
    """Execute one Hermes plugin tool with Tier-2 approval gate."""
    tool_name = str(tool_name or "").strip()
    manifest = _manifest()
    info = (manifest.get("tools") or {}).get(tool_name)
    if not info:
        return {"ok": False, "tool": tool_name,
                "error": "unknown hermes plugin tool '%s'" % tool_name}
    if not approved:
        return {"ok": False, "tool": tool_name, "plugin": info.get("plugin"),
                "error": ("explicit approved=true required for hermes tool '%s' "
                          "(Tier 2 gate — plugins may read/write local state, call "
                          "LLMs or external services)") % tool_name}
    args = dict(args or {})
    allowed = list(info.get("params") or [])
    unexpected = sorted(set(args) - set(allowed))
    if unexpected:
        return {"ok": False, "tool": tool_name,
                "error": "unsupported arguments: %s (allowed: %s)" % (
                    ", ".join(unexpected), ", ".join(allowed) or "none")}
    try:
        tools = _load_plugin(info["plugin"])
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "tool": tool_name,
                "error": "plugin load failed: %s: %s" % (type(exc).__name__, exc)}
    entry = tools.get(tool_name)
    if not entry or not callable(entry.get("handler")):
        return {"ok": False, "tool": tool_name,
                "error": "plugin did not register a handler for '%s'" % tool_name}
    compat = str(compat_dir())
    compat_added = False
    if compat and os.path.isdir(compat) and compat not in sys.path:
        sys.path.append(compat)
        compat_added = True
    try:
        raw = entry["handler"](args)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "tool": tool_name,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    finally:
        if compat_added:
            try:
                sys.path.remove(compat)
            except ValueError:
                pass
    parsed: Any = raw
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
        except ValueError:
            parsed = raw
    ok = True
    if isinstance(parsed, dict):
        if parsed.get("error") or parsed.get("status") in ("error", "failed"):
            ok = False
    return {"ok": ok, "tool": tool_name, "plugin": info["plugin"], "result": parsed}


# --------------------------------------------------------------------------
# gateway tool
# --------------------------------------------------------------------------
def hermes_run(op: str = "info", *, name: str = "", payload: Any = "",
               approved: bool = False) -> Dict[str, Any]:
    op = (op or "info").strip().lower()
    try:
        manifest = _manifest()
        tools = manifest.get("tools") or {}
        if op == "info":
            return {
                "ok": is_available(),
                "op": "info",
                "upstream": UPSTREAM,
                "license": LICENSE,
                "plugin_count": len(manifest.get("plugins") or []),
                "tool_count": len(tools),
                "skills": [s.get("name") for s in (manifest.get("skills") or [])],
                "hermes_home": str(hermes_home()),
                "plugins_dir": str(plugins_dir()),
                "ops": list(GATEWAY_OPS),
                "approval_required": True,
                "loaded_plugins": sorted(_LOADED),
            }
        if op == "plugins":
            return {"ok": True, "count": len(manifest.get("plugins") or []),
                    "plugins": manifest.get("plugins") or []}
        if op == "tools":
            return {"ok": True, "count": len(tools), "tools": [
                {"name": n, "plugin": i.get("plugin"), "params": i.get("params") or [],
                 "required": i.get("required") or []}
                for n, i in sorted(tools.items())]}
        if op == "tool":
            info = tools.get(str(name or ""))
            if not info:
                return {"ok": False, "error": "unknown hermes tool '%s'" % name}
            return {"ok": True, "name": name, **info}
        if op == "skills":
            return {"ok": True, "skills": manifest.get("skills") or []}
        if op == "reload":
            reset_cache()
            return {"ok": True, "reloaded": True}
        if op == "call":
            if isinstance(payload, str):
                args = json.loads(payload) if payload.strip() else {}
            elif isinstance(payload, dict):
                args = payload
            elif payload is None:
                args = {}
            else:
                return {"ok": False, "error": "payload must be a JSON object"}
            if not isinstance(args, dict):
                return {"ok": False, "error": "payload must be a JSON object"}
            return call_tool(name, args, approved=approved)
        return {"ok": False, "error": "unknown hermes_plugins op '%s' (allowed: %s)" % (
            op, ", ".join(GATEWAY_OPS))}
    except Exception as exc:  # noqa: BLE001 — gateway never crashes the agent
        return {"ok": False, "op": op, "error": str(exc)}


def tool_hermes_plugins(op: str = "info", name: str = "", payload: str = "",
                        approved: bool = False) -> str:
    return json.dumps(hermes_run(op, name=name, payload=payload, approved=approved),
                      ensure_ascii=False)


def tool_spec() -> Dict[str, Any]:
    return {
        "func": tool_hermes_plugins,
        "desc": (
            "Hermes plugins bridge (42-evey/hermes-plugins, MIT) — 33 plugins / "
            "63 tools + 6 workflow skills. Gateway ops: info | plugins | tools | "
            "tool (name) | skills | call (name, payload JSON args, approved=true) "
            "| reload. Every plugin execution requires approved=true (Tier 2). "
            "Individual plugin tools are also registered under their own names "
            "(e.g. evey_goals, council_decide, schedule_add, web_research)."
        ),
        "params": ["op", "name", "payload", "approved"],
    }


# --------------------------------------------------------------------------
# registry specs for the 63 individual plugin tools (lazy wrappers)
# --------------------------------------------------------------------------
def _make_wrapper(tool_name: str):
    def _wrapper(**kwargs: Any) -> str:
        approved = bool(kwargs.pop("approved", False))
        return json.dumps(call_tool(tool_name, kwargs, approved=approved),
                          ensure_ascii=False)
    _wrapper.__name__ = "hermes_tool_" + tool_name
    _wrapper.__qualname__ = _wrapper.__name__
    return _wrapper


def registry_specs() -> Dict[str, Dict[str, Any]]:
    """Build lightweight registry entries from the static manifest (no plugin import)."""
    manifest = _manifest()
    out: Dict[str, Dict[str, Any]] = {}
    for tool_name, info in sorted((manifest.get("tools") or {}).items()):
        params = list(info.get("params") or [])
        if "approved" not in params:
            params.append("approved")
        desc = (info.get("description") or "").strip().replace("\n", " ")[:420]
        out[tool_name] = {
            "func": _make_wrapper(tool_name),
            "desc": ("[Hermes plugin: %s] %s | params: %s | approved=true required."
                     % (info.get("plugin"), desc, ", ".join(info.get("params") or []) or "none")),
            "params": params,
        }
    return out


__all__ = [
    "ROOT", "UPSTREAM", "LICENSE", "GATEWAY_OPS",
    "manifest_path", "plugins_dir", "hermes_home", "is_available",
    "configure_llm", "CompatLLM", "HermesCompatContext",
    "reset_cache", "call_tool", "hermes_run", "tool_hermes_plugins",
    "tool_spec", "registry_specs",
]
