"""OKTIMAS ecosystem bridge — real, safe, license-gated access to 1,189 repos.

Problem: haath se har repo ka module likhne me time lagta hai. Is engine se wo
har repo jo **already installed** hai (pip package maujood), foran asli
capability ban jata hai:

    eco_discover(num)   -> us package ke safe public functions (signature ke sath)
    eco_call(num, op)   -> asli call (approved=True zaroori), structured result

Safety (ye non-negotiable hai)
    * Sirf manifest (brain/data/ecosystem_manifest_1189.json) ke repos.
    * License/install gate (brain/data/ecosystem_license_blocked.json) respect
      hota hai — blocked repo par kuch nahi chalta.
    * ``call`` ke liye ``approved=True`` chahiye (Trust & Control: har action
      user approval ke baad).
    * Sirf safe-verb functions: get/search/fetch/parse/load/read/list/info/
      describe/query/find. Koi private/dunder/write/delete/exec nahi.
    * Argument/result JSON-safe conversion, size caps, depth caps.
    * Errors -> ``{"ok": False, "error": ...}``; kabhi raise nahi.
"""

from __future__ import annotations

import importlib
import inspect
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE = Path(__file__).resolve().parents[1]
MANIFEST = BASE / "brain" / "data" / "ecosystem_manifest_1189.json"
GATES = BASE / "brain" / "data" / "ecosystem_license_blocked.json"

SAFE_VERBS = ("get", "search", "fetch", "parse", "load", "read", "list",
              "info", "describe", "query", "find", "validate", "normalize",
              "format", "convert", "extract", "lookup", "check")
MAX_OPS = 80
MAX_ARG_TEXT = 2000
MAX_ITEMS = 500
MAX_DEPTH = 4
MAX_STRING = 4000
MAX_RESULT_CHARS = 20000

_MANIFEST_CACHE: Optional[Dict[int, Dict[str, Any]]] = None
_GATE_CACHE: Optional[Dict[str, Any]] = None
_PACKAGES_CACHE: Optional[Dict[str, List[str]]] = None


def _packages_distributions() -> Dict[str, List[str]]:
    """Cached module -> distributions map (importlib metadata can be slow)."""
    global _PACKAGES_CACHE
    if _PACKAGES_CACHE is None:
        try:
            from importlib import metadata as md

            _PACKAGES_CACHE = md.packages_distributions()
        except Exception:
            _PACKAGES_CACHE = {}
    return _PACKAGES_CACHE


# --------------------------------------------------------------------------- #
# manifest + gates
# --------------------------------------------------------------------------- #
def _manifest() -> Dict[int, Dict[str, Any]]:
    global _MANIFEST_CACHE
    if _MANIFEST_CACHE is None:
        try:
            data = json.loads(MANIFEST.read_text(encoding="utf-8"))
            _MANIFEST_CACHE = {int(r["num"]): r for r in data.get("repos", [])}
        except Exception:
            _MANIFEST_CACHE = {}
    return _MANIFEST_CACHE


def _gates() -> Dict[str, Any]:
    global _GATE_CACHE
    if _GATE_CACHE is None:
        try:
            _GATE_CACHE = json.loads(GATES.read_text(encoding="utf-8"))
        except Exception:
            _GATE_CACHE = {}
    return _GATE_CACHE


def gate_for(num: int) -> Optional[Dict[str, Any]]:
    """Return the block record for a repo number, or None when allowed."""
    data = _gates()
    for key in ("blocked", "install_blocked"):
        for row in data.get(key, []) or []:
            if int(row.get("num", -1)) == int(num):
                return {**row, "gate": key}
    return None


def repo(num: Any) -> Dict[str, Any]:
    """Manifest row for a repo number (or an honest error payload)."""
    try:
        value = int(num)
    except Exception:
        return {"ok": False, "error": "num must be an integer"}
    row = _manifest().get(value)
    if not row:
        return {"ok": False, "error": f"repo #{value} manifest me nahi hai (1..1189)"}
    return {"ok": True, **row}


