# -*- coding: utf-8 -*-
"""Local-data integration engine — desktop apps & CLIs ke liye (no server API).

Kyun
    Batch-14 list ka bara hissa aisa hai jo *local* chalta hai: Taskwarrior,
    Timewarrior, todo.txt, Stretchly, Workrave, Safe Eyes, Super Productivity…
    Un ke paas REST server nahi hota, un ki asli "API" hoti hai:
      * ek data file / directory (JSON, INI, plain text, sqlite)
      * ya ek CLI binary ( `task export`, `timew export` )
    `repo_client_engine` sirf HTTP ke liye tha. Ye engine wahi discipline us
    surface par laata hai: plan -> dry-run -> approval-gated execute.

Safety (repo conventions se stricter)
    * network: ZERO. Is engine me koi socket call nahi.
    * reads default hain; likhne wali ops `write: True` ke sath plan me alag
      dikhti hain aur `approved=True` ke bagair `PermissionError`.
    * path confinement: sirf user home ke andar (ya `spec["allow_roots"]`).
      `C:\\Windows`, `C:\\Program Files`, drive root — refuse.
    * size cap (8 MB) aur redaction: token/secret jaisi strings mask hoti hain.
    * kuch na mile to `{ok: False, reason: "not_found", looked_at: [...]}` —
      kabhi "chal gaya" nahi kehta.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from typing import Any, Callable, Dict, List, Optional

MAX_READ_BYTES = 8_000_000
MAX_CLI_BYTES = 400_000
DEFAULT_TIMEOUT = 25

FORBIDDEN_ROOTS = {
    "c:\\windows", "c:\\program files", "c:\\program files (x86)",
    "c:\\programdata", "/etc", "/usr", "/bin", "/sbin", "/system",
}

SECRET_RX = re.compile(
    r"(?i)\b(api[_-]?key|token|secret|password|passwd|authorization)"
    r"\b\s*[:=]\s*\S+")


def _expand(path: str) -> str:
    return os.path.abspath(os.path.expanduser(os.path.expandvars(path or "")))


def allowed_roots(spec: Optional[Dict[str, Any]] = None) -> List[str]:
    roots = [os.path.expanduser("~")]
    for extra in ((spec or {}).get("allow_roots") or []):
        roots.append(_expand(extra))
    return [_expand(r) for r in roots]


def check_path(path: str, spec: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Return {ok, path, reason} — refuse system paths and escapes."""
    resolved = _expand(path)
    low = resolved.lower().rstrip("\\")
    if low in FORBIDDEN_ROOTS or low == os.path.splitdrive(resolved)[0].lower():
        return {"ok": False, "path": resolved, "reason": "refused: system location"}
    for bad in FORBIDDEN_ROOTS:
        if low == bad or low.startswith(bad + os.sep):
            return {"ok": False, "path": resolved, "reason": "refused: system location"}
    roots = allowed_roots(spec)
    for root in roots:
        rlow = root.lower().rstrip("\\")
        if low == rlow or low.startswith(rlow + os.sep):
            return {"ok": True, "path": resolved, "reason": ""}
    return {"ok": False, "path": resolved,
            "reason": "refused: outside allowed roots (%s)"
                      % "; ".join(sorted(allowed_roots(spec)))}


