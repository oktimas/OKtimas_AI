"""Central adapter factory for OKTIMAS repo integrations (Stage 2).

Before this module, every repo in the programme had its own generated
`brain/empire_<ident>_integration.py` file (thousands of near-identical files
differing only in a `SPEC` dict).  The factory replaces that duplication with one
code path while keeping the exact public contract every test and the registry
rely on:

    SPEC, SLUG, SLUG_ID, INFO
    is_<ident>_available()          -> bool
    <ident>_get_info()              -> dict
    <ident>_memory_add(text, namespace="")   -> str
    <ident>_memory_search(query, namespace="", k=3) -> list
    <ident>_run(op="demo", **kwargs) -> dict

How it is used
--------------
`brain/__init__.py` installs `install()` once.  The finder sits at the FRONT of
`sys.meta_path` (since 2026-12-20) so template adapter files that other
sessions keep regenerating are shadowed by the factory (single code path).  A
**custom** adapter file (not the generated template) is never shadowed: the
finder returns None for it and the normal PathFinder loads the real file.
Orphan template files whose ident is not in the manifest also fall through to
PathFinder.  Unknown idents still raise a normal ModuleNotFoundError.

The shared implementation delegates to the same functions the generated files
called (`brain.empire_repos.run_op`, `brain.repo_bridge.memory_add/search`), so
behaviour is identical by construction rather than by copy.
"""
from __future__ import annotations

import importlib.abc
import importlib.machinery
import json
import sys
import threading
import types
from pathlib import Path
from typing import Any, Dict, List, Optional

__all__ = ["install", "uninstall", "build_spec_map", "build_module",
           "find_spec_for", "is_installed", "stats", "EmpireAdapterFinder",
           "adapter_available", "module_exists"]

_LOCK = threading.Lock()
_SPEC_MAP: Optional[Dict[str, Dict[str, Any]]] = None
_FACTORY_ORIGIN = "empire_factory"
# ident -> ((mtime_ns, size), kind) where kind is "template" | "custom"
_FILE_KIND_CACHE: Dict[str, tuple] = {}
# idents whose adapter file is NOT the generated template (must not be shadowed).
# Built by scripts/audit_adapter_templates.py -> brain/data/_custom_empire_adapters.json.
_CUSTOM_IDS: Optional[set] = None
_CUSTOM_FILE = Path(__file__).resolve().parent / "data" / "_custom_empire_adapters.json"