# --------------------------------------------------------------------------- #
# import resolution (dist name -> top-level import name)
# --------------------------------------------------------------------------- #
def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def _module_candidates(row: Dict[str, Any]) -> List[str]:
    repo_name = row["slug"].split("/", 1)[1].lower().removesuffix(".py")
    guess = row.get("package_guess") or _norm(repo_name)
    cands: List[str] = []
    for raw in (guess, repo_name, repo_name.replace("-", "_"), repo_name.replace("-", "")):
        for form in (raw, raw.replace("-", "_"), raw.replace("_", "")):
            if re.match(r"^[a-z_][a-z0-9_]*$", form) and form not in cands:
                cands.append(form)
    # known import-name differences (dist -> import)
    aliases = {
        "pyjwt": "jwt", "jupyterserver": "jupyter_server",
        "jupyterclient": "jupyter_client", "curlcffi": "curl_cffi",
        "dbtcore": "dbt", "googleapipythonclient": "googleapiclient",
        "microsoftgraph": "msgraph", "pytwitchapi": "twitchAPI",
    }
    alias = aliases.get(guess)
    if alias and alias not in cands:
        cands.insert(0, alias)
    return cands


def _metadata_candidates(row: Dict[str, Any]) -> List[str]:
    """Slow fallback: resolve import names through installed distribution metadata."""
    repo_name = row["slug"].split("/", 1)[1].lower().removesuffix(".py")
    guess = row.get("package_guess") or _norm(repo_name)
    wanted = {guess, _norm(repo_name)}
    found: List[str] = []
    try:
        for module_name, dists in _packages_distributions().items():
            if wanted & {_norm(d) for d in dists}:
                found.append(module_name)
    except Exception:
        return []
    return found


def resolve(num: Any) -> Dict[str, Any]:
    """Resolve repo -> imported module. Fast direct imports first, metadata last."""
    row = repo(num)
    if not row.get("ok"):
        return row
    gate = gate_for(row["num"])
    if gate:
        return {"ok": False, "num": row["num"], "slug": row["slug"],
                "gated": gate.get("gate"), "license": gate.get("license"),
                "error": f"gated ({gate.get('gate')}): {gate.get('reason', '')[:300]}"}
    errors = []
    tried: List[str] = []
    for name in _module_candidates(row):
        tried.append(name)
        try:
            module = importlib.import_module(name)
            return {"ok": True, "num": row["num"], "slug": row["slug"],
                    "module": name, "name": row["name"], "license": row.get("license", "")}
        except BaseException as exc:  # import may fail for many honest reasons
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
    for name in _metadata_candidates(row):  # slow path, only when needed
        if name in tried:
            continue
        tried.append(name)
        try:
            module = importlib.import_module(name)
            return {"ok": True, "num": row["num"], "slug": row["slug"],
                    "module": name, "name": row["name"], "license": row.get("license", "")}
        except BaseException as exc:
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
    return {"ok": False, "num": row["num"], "slug": row["slug"],
            "error": "no importable module found", "tried": errors[:6]}


# --------------------------------------------------------------------------- #
# discovery
# --------------------------------------------------------------------------- #
def _safe_name(name: str) -> bool:
    if not name or name.startswith("_"):
        return False
    return any(name.lower().startswith(verb) for verb in SAFE_VERBS)


def discover(num: Any, limit: int = MAX_OPS) -> Dict[str, Any]:
    """List safe public functions of an installed repo package (offline)."""
    found = resolve(num)
    if not found.get("ok"):
        return found
    try:
        module = importlib.import_module(found["module"])
    except BaseException as exc:
        return {"ok": False, "error": f"re-import failed: {type(exc).__name__}: {exc}"}
    ops: List[Dict[str, str]] = []
    cap = max(1, min(int(limit or MAX_OPS), MAX_OPS))
    for name in dir(module):
        if not _safe_name(name):
            continue
        obj = getattr(module, name)
        if not callable(obj) or inspect.isclass(obj):
            continue
        try:
            sig = str(inspect.signature(obj))
        except Exception:
            sig = "(...)"
        ops.append({"name": name, "signature": sig[:300]})
        if len(ops) >= cap:
            break
    return {"ok": True, "num": found["num"], "slug": found["slug"],
            "module": found["module"], "count": len(ops), "ops": ops,
            "note": "call with eco_call(..., approved=True); side effects depend on the upstream function"}


# --------------------------------------------------------------------------- #
# call (approval-gated)
# --------------------------------------------------------------------------- #
def _json_safe(value: Any, depth: int = 0) -> Any:
    """Convert arbitrary call results into bounded JSON-safe data."""
    if depth > MAX_DEPTH:
        return "…"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value[:MAX_STRING]
    if isinstance(value, (bytes, bytearray)):
        return f"<bytes:{len(value)}>"
    if isinstance(value, (list, tuple, set)):
        items = list(value)[:MAX_ITEMS]
        return [_json_safe(v, depth + 1) for v in items]
    if isinstance(value, dict):
        out: Dict[str, Any] = {}
        for idx, (k, v) in enumerate(value.items()):
            if idx >= MAX_ITEMS:
                break
            out[str(k)[:200]] = _json_safe(v, depth + 1)
        return out
    # objects: prefer to_dict(), else repr (bounded)
    for attr in ("to_dict", "dict", "as_dict"):
        fn = getattr(value, attr, None)
        if callable(fn):
            try:
                return _json_safe(fn(), depth + 1)
            except Exception:
                continue
    try:
        text = repr(value)
    except Exception:
        text = f"<{type(value).__name__}>"
    return f"<{type(value).__name__}: {text[:500]}>"