def probe(paths: List[str], spec: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Existence + size for each candidate path (never raises)."""
    out = []
    for raw in paths or []:
        chk = check_path(raw, spec)
        row = {"path": chk["path"], "asked": raw}
        if not chk["ok"]:
            row.update({"exists": False, "reason": chk["reason"]})
            out.append(row)
            continue
        try:
            exists = os.path.exists(chk["path"])
            size = os.path.getsize(chk["path"]) if exists and os.path.isfile(chk["path"]) else 0
            row.update({"exists": exists, "is_dir": os.path.isdir(chk["path"]),
                        "size": size, "reason": "" if exists else "not found"})
        except OSError as exc:
            row.update({"exists": False, "reason": "%s" % exc})
        out.append(row)
    return out


def first_existing(paths: List[str], spec: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    rows = probe(paths, spec)
    for row in rows:
        if row.get("exists"):
            return row
    return {"exists": False, "looked_at": rows}


def read_text(path: str, spec: Optional[Dict[str, Any]] = None,
              max_bytes: int = MAX_READ_BYTES) -> Dict[str, Any]:
    chk = check_path(path, spec)
    if not chk["ok"]:
        return {"ok": False, "error": chk["reason"], "path": chk["path"]}
    try:
        with open(chk["path"], "rb") as fh:
            raw = fh.read(max_bytes + 1)
        truncated = len(raw) > max_bytes
        text = raw[:max_bytes].decode("utf-8", "replace")
        return {"ok": True, "path": chk["path"], "size": len(raw),
                "truncated": truncated, "text": text}
    except FileNotFoundError:
        return {"ok": False, "reason": "not_found", "path": chk["path"],
                "error": "file does not exist: %s" % chk["path"]}
    except OSError as exc:
        return {"ok": False, "error": "%s" % exc, "path": chk["path"]}


def read_json(path: str, spec: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    got = read_text(path, spec)
    if not got.get("ok"):
        return got
    try:
        return {"ok": True, "path": got["path"], "data": json.loads(got["text"]),
                "truncated": got.get("truncated", False)}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "path": got["path"], "error": "invalid JSON: %s" % exc}


def redact(text: str) -> str:
    """Mask token/secret shaped strings before they reach logs or output."""
    return SECRET_RX.sub(lambda m: m.group(1) + ": ****", text or "")


def which(binary: str) -> str:
    return shutil.which(binary) or ""


def run_cli(argv: List[str], *, approved: bool = False,
            timeout: int = DEFAULT_TIMEOUT,
            max_bytes: int = MAX_CLI_BYTES) -> Dict[str, Any]:
    """Local binary chalana — sirf explicit approval par."""
    if not approved:
        raise PermissionError("explicit approved=true required; no process started")
    if not argv:
        return {"ok": False, "error": "argv required"}
    exe = which(argv[0])
    if not exe:
        return {"ok": False, "error": "binary not found: %s" % argv[0],
                "argv": argv}
    t0 = time.time()
    try:
        proc = subprocess.run([exe] + list(argv[1:]), capture_output=True,
                              timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout after %ss" % timeout, "argv": argv}
    except OSError as exc:
        return {"ok": False, "error": "%s" % exc, "argv": argv}
    out = proc.stdout[:max_bytes].decode("utf-8", "replace")
    err = proc.stderr[:max_bytes].decode("utf-8", "replace")
    return {"ok": proc.returncode == 0, "returncode": proc.returncode,
            "elapsed_ms": int((time.time() - t0) * 1000),
            "stdout": redact(out), "stderr": redact(err), "argv": argv}


def _op_view(spec: Dict[str, Any]) -> Dict[str, Any]:
    ops = spec.get("operations") or {}
    reads = sorted(k for k, v in ops.items() if not v.get("write"))
    writes = sorted(k for k, v in ops.items() if v.get("write"))
    return {"reads": reads, "writes": writes}


def local_plan(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Offline capability view for one local integration."""
    split = _op_view(spec)
    return {"ok": True, "service": spec.get("name"), "kind": "local",
            "upstream": spec.get("upstream"), "license": spec.get("license"),
            "data_paths": list(spec.get("data_paths") or []),
            "operations": sorted((spec.get("operations") or {})),
            "reads": split["reads"], "writes": split["writes"],
            "docs": spec.get("docs"), "network_required": False,
            "approval_required": True}


def dry_run(spec: Dict[str, Any], action: str, **kwargs: Any) -> Dict[str, Any]:
    """Kya hota — bina kuch parhe ya chalaye (paths resolve karke batata hai)."""
    ops = spec.get("operations") or {}
    key = str(action or "").strip()
    if key not in ops:
        return {"ok": False, "error": "unknown action %r" % action,
                "actions": sorted(ops)}
    op = ops[key]
    out = {"ok": True, "action": key, "kind": "local", "write": bool(op.get("write")),
           "op_kind": op.get("kind"), "description": op.get("desc", "")}
    target = kwargs.get("path") or op.get("target") or ""
    if target:
        chk = check_path(target, spec)
        out["path"] = chk["path"]
        out["path_allowed"] = chk["ok"]
        if not chk["ok"]:
            out["ok"] = False
            out["error"] = chk["reason"]
    if op.get("kind") == "exec":
        out["argv"] = list(op.get("argv") or [])
        out["binary_present"] = bool(which((op.get("argv") or [""])[0]))
    if op.get("kind") == "write_file" and not kwargs.get("content"):
        out["warning"] = "content required for a write"
    return out


def call_approved(spec: Dict[str, Any], action: str, *, approved: bool,
                  **kwargs: Any) -> Dict[str, Any]:
    """Handlers ke through execute — approval lazmi, network koi nahi."""
    if not approved:
        raise PermissionError("explicit approved=true required; nothing executed")
    ops = spec.get("operations") or {}
    key = str(action or "").strip()
    if key not in ops:
        return {"ok": False, "error": "unknown action %r" % action,
                "actions": sorted(ops)}
    handlers = spec.get("_handlers") or {}
    fn: Optional[Callable[..., Dict[str, Any]]] = handlers.get(key)
    if fn is None:
        return {"ok": False,
                "error": "no handler registered for %r (plan/dry-run only)" % key}
    try:
        result = fn(spec=spec, **kwargs)
    except PermissionError:
        raise
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc),
                "action": key}
    if isinstance(result, dict):
        result.setdefault("action", key)
        result.setdefault("kind", "local")
        return result
    return {"ok": True, "action": key, "result": result}


def local_tools(slug: str, spec: Dict[str, Any], *, info=None) -> Dict[str, Dict[str, Any]]:
    """Registry entries: info / plan / request(dry-run) / call(approved)."""
    def _plan(op: str = "plan", **kw: Any) -> Dict[str, Any]:
        return local_plan(spec)

    def _request(action: str = "", **kw: Any) -> Dict[str, Any]:
        if not action:
            return {"ok": False, "error": "action required",
                    "actions": sorted(spec.get("operations") or {})}
        return dry_run(spec, action, **kw)

    def _call(action: str = "", approved: bool = False, **kw: Any) -> Dict[str, Any]:
        if not action:
            return {"ok": False, "error": "action required",
                    "actions": sorted(spec.get("operations") or {})}
        return call_approved(spec, action, approved=approved, **kw)

    def _info(op: str = "info", **kw: Any) -> Dict[str, Any]:
        return info() if callable(info) else {"ok": True, "service": spec.get("name")}

    return {
        "%s_api_plan" % slug: {
            "func": _plan,
            "desc": "%s (local): data paths + read/write ops (offline, no network)."
                    % spec.get("name"),
            "params": ["op"]},
        "%s_api_request" % slug: {
            "func": _request,
            "desc": "%s (local): dry-run — resolved path, argv, allowed?"
                    % spec.get("name"),
            "params": ["action", "path", "content"]},
        "%s_api_call" % slug: {
            "func": _call,
            "desc": "%s (local): execute a local read/write AFTER approved=True."
                    % spec.get("name"),
            "params": ["action", "approved", "path", "content"]},
        "%s_api_info" % slug: {
            "func": _info,
            "desc": "%s integration facts: licence, upstream, data paths."
                    % spec.get("name"),
            "params": ["op"]},
    }