def custom_ident_set(force: bool = False) -> set:
    """Idents of custom (non-template) adapter files that the finder must not shadow."""
    global _CUSTOM_IDS
    if _CUSTOM_IDS is not None and not force:
        return _CUSTOM_IDS
    ids: set = set()
    try:
        data = json.loads(_CUSTOM_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            ids = {str(x) for x in data.get("idents", [])}
        elif isinstance(data, list):
            ids = {str(x) for x in data}
    except Exception:
        ids = set()
    _CUSTOM_IDS = ids
    return ids


def adapter_file_kind(ident: str) -> str:
    """Classify a real adapter file: 'missing' | 'template' | 'custom'.

    Reading-based helper used by audits/tests.  The hot import path uses the
    cached custom-ident whitelist (see `EmpireAdapterFinder.find_spec`) so it
    does not read a file for every one of ~9.7k adapters on slow storage.
    """
    path = Path(__file__).resolve().parent / ("empire_%s_integration.py" % ident)
    try:
        st = path.stat()
    except OSError:
        return "missing"
    key = (st.st_mtime_ns, st.st_size)
    cached = _FILE_KIND_CACHE.get(ident)
    if cached is not None and cached[0] == key:
        return cached[1]
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return "custom"
    is_template = (
        "from brain import empire_repos as _er" in text
        and "from brain import repo_bridge as _rb" in text
        and "return _er.run_op(SPEC, op, **kwargs)" in text
    )
    kind = "template" if is_template else "custom"
    _FILE_KIND_CACHE[ident] = (key, kind)
    return kind


# backwards-compatible private alias (tests created 2026-12-19 use it)
_adapter_file_kind = adapter_file_kind


def _reset_cache() -> None:
    global _SPEC_MAP, _CUSTOM_IDS
    with _LOCK:
        _SPEC_MAP = None
    _FILE_KIND_CACHE.clear()
    _CUSTOM_IDS = None


def build_spec_map(force: bool = False) -> Dict[str, Dict[str, Any]]:
    """ident -> spec for every manifest row (cached).

    Uses `empire_repos.slug_of`, the same identifier rule that names the
    generated files, so `empire_<ident>_integration` maps back exactly.
    """
    global _SPEC_MAP
    if _SPEC_MAP is not None and not force:
        return _SPEC_MAP
    with _LOCK:
        if _SPEC_MAP is not None and not force:
            return _SPEC_MAP
        mapping: Dict[str, Dict[str, Any]] = {}
        try:
            from brain import empire_repos as er
            for spec in er.specs():
                try:
                    ident = er.slug_of(spec)
                except Exception:
                    continue
                if ident and ident not in mapping:
                    mapping[ident] = spec
        except Exception:
            mapping = {}
        _SPEC_MAP = mapping
        return mapping


def _ident_of_module(fullname: str) -> Optional[str]:
    prefix = "brain.empire_"
    suffix = "_integration"
    if not (fullname.startswith(prefix) and fullname.endswith(suffix)):
        return None
    ident = fullname[len(prefix):-len(suffix)]
    return ident or None


def info_for(spec: Dict[str, Any], ident: str) -> Dict[str, Any]:
    """Discovery payload identical in shape to the generated template."""
    slug = str(spec.get("slug", ""))
    url = spec.get("url") or (("https://github.com/" + slug) if "/" in slug else "")
    return {
        "name": spec.get("name", ident),
        "slug": slug,
        "url": url,
        "license": spec.get("license", ""),
        "domain": spec.get("domain", "general"),
        "tier": "native-offline",
        "offline": True,
        "available": True,
        "ops": _safe_ops(spec),
        "summary": spec.get("summary", ""),
        "memory_namespace": ident,
        "link_status": spec.get("link_status", "unchecked"),
        "license_verified": spec.get("license_verified", False),
        "license_detail": spec.get("license_detail", ""),
        "user_num": spec.get("user_num"),
        "list_id": spec.get("list_id", ""),
        "module_ident": spec.get("module_ident"),
        "github_full_name": spec.get("github_full_name", ""),
        "github_stars": spec.get("github_stars", 0),
        "github_language": spec.get("github_language", ""),
    }


def _safe_ops(spec: Dict[str, Any]) -> List[str]:
    try:
        from brain import empire_repos as er
        return list(er.ops_of(spec))
    except Exception:
        return ["demo"]


def build_module(fullname: str, ident: str, spec: Dict[str, Any]) -> types.ModuleType:
    """Create the module object for one repo adapter (not yet in sys.modules)."""
    from brain import empire_repos as _er
    from brain import repo_bridge as _rb

    module = types.ModuleType(fullname)
    module.__doc__ = (
        "%s integration for OKTIMAS — %s.\n\n"
        "Upstream : %s\nLicense  : %s\nTier     : native-offline\nOps      : %s\n\n"
        "Synthesized by brain.empire_factory (no per-repo source file).\n"
        % (spec.get("name", ident), spec.get("domain", "general"),
           spec.get("url") or ("https://github.com/" + str(spec.get("slug", ""))),
           spec.get("license", "unverified"),
           " | ".join(_safe_ops(spec)))
    )
    module.__file__ = "<empire_factory:%s>" % fullname
    module.__loader__ = EmpireAdapterLoader()
    module.__package__ = "brain"
    module.__all__ = [
        "SPEC", "SLUG", "SLUG_ID", "INFO",
        "is_%s_available" % ident, "%s_get_info" % ident,
        "%s_memory_add" % ident, "%s_memory_search" % ident,
        "%s_run" % ident,
    ]
    module.SPEC = spec
    module.SLUG = spec.get("slug", "")
    module.SLUG_ID = ident
    module.INFO = info_for(spec, ident)

    def _is_available() -> bool:
        return True

    def _get_info() -> dict:
        return dict(module.INFO)

    def _memory_add(text: str, namespace: str = "") -> str:
        return _rb.memory_add(ident, text, namespace)

    def _memory_search(query: str, namespace: str = "", k: int = 3) -> list:
        return _rb.memory_search(ident, query, namespace, k)

    def _run(op: str = "demo", **kwargs: Any) -> dict:
        return _er.run_op(spec, op, **kwargs)

    funcs = {
        "is_%s_available" % ident: _is_available,
        "%s_get_info" % ident: _get_info,
        "%s_memory_add" % ident: _memory_add,
        "%s_memory_search" % ident: _memory_search,
        "%s_run" % ident: _run,
    }
    for name, fn in funcs.items():
        fn.__name__ = name
        fn.__qualname__ = name
        fn.__module__ = fullname
        setattr(module, name, fn)
    return module


class EmpireAdapterLoader(importlib.abc.Loader):
    """Loader that populates a pre-built module (`create_module` returns None)."""

    def __init__(self) -> None:
        self.created: List[str] = []

    def create_module(self, spec):
        return None

    def exec_module(self, module) -> None:
        ident = _ident_of_module(module.__name__)
        spec = build_spec_map().get(ident or "")
        if spec is None:  # defensive: finder only accepts mapped names
            raise ModuleNotFoundError(module.__name__)
        built = build_module(module.__name__, ident, spec)
        module.__dict__.update(built.__dict__)
        self.created.append(ident)


def find_spec_for(ident: str):
    """Return a ModuleSpec for one ident, or None when the manifest has no match."""
    spec = build_spec_map().get(ident)
    if spec is None:
        return None
    fullname = "brain.empire_%s_integration" % ident
    return importlib.machinery.ModuleSpec(
        fullname, EmpireAdapterLoader(),
        origin="%s:%s" % (_FACTORY_ORIGIN, spec.get("slug", ident)),
        is_package=False,
    )


class EmpireAdapterFinder(importlib.abc.MetaPathFinder):
    """Synthesize `brain.empire_<ident>_integration` from the manifest.

    Located at the front of sys.meta_path.  Template files on disk are
    shadowed (so regenerated boilerplate is never executed); idents listed as
    custom in `_custom_empire_adapters.json` are never shadowed (the finder
    returns None and PathFinder loads the real file).  Orphan template files
    (ident not in the manifest) also fall through to PathFinder.
    """

    def find_spec(self, fullname, path=None, target=None):
        ident = _ident_of_module(fullname)
        if not ident:
            return None
        if ident not in build_spec_map():
            return None  # orphan file or unknown: let PathFinder / ModuleNotFoundError handle it
        if ident in custom_ident_set():
            return None  # a declared custom adapter: never shadow it
        return find_spec_for(ident)


_FINDER = EmpireAdapterFinder()


def install() -> bool:
    """Install the finder at the FRONT of sys.meta_path."""
    try:
        if _FINDER in sys.meta_path:
            if sys.meta_path[0] is not _FINDER:
                sys.meta_path.remove(_FINDER)
                sys.meta_path.insert(0, _FINDER)
                return True
            return False
        sys.meta_path.insert(0, _FINDER)
        return True
    except Exception:
        return False


def uninstall() -> bool:
    for finder in list(sys.meta_path):
        if isinstance(finder, EmpireAdapterFinder):
            sys.meta_path.remove(finder)
            return True
    return False


def is_installed() -> bool:
    return any(isinstance(f, EmpireAdapterFinder) for f in sys.meta_path)


def stats() -> Dict[str, Any]:
    mapping = build_spec_map()
    synth = [name for name, mod in list(sys.modules.items())
             if name.startswith("brain.empire_") and name.endswith("_integration")
             and getattr(mod, "__file__", "").startswith("<empire_factory")]
    return {"installed": is_installed(), "mapped_idents": len(mapping),
            "synthesized_loaded": len(synth), "sample": synth[:5]}


def adapter_available(ident: str, brain_dir: Optional[str] = None) -> bool:
    """True when `brain.empire_<ident>_integration` can be imported.

    Use this in scripts/tests instead of `os.path.exists(...)` now that a
    template adapter may be synthesized from the manifest rather than stored as
    a file.  Checks the file first (hand-written adapters), then the mapping.
    """
    ident = str(ident or "").strip()
    if not ident:
        return False
    if brain_dir:
        try:
            import os
            if os.path.exists(os.path.join(brain_dir,
                                           "empire_%s_integration.py" % ident)):
                return True
        except Exception:
            pass
    return ident in build_spec_map()


def module_exists(spec_or_ident: Any, brain_dir: Optional[str] = None) -> bool:
    """Like adapter_available but accepts a spec dict or a raw ident."""
    if isinstance(spec_or_ident, dict):
        try:
            from brain import empire_repos as er
            ident = er.slug_of(spec_or_ident)
        except Exception:
            return False
    else:
        ident = str(spec_or_ident or "")
        # tolerate either `empire_<ident>_integration` or a bare ident
        if ident.startswith("empire_"):
            ident = ident[len("empire_"):]
        if ident.endswith("_integration"):
            ident = ident[:-len("_integration")]
    return adapter_available(ident, brain_dir)