def _check_args(value: Any) -> Any:
    if isinstance(value, str):
        if len(value) > MAX_ARG_TEXT:
            raise ValueError(f"string argument too long (> {MAX_ARG_TEXT})")
        return value
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return [_check_args(v) for v in list(value)[:MAX_ITEMS]]
    if isinstance(value, dict):
        return {str(k)[:200]: _check_args(v) for k, v in list(value.items())[:MAX_ITEMS]}
    raise ValueError(f"unsupported argument type: {type(value).__name__}")


def call(num: Any, op: str, args: Optional[List[Any]] = None,
         kwargs: Optional[Dict[str, Any]] = None, *,
         approved: bool = False) -> Dict[str, Any]:
    """Call a safe public function of an installed repo package (approval-gated)."""
    if approved is not True:
        return {"ok": False, "error": "approval required: pass approved=True (user-approved action)"}
    found = resolve(num)
    if not found.get("ok"):
        return found
    name = str(op or "").strip()
    if not _safe_name(name):
        return {"ok": False, "error": f"operation not allowed: {name!r}",
                "allowed_prefixes": list(SAFE_VERBS)}
    try:
        module = importlib.import_module(found["module"])
        fn = getattr(module, name, None)
        if fn is None or not callable(fn):
            return {"ok": False, "error": f"{found['module']}.{name} is not callable"}
        checked_args = [_check_args(a) for a in (args or [])]
        checked_kwargs = {str(k): _check_args(v) for k, v in (kwargs or {}).items()}
        result = fn(*checked_args, **checked_kwargs)
        payload = _json_safe(result)
        text = json.dumps(payload, ensure_ascii=False, default=str)
        if len(text) > MAX_RESULT_CHARS:
            payload = {"truncated": True, "preview": text[:MAX_RESULT_CHARS]}
        return {"ok": True, "num": found["num"], "slug": found["slug"],
                "module": found["module"], "op": name, "result": payload}
    except Exception as exc:
        return {"ok": False, "num": found.get("num"), "slug": found.get("slug"),
                "op": name, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# status
# --------------------------------------------------------------------------- #
def status(limit: int = 40, probe: bool = False) -> Dict[str, Any]:
    """Which manifest repos are installed (honest snapshot).

    ``probe=False`` (default) does NOT import packages — it only reports what is
    installed. Importing dozens of libraries is slow and can block, so probing
    is explicit: ``status(probe=True)``.
    """
    rows = sorted(_manifest().values(), key=lambda r: r["num"])
    installed, gated = [], []
    for row in rows:
        gate = gate_for(row["num"])
        if gate:
            gated.append({"num": row["num"], "slug": row["slug"],
                          "gate": gate.get("gate"), "license": gate.get("license")})
            continue
        if not row.get("package_version"):
            continue
        entry = {"num": row["num"], "slug": row["slug"],
                 "package": row.get("package_guess"),
                 "version": row.get("package_version")}
        if probe:
            got = resolve(row["num"])
            entry["importable"] = bool(got.get("ok"))
            entry["module"] = got.get("module", "")
        installed.append(entry)
    cap = max(1, min(int(limit or 40), 200))
    importable_count = (sum(1 for r in installed if r.get("importable"))
                        if probe else None)
    return {"ok": True, "installed_count": len(installed),
            "importable_count": importable_count,
            "gated_count": len(gated),
            "installed": installed[:cap], "gated": gated[:cap],
            "note": "eco_discover(num) lists ops; eco_call(num, op, approved=True) runs one"}


def info() -> Dict[str, Any]:
    return {
        "name": "ecosystem_bridge",
        "manifest": str(MANIFEST),
        "gates": str(GATES),
        "safe_verbs": list(SAFE_VERBS),
        "approval_required": True,
        "native_tools": ["eco_status", "eco_discover", "eco_call"],
        "limits": {"max_ops": MAX_OPS, "max_result_chars": MAX_RESULT_CHARS,
                   "max_depth": MAX_DEPTH},
    }


__all__ = ["repo", "gate_for", "resolve", "discover", "call", "status", "info",
           "SAFE_VERBS", "MANIFEST", "GATES"]
